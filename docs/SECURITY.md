# Security

This project includes multi-layer SQL injection prevention and safe query execution.

See:
- `backend/app/security/sql_injection_guard.py`
- `backend/app/security/*`

Operational best practices:
- Use a read-only DB user.
- Enforce LIMIT/timeout on generated SQL.
- Log blocked attempts in `audit_logs`.

