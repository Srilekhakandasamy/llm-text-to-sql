"""Tokenization utilities for fine-tuning.

Transformers/Trainer expects tokenized inputs with:
  - input_ids: list[int]
  - labels: list[int] (for CausalLM, typically equal to input_ids)

We keep tokenization logic in one place so it can be reused.
"""

from __future__ import annotations

from typing import Any, Dict

from .prompting import build_text_to_sql_prompt


def tokenize_example(tokenizer, example: Dict[str, Any], max_seq_length: int) -> Dict[str, Any]:
    """Tokenize a single example into {input_ids, labels}."""

    prompt = build_text_to_sql_prompt(example)

    tok = tokenizer(
        prompt,
        truncation=True,
        max_length=max_seq_length,
        padding=False,
    )

    # For CausalLM, labels are the same as input_ids.
    # (Trainer shifts internally based on model architecture.)
    tok["labels"] = tok["input_ids"].copy()
    return tok

