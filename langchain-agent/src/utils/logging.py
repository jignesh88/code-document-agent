"""Logging configuration and utilities."""

import sys
import logging
from typing import Any, Dict, Optional
from datetime import datetime
import json
import structlog
from config.settings import settings


class JSONRenderer:
    """Custom JSON renderer for structured logging."""
    
    def __call__(self, logger, method_name, event_dict):
        """Render log event as JSON."""
        return json.dumps(event_dict, default=str, ensure_ascii=False)


def configure_logging():
    """Configure structured logging with structlog."""
    
    # Configure standard logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper())
    )
    
    # Configure structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="ISO"),
        structlog.dev.ConsoleRenderer() if settings.app_env == "development" else JSONRenderer()
    ]
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    logger = structlog.get_logger(__name__)
    logger.info(
        "Logging configured",
        level=settings.log_level,
        environment=settings.app_env
    )


def get_logger(name: str) -> structlog.BoundLogger:
    """Get a structured logger instance."""
    return structlog.get_logger(name)


def log_function_call(func_name: str, args: tuple, kwargs: dict, duration: float, result: Any = None, error: Exception = None):
    """Log function call details."""
    logger = get_logger("function_calls")
    
    log_data = {
        "function": func_name,
        "args_count": len(args),
        "kwargs_keys": list(kwargs.keys()),
        "duration_seconds": duration,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if error:
        logger.error("Function call failed", error=str(error), **log_data)
    else:
        logger.info("Function call completed", **log_data)


def log_api_request(method: str, path: str, status_code: int, duration: float, user_id: Optional[str] = None):
    """Log API request details."""
    logger = get_logger("api_requests")
    
    logger.info(
        "API request",
        method=method,
        path=path,
        status_code=status_code,
        duration_seconds=duration,
        user_id=user_id,
        timestamp=datetime.utcnow().isoformat()
    )


def log_agent_interaction(session_id: str, user_message: str, agent_response: str, tools_used: list, duration: float):
    """Log agent interaction details."""
    logger = get_logger("agent_interactions")
    
    logger.info(
        "Agent interaction",
        session_id=session_id,
        user_message_length=len(user_message),
        agent_response_length=len(agent_response),
        tools_used=tools_used,
        duration_seconds=duration,
        timestamp=datetime.utcnow().isoformat()
    )


def log_error(error: Exception, context: Dict[str, Any] = None):
    """Log error with context."""
    logger = get_logger("errors")
    
    error_data = {
        "error_type": type(error).__name__,
        "error_message": str(error),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if context:
        error_data.update(context)
    
    logger.error("Error occurred", **error_data)


def log_performance_metrics(operation: str, duration: float, metadata: Dict[str, Any] = None):
    """Log performance metrics."""
    logger = get_logger("performance")
    
    metrics_data = {
        "operation": operation,
        "duration_seconds": duration,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if metadata:
        metrics_data.update(metadata)
    
    logger.info("Performance metric", **metrics_data)