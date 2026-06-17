import sqlparse
import logging

logger = logging.getLogger(__name__)

def validate_sql(sql_query: str) -> bool:
    """
    Validate SQL query for syntax errors
    """
    try:
        if not sql_query or not sql_query.strip():
            return False
        
        # Parse SQL
        parsed = sqlparse.parse(sql_query)
        
        if not parsed:
            return False
        
        # Check for valid statements
        for statement in parsed:
            if not statement.get_type():
                return False
            
            # Check for common SQL keywords
            statement_str = statement.value.upper()
            valid_keywords = ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP']
            
            if not any(keyword in statement_str for keyword in valid_keywords):
                return False
        
        return True
    except Exception as e:
        logger.error(f"SQL validation error: {str(e)}")
        return False

def get_sql_type(sql_query: str) -> str:
    """
    Determine the type of SQL query (SELECT, INSERT, UPDATE, DELETE, etc.)
    """
    try:
        parsed = sqlparse.parse(sql_query)
        if parsed:
            return parsed[0].get_type()
        return "UNKNOWN"
    except:
        return "UNKNOWN"

def extract_tables(sql_query: str) -> list:
    """
    Extract table names from SQL query
    """
    tables = []
    try:
        parsed = sqlparse.parse(sql_query)
        for statement in parsed:
            from sqlparse.sql import IdentifierList, Identifier
            for token in statement.tokens:
                if token.ttype is None:
                    if isinstance(token, IdentifierList):
                        for identifier in token.get_identifiers():
                            tables.append(str(identifier).strip())
                    elif isinstance(token, Identifier):
                        tables.append(str(token).strip())
    except Exception as e:
        logger.error(f"Error extracting tables: {str(e)}")
    
    return list(set(tables))

def sanitize_sql(sql_query: str) -> str:
    """
    Basic SQL sanitization (NOT for production - use parameterized queries)
    """
    # Remove comments
    sql_query = '\n'.join([line.split('--')[0] for line in sql_query.split('\n')])
    
    # Remove extra whitespace
    sql_query = ' '.join(sql_query.split())
    
    return sql_query.strip()
