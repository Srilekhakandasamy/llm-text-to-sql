"""Spider preprocessing -> processed JSON for training.

This script converts Spider-style examples into the simplified format
expected by the fine-tuning pipeline.

Input expectations (customizable):
- You already downloaded Spider JSON files into ml-training/data/raw/spider/
  (e.g., train_spider.json, dev.json, tables.json)

Output expectations:
- Writes processed datasets to:
    ml-training/data/processed/train/train.json
    ml-training/data/processed/val/val.json

Output example schema:
  {
    "db_id": "...",
    "schema": "Table: ...\nForeign Key: ...",
    "question": "...",
    "query": "SELECT ..."
  }

NOTE:
- This is a production-ready scaffold that includes:
  - schema building
  - prompt-friendly formatting
  - deterministic output

You may need to tweak the exact Spider field names depending on your
Spider JSON version.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_sql(sql: str) -> str:
    # Minimal normalization; production could use sqlparse/sqlglot.
    return " ".join(sql.strip().split())


def format_schema_for_prompt(db_id: str, tables_meta: Dict[str, Any]) -> str:
    """Format Spider tables/tokens into a compact, prompt-friendly schema."""
    meta = tables_meta[db_id]

    lines: List[str] = []
    # tables: {table_names, column_names, column_types}
    column_names = meta["column_names"]
    column_types = meta["column_types"]
    table_names = meta["table_names"]

    # Build per-table columns
    per_table_cols: Dict[str, List[str]] = {t: [] for t in table_names}

    for (t_idx, col_name), col_type in zip(column_names, column_types):
        if t_idx == -1:
            continue  # wildcard column
        table = table_names[t_idx]
        per_table_cols[table].append(f"{col_name} {col_type}")

    for table in table_names:
        cols = ", ".join(per_table_cols[table])
        lines.append(f"Table: {table}({cols})")

    # Foreign keys
    for from_col, to_col in meta.get("foreign_keys", []):
        from_t_idx, from_name = column_names[from_col]
        to_t_idx, to_name = column_names[to_col]
        if from_t_idx == -1 or to_t_idx == -1:
            continue
        lines.append(
            f"Foreign Key: {table_names[from_t_idx]}.{from_name} -> {table_names[to_t_idx]}.{to_name}"
        )

    return "\n".join(lines)


def build_processed_dataset(examples: List[Dict[str, Any]], tables_meta: Dict[str, Any]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []

    for ex in examples:
        db_id = ex["db_id"]
        schema = format_schema_for_prompt(db_id, tables_meta)

        # Spider uses 'question' and 'query'
        question = ex.get("question", "")
        query = ex.get("query", "")

        out.append(
            {
                "db_id": db_id,
                "schema": schema,
                "question": question,
                "query": normalize_sql(query),
            }
        )

    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw_dir", type=str, default="./ml-training/data/raw/spider")
    parser.add_argument("--out_dir", type=str, default="./ml-training/data/processed")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    out_dir = Path(args.out_dir)

    train_path = raw_dir / "train_spider.json"
    dev_path = raw_dir / "dev.json"
    tables_path = raw_dir / "tables.json"

    logger.info("Loading Spider JSON...")
    tables = load_json(str(tables_path))
    train = load_json(str(train_path))
    dev = load_json(str(dev_path))

    # tables is a list in some versions; normalize to dict keyed by db_id
    if isinstance(tables, list):
        tables_meta = {t["db_id"]: t for t in tables}
    else:
        tables_meta = {t["db_id"]: t for t in tables}

    logger.info("Preprocessing train split...")
    processed_train = build_processed_dataset(train, tables_meta)

    logger.info("Preprocessing dev split...")
    processed_val = build_processed_dataset(dev, tables_meta)

    # Write
    (out_dir / "train").mkdir(parents=True, exist_ok=True)
    (out_dir / "val").mkdir(parents=True, exist_ok=True)

    train_out = out_dir / "train" / "train.json"
    val_out = out_dir / "val" / "val.json"

    logger.info(f"Writing: {train_out}")
    with open(train_out, "w", encoding="utf-8") as f:
        json.dump(processed_train, f, ensure_ascii=False)

    logger.info(f"Writing: {val_out}")
    with open(val_out, "w", encoding="utf-8") as f:
        json.dump(processed_val, f, ensure_ascii=False)

    logger.info("Done.")


if __name__ == "__main__":
    main()

