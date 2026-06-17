"""
Custom exceptions for the application
"""


class TextToSQLException(Exception):
    """Base exception for TextToSQL application"""
    pass


class DatabaseException(TextToSQLException):
    """Database-related exceptions"""
    pass


class ModelException(TextToSQLException):
    """Model-related exceptions"""
    pass


class ValidationException(TextToSQLException):
    """Validation-related exceptions"""
    pass


class SecurityException(TextToSQLException):
    """Security-related exceptions"""
    pass


class InferenceException(TextToSQLException):
    """Inference-related exceptions"""
    pass
