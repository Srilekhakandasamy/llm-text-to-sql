"""Text-to-SQL service orchestration.

Implements the production pipeline:
1) Fetch schema
2) Build prompt
3) LLM inference
4) Validate SQL
5) Execute SQL
6) Return structured result
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

from sqlalchemy.orm import Session

from app.config import settings
from app.database.crud import DatabaseCRUD
from app.services.llm_inference_service import LLMInferenceService
from app.services.sql_validation_service import SQLValidationService
from app.services.query_execution_service import QueryExecutionService, QueryExecutionResult
from app.services.cache_service import get_cache

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TextToSQLResult:
    sql: str
    results: list[dict]
    generation_time_ms: int
    execution_time_ms: int
    num_rows: int


class TextToSQLService:
    def __init__(
        self,
        *,
        llm: Optional[LLMInferenceService] = None,
        validator: Optional[SQLValidationService] = None,
        executor: Optional[QueryExecutionService] = None,
    ):
        self.llm = llm or LLMInferenceService()
        self.validator = validator or SQLValidationService()
        self.executor = executor or QueryExecutionService()
        self.cache = get_cache()

    def build_prompt(self, *, schema: str, question: str) -> str:
        # Minimal prompt; can be replaced by a richer prompt builder.
        return (
            "### System\n"
            "You are an expert SQL query generator. Return ONLY SQL.\n"
            "Rules:\n"
            "- Use the exact table/column names from the schema.\n"
            "- Generate a single SELECT query.\n"
            "- Do not use modifying statements.\n\n"
            f"### Schema\n{schema}\n\n"
            f"### Question\n{question}\n\n"
            "### SQL Query\n"
        )

    def generate_and_run(
        self,
        *,
        db: Session,
        question: str,
        database_id: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        max_rows: int = 1000,
        timeout_seconds: int = 30,
    ) -> TextToSQLResult:
        # Try retrieving from cache first
        cached = self.cache.get(database_id, question)
        if cached:
            logger.info("Serving query response from cache")
            return TextToSQLResult(
                sql=cached["sql"],
                results=cached["results"],
                generation_time_ms=0,  # Cached query requires 0ms generation
                execution_time_ms=cached["execution_time_ms"],
                num_rows=cached["num_rows"],
            )

        database = DatabaseCRUD.get_by_id(db, database_id)
        if not database:
            database = DatabaseCRUD.get_by_id(db, f"{database_id}_db")
        if not database:
            raise ValueError(f"Database {database_id} not found")

        schema = database.schema_info
        # schema_info stored as JSON; convert to compact prompt text.
        # Keep it simple: caller can refine.
        schema_text = self._schema_to_text(schema)
        prompt = self.build_prompt(schema=schema_text, question=question)

        llm_max_tokens = max_tokens or settings.MAX_TOKENS
        llm_temperature = temperature if temperature is not None else settings.TEMPERATURE
        llm_top_p = top_p if top_p is not None else settings.TOP_P

        gen = self.llm.generate_sql(
            prompt=prompt,
            max_tokens=llm_max_tokens,
            temperature=llm_temperature,
            top_p=llm_top_p,
        )

        validation = self.validator.validate(gen.sql)
        if not validation.is_safe:
            raise PermissionError(validation.error_message)

        exec_result: QueryExecutionResult = self.executor.execute_select(
            db=db,
            sql=gen.sql,
            max_rows=max_rows,
            timeout_seconds=timeout_seconds,
        )

        # Store in cache
        self.cache.set(
            database_id,
            question,
            {
                "sql": gen.sql,
                "results": exec_result.results,
                "execution_time_ms": exec_result.execution_time_ms,
                "num_rows": exec_result.num_rows,
            }
        )

        return TextToSQLResult(
            sql=gen.sql,
            results=exec_result.results,
            generation_time_ms=gen.generation_time_ms,
            execution_time_ms=exec_result.execution_time_ms,
            num_rows=exec_result.num_rows,
        )

    @staticmethod
    def _schema_to_text(schema_info: dict) -> str:
        # schema_info expected to include tables/columns and relationships; we fall back gracefully.
        try:
            tables = schema_info.get("tables", [])
            fks = schema_info.get("foreign_keys", [])
        except AttributeError:
            return str(schema_info)

        lines = []
        for t in tables:
            name = t.get("name") or t.get("table") or ""
            cols = t.get("columns") or []
            col_parts = []
            for c in cols:
                col_name = c.get("name")
                col_type = c.get("type")
                nullable = c.get("nullable")
                meta = f"{col_name} {col_type}".strip()
                if nullable is False:
                    meta += " NOT NULL"
                col_parts.append(meta)
            cols_str = ", ".join(col_parts)
            if name:
                lines.append(f"Table: {name}({cols_str})")

        for fk in fks:
            lines.append(
                f"Foreign Key: {fk.get('from_table')}.{fk.get('from_column')} -> "
                f"{fk.get('to_table')}.{fk.get('to_column')}"
            )

        return "\n".join(lines) if lines else str(schema_info)

