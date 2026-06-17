"""
SQL validation and security checks
"""
import logging
import sqlparse
from typing import List, Tuple

logger = logging.getLogger(__name__)

# Dangerous SQL patterns
DANGEROUS_KEYWORDS = {
    "DROP", "DELETE", "TRUNCATE", "EXEC", "EXECUTE",
    "CREATE", "ALTER", "MODIFY", "GRANT", "REVOKE"
}

# Allowed keywords
ALLOWED_KEYWORDS = {
    "SELECT", "FROM", "WHERE", "JOIN", "LEFT", "RIGHT",
    "INNER", "OUTER", "ON", "GROUP", "BY", "ORDER",
    "HAVING", "LIMIT", "OFFSET", "AND", "OR", "NOT"
}


def is_sql_injection_safe(query: str) -> Tuple[bool, str]:
    """
    Validate SQL query for potential injection attempts.
    
    Returns:
        Tuple of (is_safe, error_message)
    """
    try:
        # Check for dangerous keywords
        tokens = sqlparse.parse(query)[0].tokens
        uppercase_tokens = [str(token).upper().strip() for token in tokens]
        
        for token in uppercase_tokens:
            # Skip empty and whitespace tokens
            if not token or token.isspace():
                continue
                
            # Check for dangerous keywords
            for keyword in DANGEROUS_KEYWORDS:
                if keyword in token:
                    return False, f"Dangerous keyword detected: {keyword}"
        
        # Check if it's a SELECT statement
        first_keyword = None
        for token in tokens:
            if token.is_whitespace:
                continue
            # Ignore comments
            if isinstance(token, sqlparse.sql.Comment):
                continue
            first_keyword = str(token).upper().strip()
            break
        
        if first_keyword != "SELECT":
            return False, "Only SELECT queries are allowed"
        
        return True, ""
    
    except Exception as e:
        logger.error(f"SQL validation error: {e}")
        return False, f"SQL validation failed: {str(e)}"


def extract_tables(query: str) -> List[str]:
    """Extract table names from a SQL query"""
    try:
        parsed = sqlparse.parse(query)[0]
        tables = []
        
        # Simple extraction logic - can be enhanced
        tokens = list(parsed.flatten())
        from_idx = None
        
        for i, token in enumerate(tokens):
            if token.ttype is None and str(token).upper() == "FROM":
                from_idx = i
                break
        
        if from_idx:
            # Get next non-whitespace token
            for i in range(from_idx + 1, len(tokens)):
                token = tokens[i]
                if not token.is_whitespace and token.ttype is None:
                    tables.append(str(token))
                    break
        
        return tables
    except Exception as e:
        logger.error(f"Error extracting tables: {e}")
        return []


def format_sql(query: str) -> str:
    """Format SQL query for display"""
    try:
        formatted = sqlparse.format(
            query,
            reindent=True,
            keyword_case='upper'
        )
        return formatted
    except Exception as e:
        logger.error(f"Error formatting SQL: {e}")
        return query
