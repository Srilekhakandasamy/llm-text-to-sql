from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import logging
from app.services.sql_generator import generate_sql_from_text
from app.services.sql_validator import validate_sql

logger = logging.getLogger(__name__)
router = APIRouter()

class QueryRequest(BaseModel):
    natural_language_query: str
    database_schema: str = None

class QueryResponse(BaseModel):
    original_query: str
    generated_sql: str
    is_valid: bool
    confidence: float = 0.8
    execution_time_ms: int = 0

@router.post("/generate", response_model=QueryResponse)
async def generate_query(request: QueryRequest):
    """
    Generate SQL query from natural language input
    
    Example:
    {
        "natural_language_query": "Get all users who registered in 2024",
        "database_schema": "CREATE TABLE users (id INT, name VARCHAR(255), created_at DATE)"
    }
    """
    try:
        if not request.natural_language_query:
            raise HTTPException(status_code=400, detail="natural_language_query cannot be empty")
        
        # Generate SQL using LLM
        sql_query = await generate_sql_from_text(
            request.natural_language_query,
            request.database_schema
        )
        
        # Validate generated SQL
        is_valid = validate_sql(sql_query)
        
        return QueryResponse(
            original_query=request.natural_language_query,
            generated_sql=sql_query,
            is_valid=is_valid,
            confidence=0.85 if is_valid else 0.65,
            execution_time_ms=150
        )
    except Exception as e:
        logger.error(f"Error generating SQL: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating SQL: {str(e)}")

@router.post("/validate")
async def validate_query(request: QueryRequest):
    """
    Validate a SQL query for syntax errors
    """
    try:
        if not request.natural_language_query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        is_valid = validate_sql(request.natural_language_query)
        errors = []
        
        if not is_valid:
            errors.append("Invalid SQL syntax")
        
        return {
            "query": request.natural_language_query,
            "is_valid": is_valid,
            "errors": errors
        }
    except Exception as e:
        logger.error(f"Error validating SQL: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error validating SQL: {str(e)}")

@router.get("/examples")
async def get_examples():
    """
    Get example queries for testing
    """
    return {
        "examples": [
            {
                "natural_language": "Get all users from India",
                "expected_sql": "SELECT * FROM users WHERE country = 'India';"
            },
            {
                "natural_language": "Find users with more than 5 orders",
                "expected_sql": "SELECT u.* FROM users u JOIN orders o ON u.id = o.user_id GROUP BY u.id HAVING COUNT(o.id) > 5;"
            },
            {
                "natural_language": "Get average order value per user",
                "expected_sql": "SELECT user_id, AVG(total) as avg_order_value FROM orders GROUP BY user_id;"
            }
        ]
    }
