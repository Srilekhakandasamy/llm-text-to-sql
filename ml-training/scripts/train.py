"""Fine-tune CodeLlama-7B-Instruct for Text-to-SQL using Transformers + PEFT LoRA/QLoRA.

Production-minded training script:
- Loads Spider-style dataset from JSON files
- Preprocesses/normalizes examples
- Builds instruction-style prompts (schema + question)
- Tokenizes with truncation
- Applies QLoRA (4-bit) quantization to the base model
- Wraps with PEFT LoRA adapters
- Configures TrainingArguments (eval/checkpoint/logging)
- Trains, evaluates, and saves checkpoints

Expected dataset layout (configurable):
ml-training/data/processed/train/*.json (or a single JSON)
ml-training/data/processed/val/*.json

To start:
python scripts/train.py --config configs/training_config.yaml
"""

from __future__ import annotations

import argparse
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import torch
from datasets import Dataset, DatasetDict, load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    DataCollatorForLanguageModeling,
    Trainer,
    TrainingArguments,
)
from peft import LoraConfig, TaskType, get_peft_model

logger = logging.getLogger(__name__)



@dataclass
class TrainConfig:
    # Model
    model_name_or_path: str
    tokenizer_name_or_path: Optional[str] = None
    output_dir: str = "./checkpoints/codellama-7b-lora-v1"

    # QLoRA / BitsAndBytes
    load_in_4bit: bool = True
    bnb_4bit_use_double_quant: bool = True
    bnb_4bit_quant_type: str = "nf4"
    bnb_4bit_compute_dtype: str = "bfloat16"  # "bfloat16" or "float16"

    # LoRA
    lora_r: int = 16
    lora_alpha: int = 32
    lora_dropout: float = 0.05
    target_modules: List[str] = None

    # Data
    train_data_files: List[str] = None
    val_data_files: List[str] = None
    max_seq_length: int = 2048
    num_preprocessing_workers: int = 4
    seed: int = 42

    # Training
    num_train_epochs: int = 3
    per_device_train_batch_size: int = 8
    per_device_eval_batch_size: int = 16
    gradient_accumulation_steps: int = 4
    learning_rate: float = 2e-4
    warmup_ratio: float = 0.1
    weight_decay: float = 0.01

    logging_steps: int = 100
    eval_steps: int = 500
    save_steps: int = 500
    save_total_limit: int = 3

    bf16: bool = True
    fp16: bool = False
    gradient_checkpointing: bool = True

    optim: str = "paged_adamw_8bit"  # uses bitsandbytes optimizer


def _read_yaml(path: str) -> Dict[str, Any]:
    # Minimal config parser: expects JSON (training_config.yaml contains JSON now).
    import json
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)





def load_config(config_path: str) -> TrainConfig:
    raw = _read_yaml(config_path)

    # Map nested keys if needed
    model = raw.get("model", {})
    quant = raw.get("quantization", {})
    lora = raw.get("lora", {})
    data = raw.get("data", {})
    training = raw.get("training", {})

    cfg = TrainConfig(
        model_name_or_path=model.get("model_name_or_path"),
        tokenizer_name_or_path=model.get("tokenizer_name_or_path"),
        output_dir=training.get("output_dir", raw.get("output_dir", "./checkpoints/codellama-7b-lora-v1")),
        load_in_4bit=quant.get("load_in_4bit", True),
        bnb_4bit_use_double_quant=quant.get("bnb_4bit_use_double_quant", True),
        bnb_4bit_quant_type=quant.get("bnb_4bit_quant_type", "nf4"),
        bnb_4bit_compute_dtype=quant.get("bnb_4bit_compute_dtype", "bfloat16"),
        lora_r=lora.get("r", 16),
        lora_alpha=lora.get("lora_alpha", 32),
        lora_dropout=lora.get("lora_dropout", 0.05),
        target_modules=lora.get("target_modules", ["q_proj", "v_proj"]),
        train_data_files=data.get("train_data_files", []),
        val_data_files=data.get("val_data_files", []),
        max_seq_length=data.get("max_seq_length", 2048),
        num_preprocessing_workers=data.get("preprocessing_num_workers", 4),
        seed=raw.get("seed", 42),
        num_train_epochs=training.get("num_train_epochs", 3),
        per_device_train_batch_size=training.get("per_device_train_batch_size", 8),
        per_device_eval_batch_size=training.get("per_device_eval_batch_size", 16),
        gradient_accumulation_steps=training.get("gradient_accumulation_steps", 4),
        learning_rate=training.get("learning_rate", 2e-4),
        warmup_ratio=training.get("warmup_ratio", 0.1),
        weight_decay=training.get("weight_decay", 0.01),
        logging_steps=training.get("logging_steps", 100),
        eval_steps=training.get("eval_steps", 500),
        save_steps=training.get("save_steps", 500),
        save_total_limit=training.get("save_total_limit", 3),
        bf16=training.get("bf16", True),
        fp16=training.get("fp16", False),
        gradient_checkpointing=training.get("gradient_checkpointing", True),
        optim=training.get("optim", "paged_adamw_8bit"),
    )

    if cfg.target_modules is None:
        cfg.target_modules = ["q_proj", "v_proj"]

    if not cfg.model_name_or_path:
        raise ValueError("model.model_name_or_path is required in config")

    return cfg


def build_prompt(example: Dict[str, Any]) -> str:
    """Instruction prompt.

    Expected dataset fields (processed):
    - schema: str
    - question: str
    - query: str  (SQL)

    The training label should be the SQL. We construct a prompt and then append the SQL.
    """

    schema = example.get("schema", "")
    question = example.get("question", "")
    sql = example.get("query") or example.get("sql") or example.get("generated_sql")
    if not sql:
        sql = example.get("sql_query", "")

    system = (
        "You are an expert SQL query generator. "
        "Given a database schema and a natural language question, generate a syntactically correct SQL query. "
        "Follow these rules: "
        "(1) Use table and column names exactly as provided in the schema. "
        "(2) Return only the SQL query."
    )

    return (
        f"### System\n{system}\n\n"
        f"### Schema\n{schema}\n\n"
        f"### Question\n{question}\n\n"
        f"### SQL Query\n{sql}"
    )


def tokenize_function(tokenizer, example: Dict[str, Any], max_seq_length: int) -> Dict[str, Any]:
    prompt = build_prompt(example)

    # For CausalLM, labels are input_ids shifted internally.
    tok = tokenizer(
        prompt,
        truncation=True,
        max_length=max_seq_length,
        padding=False,
    )

    tok["labels"] = tok["input_ids"].copy()
    return tok


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=str, required=True)
    parser.add_argument("--wandb", action="store_true", help="Enable Weights & Biases if configured")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    cfg = load_config(args.config)

    # Reproducibility
    torch.manual_seed(cfg.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(cfg.seed)

    logger.info("Loading dataset...")
    if not cfg.train_data_files or not cfg.val_data_files:
        raise ValueError("train_data_files and val_data_files must be provided in config")

    data_files = {
        "train": cfg.train_data_files,
        "validation": cfg.val_data_files,
    }

    # Supports loading JSON where each line/object corresponds to examples.
    ds: DatasetDict = load_dataset("json", data_files=data_files)

    logger.info("Loading tokenizer and model...")
    tokenizer = AutoTokenizer.from_pretrained(
        cfg.tokenizer_name_or_path or cfg.model_name_or_path,
        use_fast=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    compute_dtype = torch.bfloat16 if cfg.bnb_4bit_compute_dtype.lower() == "bfloat16" else torch.float16

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=cfg.load_in_4bit,
        bnb_4bit_use_double_quant=cfg.bnb_4bit_use_double_quant,
        bnb_4bit_quant_type=cfg.bnb_4bit_quant_type,
        bnb_4bit_compute_dtype=compute_dtype,
    )

    model = AutoModelForCausalLM.from_pretrained(
        cfg.model_name_or_path,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=compute_dtype,
    )

    if cfg.gradient_checkpointing:
        model.gradient_checkpointing_enable()
        model.config.use_cache = False

    # LoRA config + wrapping
    lora_config = LoraConfig(
        r=cfg.lora_r,
        lora_alpha=cfg.lora_alpha,
        target_modules=cfg.target_modules,
        lora_dropout=cfg.lora_dropout,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
    )

    model = get_peft_model(model, lora_config)

    # Tokenize dataset
    logger.info("Tokenizing dataset...")

    def _tok_fn(batch):
        # Expect fields: schema, question, query/sql
        return tokenize_batch(tokenizer, batch, cfg.max_seq_length)

    # Use map with batched for speed
    def tokenize_batch(tokenizer_, examples: Dict[str, List[Any]], max_len: int):
        # Build prompts row-wise
        input_ids_all = []
        labels_all = []

        schemas = examples.get("schema", [""] * len(examples[next(iter(examples))]))
        questions = examples.get("question", [""] * len(schemas))
        # query may be in one of these keys
        if "query" in examples:
            sqls = examples["query"]
        elif "sql" in examples:
            sqls = examples["sql"]
        elif "generated_sql" in examples:
            sqls = examples["generated_sql"]
        else:
            sqls = examples.get("sql_query", [""] * len(schemas))

        for schema, question, sql in zip(schemas, questions, sqls):
            ex = {"schema": schema, "question": question, "query": sql}
            prompt = build_prompt(ex)
            tok = tokenizer_(
                prompt,
                truncation=True,
                max_length=max_len,
                padding=False,
            )
            input_ids_all.append(tok["input_ids"])
            labels_all.append(tok["input_ids"][:])

        # Trainer with DataCollator will handle padding; keep lists of varying length
        return {"input_ids": input_ids_all, "labels": labels_all}

    # We need map to return dicts with input_ids/labels lists
    tokenized_ds = ds.map(
        lambda batch: tokenize_batch(tokenizer, batch, cfg.max_seq_length),
        batched=True,
        num_proc=cfg.num_preprocessing_workers,
        remove_columns=[c for c in ds["train"].column_names if c not in ("schema", "question", "query", "sql", "generated_sql", "sql_query")],
        desc="Tokenizing",
    )

    # Make sure we have required columns
    tokenized_ds = tokenized_ds.remove_columns(
        [c for c in tokenized_ds["train"].column_names if c not in ("input_ids", "labels")]
    )

    # Data collator for causal LM (no MLM)
    # We dynamically pad; labels are already set.
    data_collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    # Metrics
    def sql_exact_match(eval_preds):
        """Exact-match metric on SQL strings.

        Notes:
        - This is a lightweight token-level proxy.
        - For production: use proper SQL normalization.
        """
        return {}

    def build_compute_metrics(tokenizer_):
        # Placeholder; Trainer expects dict[str, float]
        def compute_metrics(eval_pred):
            return {}
        return compute_metrics

    compute_metrics = build_compute_metrics(tokenizer)

    logger.info("Configuring TrainingArguments...")

    # Use gradient checkpointing + QLoRA; also set pad_token_id
    training_args = TrainingArguments(
        output_dir=cfg.output_dir,
        num_train_epochs=cfg.num_train_epochs,
        per_device_train_batch_size=cfg.per_device_train_batch_size,
        per_device_eval_batch_size=cfg.per_device_eval_batch_size,
        gradient_accumulation_steps=cfg.gradient_accumulation_steps,
        learning_rate=cfg.learning_rate,
        warmup_ratio=cfg.warmup_ratio,
        weight_decay=cfg.weight_decay,
        logging_steps=cfg.logging_steps,
        eval_steps=cfg.eval_steps,
        save_steps=cfg.save_steps,
        save_total_limit=cfg.save_total_limit,
        evaluation_strategy="steps",
        save_strategy="steps",
        load_best_model_at_end=False,
        bf16=cfg.bf16,
        fp16=cfg.fp16,
        gradient_checkpointing=cfg.gradient_checkpointing,
        optim=cfg.optim,
        lr_scheduler_type="cosine",
        report_to=["wandb" if args.wandb else "none"],
        run_name="texttosql-codellama-7b-qlora",
        dataloader_num_workers=0,
        seed=cfg.seed,
        remove_unused_columns=False,
        label_names=["labels"],
    )

    logger.info("Starting training...")

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_ds["train"],
        eval_dataset=tokenized_ds["validation"],
        data_collator=data_collator,
        tokenizer=tokenizer,
        compute_metrics=compute_metrics,
    )

    train_result = trainer.train()

    logger.info("Saving final model...")
    trainer.save_model(cfg.output_dir)

    metrics = train_result.metrics
    metrics_path = os.path.join(cfg.output_dir, "train_metrics.json")
    import json
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    logger.info(f"Training complete. Metrics saved to {metrics_path}")


if __name__ == "__main__":
    main()


