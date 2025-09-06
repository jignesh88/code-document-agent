"""Utility decorators for error handling, logging, and monitoring."""

import time
import functools
from typing import Any, Callable, Optional, Type, Union
import asyncio
from contextlib import contextmanager

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from .exceptions import CodeAgentException, TimeoutError, ProcessingError
from .logging import log_function_call, log_error, log_performance_metrics

logger = structlog.get_logger(__name__)


def handle_exceptions(
    default_return: Any = None,
    reraise: bool = True,
    log_error: bool = True,
    exception_types: Optional[tuple] = None
):
    """Decorator for handling exceptions with logging and optional default return."""
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if exception_types and not isinstance(e, exception_types):
                    raise
                
                if log_error:
                    logger.error(
                        "Exception in function",
                        function=func.__name__,
                        error_type=type(e).__name__,
                        error_message=str(e),
                        args_count=len(args),
                        kwargs_keys=list(kwargs.keys())
                    )
                
                if reraise:
                    raise
                return default_return
        
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                if exception_types and not isinstance(e, exception_types):
                    raise
                
                if log_error:
                    logger.error(
                        "Exception in async function",
                        function=func.__name__,
                        error_type=type(e).__name__,
                        error_message=str(e),
                        args_count=len(args),
                        kwargs_keys=list(kwargs.keys())
                    )
                
                if reraise:
                    raise
                return default_return
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper
    
    return decorator


def log_execution_time(include_args: bool = False, include_result: bool = False):
    """Decorator for logging function execution time."""
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                
                log_data = {
                    "function": func.__name__,
                    "duration_seconds": duration,
                    "success": True
                }
                
                if include_args:
                    log_data["args_count"] = len(args)
                    log_data["kwargs_keys"] = list(kwargs.keys())
                
                if include_result and result is not None:
                    log_data["result_type"] = type(result).__name__
                    log_data["result_length"] = len(result) if hasattr(result, '__len__') else None
                
                logger.info("Function execution completed", **log_data)
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                logger.error(
                    "Function execution failed",
                    function=func.__name__,
                    duration_seconds=duration,
                    error=str(e),
                    success=False
                )
                raise
        
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                
                log_data = {
                    "function": func.__name__,
                    "duration_seconds": duration,
                    "success": True
                }
                
                if include_args:
                    log_data["args_count"] = len(args)
                    log_data["kwargs_keys"] = list(kwargs.keys())
                
                if include_result and result is not None:
                    log_data["result_type"] = type(result).__name__
                    log_data["result_length"] = len(result) if hasattr(result, '__len__') else None
                
                logger.info("Async function execution completed", **log_data)
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                logger.error(
                    "Async function execution failed",
                    function=func.__name__,
                    duration_seconds=duration,
                    error=str(e),
                    success=False
                )
                raise
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper
    
    return decorator


def timeout(seconds: float, error_message: Optional[str] = None):
    """Decorator for adding timeout to functions."""
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if asyncio.iscoroutinefunction(func):
                # For async functions, we can't use this decorator directly
                raise ValueError("Use async_timeout for async functions")
            
            # For sync functions, use threading
            import threading
            import queue
            
            result_queue = queue.Queue()
            exception_queue = queue.Queue()
            
            def target():
                try:
                    result = func(*args, **kwargs)
                    result_queue.put(result)
                except Exception as e:
                    exception_queue.put(e)
            
            thread = threading.Thread(target=target)
            thread.start()
            thread.join(timeout=seconds)
            
            if thread.is_alive():
                # Timeout occurred
                msg = error_message or f"Function {func.__name__} timed out after {seconds} seconds"
                raise TimeoutError(msg, timeout_seconds=seconds)
            
            if not exception_queue.empty():
                raise exception_queue.get()
            
            if not result_queue.empty():
                return result_queue.get()
            
            # This shouldn't happen
            raise ProcessingError(f"Unexpected state in timeout decorator for {func.__name__}")
        
        return wrapper
    
    return decorator


def async_timeout(seconds: float, error_message: Optional[str] = None):
    """Decorator for adding timeout to async functions."""
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(func(*args, **kwargs), timeout=seconds)
            except asyncio.TimeoutError:
                msg = error_message or f"Function {func.__name__} timed out after {seconds} seconds"
                raise TimeoutError(msg, timeout_seconds=seconds)
        
        return wrapper
    
    return decorator


def rate_limit(max_calls: int, time_window: float):
    """Decorator for rate limiting function calls."""
    
    def decorator(func: Callable) -> Callable:
        calls = []
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            
            # Remove old calls outside the time window
            while calls and calls[0] <= now - time_window:
                calls.pop(0)
            
            # Check if we're at the limit
            if len(calls) >= max_calls:
                sleep_time = calls[0] + time_window - now
                if sleep_time > 0:
                    from .exceptions import RateLimitError
                    raise RateLimitError(
                        f"Rate limit exceeded for {func.__name__}. Max {max_calls} calls per {time_window} seconds",
                        retry_after=int(sleep_time) + 1
                    )
            
            calls.append(now)
            return func(*args, **kwargs)
        
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            now = time.time()
            
            # Remove old calls outside the time window
            while calls and calls[0] <= now - time_window:
                calls.pop(0)
            
            # Check if we're at the limit
            if len(calls) >= max_calls:
                sleep_time = calls[0] + time_window - now
                if sleep_time > 0:
                    from .exceptions import RateLimitError
                    raise RateLimitError(
                        f"Rate limit exceeded for {func.__name__}. Max {max_calls} calls per {time_window} seconds",
                        retry_after=int(sleep_time) + 1
                    )
            
            calls.append(now)
            return await func(*args, **kwargs)
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper
    
    return decorator


def retry_with_backoff(
    max_attempts: int = 3,
    initial_wait: float = 1.0,
    max_wait: float = 60.0,
    exponential_base: float = 2.0,
    exception_types: tuple = (Exception,)
):
    """Decorator for retrying functions with exponential backoff."""
    
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=initial_wait, max=max_wait, exp_base=exponential_base),
        retry=lambda retry_state: isinstance(retry_state.outcome.exception(), exception_types),
        reraise=True
    )


def validate_input(**validators):
    """Decorator for input validation."""
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Get function signature
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Validate each parameter
            for param_name, validator in validators.items():
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    if not validator(value):
                        from .exceptions import ValidationError
                        raise ValidationError(
                            f"Validation failed for parameter '{param_name}' in function '{func.__name__}'",
                            field=param_name,
                            value=value
                        )
            
            return func(*args, **kwargs)
        
        return wrapper
    
    return decorator


@contextmanager
def error_context(operation: str, **context_data):
    """Context manager for adding error context."""
    try:
        yield
    except Exception as e:
        logger.error(
            f"Error in {operation}",
            operation=operation,
            error_type=type(e).__name__,
            error_message=str(e),
            **context_data
        )
        raise


def performance_monitor(operation_name: str):
    """Decorator for monitoring performance metrics."""
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                
                log_performance_metrics(
                    operation=operation_name,
                    duration=duration,
                    metadata={
                        "function": func.__name__,
                        "success": True
                    }
                )
                
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                log_performance_metrics(
                    operation=operation_name,
                    duration=duration,
                    metadata={
                        "function": func.__name__,
                        "success": False,
                        "error": str(e)
                    }
                )
                raise
        
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                
                log_performance_metrics(
                    operation=operation_name,
                    duration=duration,
                    metadata={
                        "function": func.__name__,
                        "success": True
                    }
                )
                
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                log_performance_metrics(
                    operation=operation_name,
                    duration=duration,
                    metadata={
                        "function": func.__name__,
                        "success": False,
                        "error": str(e)
                    }
                )
                raise
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper
    
    return decorator