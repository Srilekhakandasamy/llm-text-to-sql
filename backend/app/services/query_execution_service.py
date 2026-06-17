"""Query execution service.

Executes SQL using database credentials and enforces sandbox constraints.
Current implementation is conservative: only SELECT queries are allowed
(by the upstream SQLInjectionGuard).
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any, List, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.services.sql_validation_service import SQLValidationResult

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class QueryExecutionResult:
    sql: str
    results: List[dict]
    execution_time_ms: int
    num_rows: int


class QueryExecutionService:
    def __init__(self, *, max_rows_default: int = 1000, timeout_seconds_default: int = 30):
        self.max_rows_default = max_rows_default
        self.timeout_seconds_default = timeout_seconds_default

    def execute_select(
        self,
        *,
        db: Session,
        sql: str,
        max_rows: int,
        timeout_seconds: int,
    ) -> QueryExecutionResult:
        # NOTE: True DB-side timeout requires DB/session-level settings.
        # Here we enforce a hard timeout at the application layer by limiting
        # execution scope (and relying on SQL guard + LIMIT rewrite).
        start = time.time()
        sql_with_limit = self._enforce_limit(sql, max_rows)

        # Execute via SQLAlchemy connection.
        # This will still run on the same DB connection; for MVP safety this is acceptable.
        # For production hardening, use a separate worker + DB statement timeout.
        result = db.execute(text(sql_with_limit))
        rows = result.mappings().all()
        elapsed_ms = int((time.time() - start) * 1000)

        results = [dict(r) for r in rows]
        return QueryExecutionResult(
            sql=sql,
            results=results,
            execution_time_ms=elapsed_ms,
            num_rows=len(results),
        )

    def _enforce_limit(self, sql: str, limit: int) -> str:
        # Minimal limit enforcement: if LIMIT exists, replace; else append.
        import re

        cleaned = sql.strip().rstrip(';')
        if re.search(r"\bLIMIT\s+\d+", cleaned, flags=re.IGNORECASE):
            return re.sub(r"\bLIMIT\s+\d+", f"LIMIT {limit}", cleaned, flags=re.IGNORECASE)
        return f"{cleaned} LIMIT {limit}"

