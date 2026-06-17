"""
Pydantic schemas for API v1
"""
from typing import Optional
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Natural language query request"""

    question: str = Field(..., description="Natural language question")
    database_id: str = Field(..., description="Target database ID")
    user_id: Optional[int] = Field(None, description="User ID")
    num_results: int = Field(10, ge=1, le=1000, description="Max rows to return")
    timeout_seconds: int = Field(30, ge=5, le=300, description="Max execution time")
    engine: Optional[str] = Field(None, description="LLM Engine override: mock, gemini, local")
    gemini_api_key: Optional[str] = Field(None, description="Optional Gemini API key")


class QueryResponse(BaseModel):
    """Query response model"""

    id: int
    question: str
    generated_sql: str

    status: str = "success"
    results: Optional[list[dict]] = None
    metadata: Optional[dict] = None

    error_message: Optional[str] = None



class DatabaseSchema(BaseModel):
    """Database schema information"""
    id: str
    name: str
    description: Optional[str] = None
    tables: Optional[list] = None


class UserBase(BaseModel):
    """Base user model"""
    username: str
    email: str


class UserCreate(UserBase):
    """User creation model"""
    password: str


class UserResponse(UserBase):
    """User response model"""
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True


class ExecuteSQLRequest(BaseModel):
    """Request model to execute custom raw SQL"""
    database_id: str
    sql: str
    num_results: int = Field(10, ge=1, le=1000)
    timeout_seconds: int = Field(30, ge=5, le=300)


class ExecuteSQLResponse(BaseModel):
    """Response model for custom SQL execution"""
    results: list[dict]
    execution_time_ms: int
    num_rows: int

