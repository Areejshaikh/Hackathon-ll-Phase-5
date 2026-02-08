"""
Error handling and logging infrastructure for Todo Pro backend
"""

import logging
from typing import Dict, Any
from datetime import datetime
import traceback
from functools import wraps
from fastapi import HTTPException, status
import sys
import os


# Configure logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("app.log")
    ]
)

logger = logging.getLogger(__name__)


class TodoProException(HTTPException):
    """Base exception class for Todo Pro application"""
    
    def __init__(self, detail: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        super().__init__(status_code=status_code, detail=detail)
        self.timestamp = datetime.utcnow()
        logger.error(f"TodoProException: {detail}, Status: {status_code}, Timestamp: {self.timestamp}")


class ValidationError(TodoProException):
    """Exception raised for validation errors"""
    
    def __init__(self, detail: str):
        super().__init__(detail=detail, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


class AuthenticationError(TodoProException):
    """Exception raised for authentication errors"""
    
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)


class AuthorizationError(TodoProException):
    """Exception raised for authorization errors"""
    
    def __init__(self, detail: str = "Not authorized"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)


class ResourceNotFoundError(TodoProException):
    """Exception raised when a requested resource is not found"""
    
    def __init__(self, resource_type: str, resource_id: str):
        detail = f"{resource_type} with ID {resource_id} not found"
        super().__init__(detail=detail, status_code=status.HTTP_404_NOT_FOUND)


class DatabaseError(TodoProException):
    """Exception raised for database-related errors"""
    
    def __init__(self, detail: str = "Database error occurred"):
        super().__init__(detail=detail, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


def handle_exceptions(func):
    """Decorator to handle exceptions in API endpoints"""
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except TodoProException:
            # Re-raise TodoPro exceptions as they're already handled
            raise
        except HTTPException:
            # Re-raise FastAPI HTTP exceptions
            raise
        except Exception as e:
            # Log unexpected errors
            error_msg = f"Unexpected error in {func.__name__}: {str(e)}"
            logger.error(error_msg)
            logger.error(traceback.format_exc())
            
            # Raise a generic internal server error
            raise TodoProException(
                detail="An unexpected error occurred",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    return wrapper


def log_api_call(endpoint_name: str):
    """Decorator to log API calls"""
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = datetime.utcnow()
            logger.info(f"Starting API call: {endpoint_name}")
            
            try:
                result = func(*args, **kwargs)
                duration = (datetime.utcnow() - start_time).total_seconds()
                logger.info(f"API call {endpoint_name} completed successfully in {duration:.2f}s")
                return result
            except Exception as e:
                duration = (datetime.utcnow() - start_time).total_seconds()
                logger.error(f"API call {endpoint_name} failed after {duration:.2f}s: {str(e)}")
                raise
        
        return wrapper
    
    return decorator


def validate_input(validation_rules: Dict[str, Any]):
    """Decorator to validate input parameters"""
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Perform validation based on rules
            for param, rules in validation_rules.items():
                if param in kwargs:
                    value = kwargs[param]
                    
                    # Check required
                    if rules.get("required") and value is None:
                        raise ValidationError(f"{param} is required")
                    
                    # Check type
                    expected_type = rules.get("type")
                    if expected_type and not isinstance(value, expected_type):
                        raise ValidationError(f"{param} must be of type {expected_type.__name__}")
                    
                    # Check min/max length for strings
                    if isinstance(value, str):
                        min_len = rules.get("min_length", 0)
                        max_len = rules.get("max_length", float('inf'))
                        
                        if len(value) < min_len:
                            raise ValidationError(f"{param} must be at least {min_len} characters long")
                        
                        if len(value) > max_len:
                            raise ValidationError(f"{param} must be no more than {max_len} characters long")
                    
                    # Check min/max for numbers
                    if isinstance(value, (int, float)):
                        min_val = rules.get("min_value", float('-inf'))
                        max_val = rules.get("max_value", float('inf'))
                        
                        if value < min_val:
                            raise ValidationError(f"{param} must be at least {min_val}")
                        
                        if value > max_val:
                            raise ValidationError(f"{param} must be no more than {max_val}")
            
            return func(*args, **kwargs)
        
        return wrapper
    
    return decorator


# Initialize logger with app-specific configuration
def init_logger(name: str) -> logging.Logger:
    """Initialize a logger for a specific module"""
    module_logger = logging.getLogger(name)
    module_logger.setLevel(getattr(logging, LOG_LEVEL))
    return module_logger


# Export the main logger
main_logger = init_logger(__name__)