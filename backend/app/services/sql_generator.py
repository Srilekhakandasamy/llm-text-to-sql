import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Simple rule-based SQL generator (no heavy ML required for demo)
# This can be replaced with actual LLM in production

SQL_TEMPLATES = {
    "select": "SELECT {columns} FROM {table}{where}{limit}",
    "insert": "INSERT INTO {table} ({columns}) VALUES ({values})",
    "update": "UPDATE {table} SET {updates}{where}",
    "delete": "DELETE FROM {table}{where}",
}

async def generate_sql_from_text(
    natural_language_query: str,
    database_schema: Optional[str] = None
) -> str:
    """
    Generate SQL from natural language query.
    
    For a production system, this would use an LLM like:
    - CodeLlama
    - GPT-3.5/4
    - PaLM
    - Other fine-tuned models
    
    For now, using rule-based approach for demo purposes.
    """
    
    query_lower = natural_language_query.lower()
    
    # Simple heuristic-based SQL generation
    if any(word in query_lower for word in ["get", "fetch", "find", "select", "show"]):
        return generate_select_query(natural_language_query, database_schema)
    elif any(word in query_lower for word in ["insert", "add", "create", "new"]):
        return generate_insert_query(natural_language_query)
    elif any(word in query_lower for word in ["update", "modify", "change"]):
        return generate_update_query(natural_language_query)
    elif any(word in query_lower for word in ["delete", "remove"]):
        return generate_delete_query(natural_language_query)
    else:
        # Default to SELECT
        return generate_select_query(natural_language_query, database_schema)

def generate_select_query(query: str, schema: Optional[str] = None) -> str:
    """Generate SELECT query from natural language"""
    query_lower = query.lower()
    
    # Extract table name
    table = "users"
    if "from" in query_lower:
        parts = query_lower.split("from")
        if len(parts) > 1:
            table = parts[1].strip().split()[0]
    
    # Extract columns
    columns = "*"
    if "name" in query_lower and "count" not in query_lower:
        columns = "name"
    elif "email" in query_lower:
        columns = "email"
    elif "id" in query_lower:
        columns = "id"
    
    # Build WHERE clause
    where_clause = ""
    if "where" in query_lower or "=" in query_lower:
        where_clause = " WHERE 1=1"
        
        if "active" in query_lower:
            where_clause += " AND status = 'active'"
        if "2024" in query_lower or "2023" in query_lower:
            where_clause += f" AND YEAR(created_at) = {query_lower.split()[-1]}"
        if "india" in query_lower or "us" in query_lower:
            country = "India" if "india" in query_lower else "USA"
            where_clause += f" AND country = '{country}'"
    
    # Build LIMIT clause
    limit_clause = " LIMIT 100"
    if "top" in query_lower or "limit" in query_lower:
        for i, word in enumerate(query_lower.split()):
            if word in ["top", "limit"] and i+1 < len(query_lower.split()):
                try:
                    limit_val = int(query_lower.split()[i+1])
                    limit_clause = f" LIMIT {limit_val}"
                except:
                    pass
    
    sql = f"SELECT {columns} FROM {table}{where_clause}{limit_clause};"
    logger.info(f"Generated SQL: {sql}")
    return sql

def generate_insert_query(query: str) -> str:
    """Generate INSERT query from natural language"""
    return "INSERT INTO users (name, email) VALUES ('John', 'john@example.com');"

def generate_update_query(query: str) -> str:
    """Generate UPDATE query from natural language"""
    return "UPDATE users SET status = 'active' WHERE id = 1;"

def generate_delete_query(query: str) -> str:
    """Generate DELETE query from natural language"""
    return "DELETE FROM users WHERE id = 1;"
