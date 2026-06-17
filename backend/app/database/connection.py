"""
Database connection and session management
"""
import logging
from sqlalchemy import create_engine, event, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

from app.config import settings

logger = logging.getLogger(__name__)

# Create engine
db_url = settings.DATABASE_URL
if not db_url:
    db_url = "sqlite:///./texttosql.db"

logger.info(f"Connecting to database: {db_url}")

if db_url.startswith("sqlite"):
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False},
        echo=settings.DEBUG,
    )
else:
    engine = create_engine(
        db_url,
        poolclass=QueuePool,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        echo=settings.DEBUG,
    )

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_db():
    """Initialize database on startup"""
    logger.info("Initializing database...")
    try:
        # Import models to create tables
        from app.database.models import Base
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
        
        # Seed database schemas and initial data
        from app.database.seed import seed_db
        db = SessionLocal()
        try:
            seed_db(db, engine)
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


def close_db():
    """Close database connection"""
    engine.dispose()
    logger.info("Database connection closed")
