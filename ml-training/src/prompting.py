"""Prompt building utilities for Text-to-SQL fine-tuning.

This module centralizes the instruction prompt so training + inference can share
formatting logic.
"""

from __future__ import annotations

from typing import Any, Dict


def build_text_to_sql_prompt(example: Dict[str, Any]) -> str:
    """Create an instruction-style prompt.

    Expected example fields:
      - schema: str
      - question: str
      - query/sql/generated_sql/sql_query: str (used as the SQL label)

    The returned string includes the SQL label appended after the instruction.
    """

    schema = example.get("schema", "")
    question = example.get("question", "")

    sql = (
        example.get("query")
        or example.get("sql")
        or example.get("generated_sql")
        or example.get("sql_query")
        or ""
    )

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

