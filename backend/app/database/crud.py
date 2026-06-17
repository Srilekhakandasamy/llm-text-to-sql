"""
Database CRUD operations
"""
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta

from app.database.models import User, Query, Database, AuditLog


class UserCRUD:
    """User CRUD operations"""
    
    @staticmethod
    def get_by_username(db: Session, username: str):
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_by_email(db: Session, email: str):
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_by_id(db: Session, user_id: int):
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def create(db: Session, username: str, email: str, hashed_password: str):
        user = User(username=username, email=email, hashed_password=hashed_password)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


class QueryCRUD:
    """Query history CRUD operations"""
    
    @staticmethod
    def create(db: Session, user_id: int, question: str, database_id: str, **kwargs):
        query = Query(user_id=user_id, question=question, database_id=database_id, **kwargs)
        db.add(query)
        db.commit()
        db.refresh(query)
        return query
    
    @staticmethod
    def get_by_id(db: Session, query_id: int):
        return db.query(Query).filter(Query.id == query_id).first()
    
    @staticmethod
    def get_user_queries(db: Session, user_id: int, limit: int = 20, offset: int = 0):
        return db.query(Query)\
            .filter(Query.user_id == user_id)\
            .order_by(desc(Query.created_at))\
            .offset(offset)\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_recent(db: Session, days: int = 7):
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        return db.query(Query)\
            .filter(Query.created_at >= cutoff_date)\
            .order_by(desc(Query.created_at))\
            .all()


class DatabaseCRUD:
    """Database schema CRUD operations"""
    
    @staticmethod
    def get_by_id(db: Session, db_id: str):
        return db.query(Database).filter(Database.id == db_id).first()
    
    @staticmethod
    def list_active(db: Session):
        return db.query(Database).filter(Database.is_active == True).all()
    
    @staticmethod
    def create(db: Session, db_id: str, name: str, schema_info: dict):
        database = Database(id=db_id, name=name, schema_info=schema_info)
        db.add(database)
        db.commit()
        db.refresh(database)
        return database
    
    @staticmethod
    def update_schema(db: Session, db_id: str, schema_info: dict):
        database = DatabaseCRUD.get_by_id(db, db_id)
        if database:
            database.schema_info = schema_info
            database.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(database)
        return database


class AuditLogCRUD:
    """Audit log CRUD operations"""
    
    @staticmethod
    def create(db: Session, user_id: int, action: str, **kwargs):
        log = AuditLog(user_id=user_id, action=action, **kwargs)
        db.add(log)
        db.commit()
        db.refresh(log)
        return log
