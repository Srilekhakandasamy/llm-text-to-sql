"""SQL validation service.

Ensures generated SQL is safe to execute.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from app.security.sql_injection_guard import is_sql_injection_safe

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SQLValidationResult:
    is_safe: bool
    error_message: str = ""


class SQLValidationService:
    def validate(self, sql: str) -> SQLValidationResult:
        ok, err = is_sql_injection_safe(sql)
        return SQLValidationResult(is_safe=ok, error_message=err)

