"""
Retry Handler - Gold Tier

Exponential backoff retry logic for API calls and network operations.

Features:
- Exponential backoff with jitter
- Maximum retry attempts
- Retry on specific exceptions
- Progress callbacks
- Logging

Usage:
    from retry_handler import retry_with_backoff
    
    @retry_with_backoff(max_attempts=5, backoff_factor=2)
    async def api_call():
        # Your API call here
        pass
"""

import asyncio
import random
import time
from functools import wraps
from typing import Callable, Any, Optional, Tuple, Type, List
from datetime import datetime


class RetryError(Exception):
    """Raised when all retry attempts fail."""

    def __init__(self, message: str, last_exception: Optional[Exception] = None, attempts: int = 0):
        super().__init__(message)
        self.last_exception = last_exception
        self.attempts = attempts


def retry_with_backoff(
    max_attempts: int = 5,
    backoff_factor: float = 2.0,
    max_delay: float = 60.0,
    jitter: bool = True,
    retryable_exceptions: Optional[Tuple[Type[Exception], ...]] = None,
    on_retry: Optional[Callable[[int, Exception, float], None]] = None,
):
    """
    Decorator for retry with exponential backoff.
    
    Args:
        max_attempts: Maximum number of retry attempts
        backoff_factor: Multiplier for delay between attempts
        max_delay: Maximum delay between attempts (seconds)
        jitter: Add random jitter to delay
        retryable_exceptions: Tuple of exception types to retry on
        on_retry: Optional callback called on each retry (attempt, exception, delay)
    
    Returns:
        Decorated function with retry logic
    
    Example:
        @retry_with_backoff(max_attempts=5, retryable_exceptions=(ConnectionError,))
        async def fetch_data():
            return await api_call()
    """
    
    if retryable_exceptions is None:
        retryable_exceptions = (Exception,)
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e
                    
                    if attempt == max_attempts:
                        raise RetryError(
                            f"All {max_attempts} attempts failed for {func.__name__}",
                            last_exception=e,
                            attempts=max_attempts,
                        )
                    
                    # Calculate delay with exponential backoff
                    delay = min(backoff_factor ** attempt, max_delay)
                    
                    if jitter:
                        # Add jitter: delay ± 25%
                        jitter_range = delay * 0.25
                        delay = delay + random.uniform(-jitter_range, jitter_range)
                    
                    # Call retry callback if provided
                    if on_retry:
                        on_retry(attempt, e, delay)
                    else:
                        print(f"⚠ Attempt {attempt}/{max_attempts} failed: {e}")
                        print(f"   Retrying in {delay:.1f}s...")
                    
                    await asyncio.sleep(delay)
            
            # Should never reach here, but just in case
            raise RetryError(
                f"Unexpected retry loop exit for {func.__name__}",
                last_exception=last_exception,
                attempts=max_attempts,
            )
        
        return wrapper
    
    return decorator


class RetryHandler:
    """Class-based retry handler for more complex scenarios."""

    def __init__(
        self,
        max_attempts: int = 5,
        backoff_factor: float = 2.0,
        max_delay: float = 60.0,
        jitter: bool = True,
        retryable_exceptions: Optional[Tuple[Type[Exception], ...]] = None,
    ):
        """
        Initialize retry handler.
        
        Args:
            max_attempts: Maximum retry attempts
            backoff_factor: Exponential backoff multiplier
            max_delay: Maximum delay between attempts
            jitter: Add random jitter
            retryable_exceptions: Exception types to retry
        """
        self.max_attempts = max_attempts
        self.backoff_factor = backoff_factor
        self.max_delay = max_delay
        self.jitter = jitter
        
        if retryable_exceptions is None:
            self.retryable_exceptions = (Exception,)
        else:
            self.retryable_exceptions = retryable_exceptions
        
        # Statistics
        self.total_attempts = 0
        self.total_retries = 0
        self.total_failures = 0

    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt number."""
        delay = min(self.backoff_factor ** attempt, self.max_delay)
        
        if self.jitter:
            jitter_range = delay * 0.25
            delay = delay + random.uniform(-jitter_range, jitter_range)
        
        return max(0, delay)  # Ensure non-negative

    async def execute(
        self,
        func: Callable,
        *args,
        on_retry: Optional[Callable[[int, Exception, float], None]] = None,
        **kwargs,
    ) -> Any:
        """
        Execute function with retry logic.
        
        Args:
            func: Async function to execute
            *args: Positional arguments for func
            on_retry: Callback for retry events
            **kwargs: Keyword arguments for func
        
        Returns:
            Result from successful function execution
        
        Raises:
            RetryError: If all attempts fail
        """
        last_exception = None
        
        for attempt in range(1, self.max_attempts + 1):
            self.total_attempts += 1
            
            try:
                result = await func(*args, **kwargs)
                return result
            except self.retryable_exceptions as e:
                last_exception = e
                self.total_retries += 1
                
                if attempt == self.max_attempts:
                    self.total_failures += 1
                    
                    raise RetryError(
                        f"All {self.max_attempts} attempts failed",
                        last_exception=e,
                        attempts=self.max_attempts,
                    )
                
                delay = self.calculate_delay(attempt)
                
                if on_retry:
                    on_retry(attempt, e, delay)
                else:
                    print(f"⚠ Attempt {attempt}/{self.max_attempts} failed: {type(e).__name__}")
                    print(f"   Retrying in {delay:.1f}s...")
                
                await asyncio.sleep(delay)
        
        # Should never reach here
        raise RetryError(
            "Unexpected retry loop exit",
            last_exception=last_exception,
            attempts=self.max_attempts,
        )

    def get_stats(self) -> dict:
        """Get retry statistics."""
        return {
            "total_attempts": self.total_attempts,
            "total_retries": self.total_retries,
            "total_failures": self.total_failures,
            "success_rate": (self.total_attempts - self.total_failures) / max(1, self.total_attempts),
        }


# Common retry configurations
def api_retry(func: Callable) -> Callable:
    """Retry decorator optimized for API calls."""
    @wraps(func)
    @retry_with_backoff(
        max_attempts=5,
        backoff_factor=2.0,
        max_delay=60.0,
        retryable_exceptions=(
            ConnectionError,
            TimeoutError,
            OSError,
        ),
    )
    async def wrapper(*args, **kwargs):
        return await func(*args, **kwargs)
    return wrapper


def http_retry(func: Callable) -> Callable:
    """Retry decorator optimized for HTTP requests."""
    try:
        import httpx
        retryable = (
            ConnectionError,
            TimeoutError,
            httpx.NetworkError,
            httpx.TimeoutException,
            httpx.RemoteProtocolError,
        )
    except ImportError:
        retryable = (ConnectionError, TimeoutError, OSError)
    
    @wraps(func)
    @retry_with_backoff(
        max_attempts=5,
        backoff_factor=2.0,
        max_delay=30.0,
        retryable_exceptions=retryable,
    )
    async def wrapper(*args, **kwargs):
        return await func(*args, **kwargs)
    return wrapper


def rate_limit_retry(func: Callable) -> Callable:
    """Retry decorator that handles rate limiting (429)."""
    @wraps(func)
    @retry_with_backoff(
        max_attempts=10,
        backoff_factor=2.0,
        max_delay=300.0,  # 5 minutes max for rate limits
        retryable_exceptions=(Exception,),  # Catch all, check inside
    )
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            # Check if rate limit
            if hasattr(e, "status_code") and e.status_code == 429:
                raise  # Retry
            raise  # Don't retry other errors
    return wrapper


# Example usage
async def example():
    """Example of retry handler usage."""
    
    # Using decorator
    @retry_with_backoff(max_attempts=3, backoff_factor=1.5)
    async def flaky_api():
        import random
        if random.random() < 0.7:
            raise ConnectionError("Network error")
        return "Success!"
    
    try:
        result = await flaky_api()
        print(f"✓ {result}")
    except RetryError as e:
        print(f"✗ Failed after {e.attempts} attempts")
    
    # Using class-based handler
    handler = RetryHandler(max_attempts=5)
    
    async def another_api():
        import random
        if random.random() < 0.5:
            raise TimeoutError("Request timeout")
        return "Data"
    
    try:
        result = await handler.execute(another_api)
        print(f"✓ {result}")
    except RetryError as e:
        print(f"✗ Failed: {e}")
    
    # Print stats
    print(f"\nStats: {handler.get_stats()}")


if __name__ == "__main__":
    asyncio.run(example())
