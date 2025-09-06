"""Custom exceptions for the Code Agent system."""

from typing import Optional, Dict, Any


class CodeAgentException(Exception):
    """Base exception for Code Agent system."""
    
    def __init__(self, message: str, error_code: Optional[str] = None, context: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.context = context or {}


class ConfigurationError(CodeAgentException):
    """Raised when there's a configuration issue."""
    
    def __init__(self, message: str, missing_config: Optional[str] = None):
        super().__init__(message, "CONFIGURATION_ERROR")
        self.missing_config = missing_config


class AuthenticationError(CodeAgentException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTHENTICATION_ERROR")


class AuthorizationError(CodeAgentException):
    """Raised when authorization fails."""
    
    def __init__(self, message: str = "Access denied"):
        super().__init__(message, "AUTHORIZATION_ERROR")


class ValidationError(CodeAgentException):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, field: Optional[str] = None, value: Optional[Any] = None):
        super().__init__(message, "VALIDATION_ERROR")
        self.field = field
        self.value = value


class ProcessingError(CodeAgentException):
    """Raised when processing fails."""
    
    def __init__(self, message: str, operation: Optional[str] = None):
        super().__init__(message, "PROCESSING_ERROR")
        self.operation = operation


class ExternalServiceError(CodeAgentException):
    """Raised when external service call fails."""
    
    def __init__(self, message: str, service: Optional[str] = None, status_code: Optional[int] = None):
        super().__init__(message, "EXTERNAL_SERVICE_ERROR")
        self.service = service
        self.status_code = status_code


class RateLimitError(CodeAgentException):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded", retry_after: Optional[int] = None):
        super().__init__(message, "RATE_LIMIT_ERROR")
        self.retry_after = retry_after


class TimeoutError(CodeAgentException):
    """Raised when operation times out."""
    
    def __init__(self, message: str, timeout_seconds: Optional[float] = None):
        super().__init__(message, "TIMEOUT_ERROR")
        self.timeout_seconds = timeout_seconds


class ResourceError(CodeAgentException):
    """Raised when resource limit is reached."""
    
    def __init__(self, message: str, resource_type: Optional[str] = None):
        super().__init__(message, "RESOURCE_ERROR")
        self.resource_type = resource_type


class ModelError(CodeAgentException):
    """Raised when LLM model encounters an error."""
    
    def __init__(self, message: str, model_name: Optional[str] = None):
        super().__init__(message, "MODEL_ERROR")
        self.model_name = model_name


class ContextError(CodeAgentException):
    """Raised when context management fails."""
    
    def __init__(self, message: str, session_id: Optional[str] = None):
        super().__init__(message, "CONTEXT_ERROR")
        self.session_id = session_id


class TaskExecutionError(CodeAgentException):
    """Raised when task execution fails."""
    
    def __init__(self, message: str, task_id: Optional[str] = None, task_name: Optional[str] = None):
        super().__init__(message, "TASK_EXECUTION_ERROR")
        self.task_id = task_id
        self.task_name = task_name


class DatabaseError(CodeAgentException):
    """Raised when database operation fails."""
    
    def __init__(self, message: str, operation: Optional[str] = None):
        super().__init__(message, "DATABASE_ERROR")
        self.operation = operation


class VectorStoreError(CodeAgentException):
    """Raised when vector store operation fails."""
    
    def __init__(self, message: str, operation: Optional[str] = None):
        super().__init__(message, "VECTOR_STORE_ERROR")
        self.operation = operation


class CodeAnalysisError(CodeAgentException):
    """Raised when code analysis fails."""
    
    def __init__(self, message: str, file_path: Optional[str] = None, language: Optional[str] = None):
        super().__init__(message, "CODE_ANALYSIS_ERROR")
        self.file_path = file_path
        self.language = language


class CodeGenerationError(CodeAgentException):
    """Raised when code generation fails."""
    
    def __init__(self, message: str, requirements: Optional[str] = None, language: Optional[str] = None):
        super().__init__(message, "CODE_GENERATION_ERROR")
        self.requirements = requirements
        self.language = language