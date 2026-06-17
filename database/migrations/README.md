# Database migrations

This project uses two approaches for schema management:

1. **MVP runtime auto-create (SQLAlchemy)**
   - On backend startup, `backend/app/database/connection.py` calls `Base.metadata.create_all()`.
   - This is sufficient for local development.

