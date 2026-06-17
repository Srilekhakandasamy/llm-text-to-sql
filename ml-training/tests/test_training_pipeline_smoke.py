"""Smoke tests for training pipeline.

These tests are intentionally lightweight: they validate imports and basic
prompt formatting/tokenization wiring.

To run:
  pytest -q
"""

from __future__ import annotations

import pytest


def test_prompt_build_smoke():
    from ml_training.src.prompting import build_text_to_sql_prompt

    ex = {
        "schema": "Table: t(a INT)",
        "question": "What is a?",
        "query": "SELECT a FROM t",
    }

    prompt = build_text_to_sql_prompt(ex)
    assert "### Schema" in prompt
    assert "### SQL Query" in prompt
    assert "SELECT" in prompt


def test_tokenization_smoke():
    pytest.importorskip("transformers")
    pytest.importorskip("torch")

    from ml_training.src.tokenization import tokenize_example
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
    ex = {
        "schema": "Table: t(a INT)",
        "question": "What is a?",
        "query": "SELECT a FROM t",
    }

    out = tokenize_example(tokenizer, ex, max_seq_length=64)
    assert "input_ids" in out
    assert "labels" in out
    assert len(out["input_ids"]) == len(out["labels"])

