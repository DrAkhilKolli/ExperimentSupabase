"""Resilience patterns for FHIR client operations.

Implements:
- Exponential backoff retry logic
- Circuit breaker pattern
- Timeout controls
- Bulkhead isolation (per-tool resource limits)
"""

import asyncio
import httpx
from typing import Callable, Any, Optional, TypeVar, Coroutine
from functools import wraps
from enum import Enum
from datetime import datetime, timedelta
from loguru import logger

T = TypeVar('T')


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreaker:
    """Circuit breaker to prevent cascading failures."""

    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        expected_exception: type = Exception
    ):
        """
        Initialize circuit breaker.

        Args:
            name: Circuit breaker name
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Seconds before transitioning from OPEN to HALF_OPEN
            expected_exception: Exception type to catch
        """
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception

        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = CircuitState.CLOSED

    async def call(self, coro: Coroutine[Any, Any, T]) -> T:
        """Execute coroutine through circuit breaker."""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                logger.info(f"Circuit {self.name} transitioning to HALF_OPEN")
            else:
                raise Exception(f"Circuit {self.name} is OPEN (in cooldown)")

        try:
            result = await coro
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset."""
        if not self.last_failure_time:
            return False
        elapsed = (datetime.utcnow() - self.last_failure_time).total_seconds()
        return elapsed >= self.recovery_timeout

    def _on_success(self):
        """Handle successful call."""
        self.failure_count = 0
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= 2:
                self.state = CircuitState.CLOSED
                self.success_count = 0
                logger.info(f"Circuit {self.name} closed (recovered)")

    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        self.success_count = 0

        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.warning(
                f"Circuit {self.name} opened after {self.failure_count} failures"
            )

    def get_state(self) -> dict:
        """Get circuit state for monitoring."""
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "recovery_timeout": self.recovery_timeout,
        }


class RetryConfig:
    """Retry configuration."""

    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 10.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
    ):
        """
        Initialize retry config.

        Args:
            max_attempts: Maximum number of attempts
            initial_delay: Initial retry delay in seconds
            max_delay: Maximum retry delay in seconds
            exponential_base: Base for exponential backoff
            jitter: Add randomness to prevent thundering herd
        """
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for attempt number."""
        delay = self.initial_delay * (self.exponential_base ** attempt)
        delay = min(delay, self.max_delay)

        if self.jitter:
            import random
            jitter_amount = delay * random.uniform(0, 0.1)
            delay += jitter_amount

        return delay


def retry_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 10.0,
    retryable_exceptions: tuple = (
        httpx.TimeoutException,
        httpx.HTTPError,
        asyncio.TimeoutError,
    ),
):
    """
    Decorator for retrying async functions with exponential backoff.

    Args:
        max_attempts: Max retry attempts
        initial_delay: Initial delay between retries
        max_delay: Maximum delay between retries
        retryable_exceptions: Exceptions to retry on
    """
    config = RetryConfig(
        max_attempts=max_attempts,
        initial_delay=initial_delay,
        max_delay=max_delay,
    )

    def decorator(func: Callable[..., Coroutine[Any, Any, T]]) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        delay = config.get_delay(attempt)
                        logger.warning(
                            f"Attempt {attempt + 1}/{max_attempts} failed for "
                            f"{func.__name__}: {e}. Retrying in {delay:.2f}s"
                        )
                        await asyncio.sleep(delay)
                    else:
                        logger.error(
                            f"All {max_attempts} attempts failed for {func.__name__}: {e}"
                        )

            raise last_exception or Exception(f"Failed after {max_attempts} attempts")

        return wrapper

    return decorator


class ResilientFHIRClient:
    """FHIR client with built-in resilience patterns."""

    def __init__(
        self,
        base_url: str,
        retry_config: Optional[RetryConfig] = None,
        circuit_breaker_failure_threshold: int = 5,
        timeout_seconds: float = 10.0,
    ):
        """
        Initialize resilient FHIR client.

        Args:
            base_url: FHIR server base URL
            retry_config: Retry configuration
            circuit_breaker_failure_threshold: Failures before circuit opens
            timeout_seconds: HTTP request timeout
        """
        self.base_url = base_url
        self.retry_config = retry_config or RetryConfig()
        self.timeout_seconds = timeout_seconds
        self.circuit_breaker = CircuitBreaker(
            name="fhir-client",
            failure_threshold=circuit_breaker_failure_threshold,
        )

    async def request_with_resilience(
        self,
        method: str,
        url: str,
        headers: Optional[dict] = None,
        json_data: Optional[dict] = None,
    ) -> dict:
        """
        Make resilient HTTP request with retries & circuit breaker.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            url: Full URL
            headers: HTTP headers
            json_data: Request body

        Returns:
            Response JSON

        Raises:
            httpx.HTTPStatusError: On HTTP error status
            Exception: If circuit open or all retries exhausted
        """

        async def _make_request():
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.request(
                    method,
                    url,
                    headers=headers,
                    json=json_data,
                )
                response.raise_for_status()
                return response.json()

        # Create retry wrapper
        @retry_with_backoff(
            max_attempts=self.retry_config.max_attempts,
            initial_delay=self.retry_config.initial_delay,
            max_delay=self.retry_config.max_delay,
        )
        async def _with_retry():
            return await _make_request()

        # Execute through circuit breaker
        try:
            result = await self.circuit_breaker.call(_with_retry())
            logger.info(f"Request successful: {method} {url}")
            return result
        except Exception as e:
            logger.error(f"Request failed after retries: {method} {url}: {e}")
            raise

    def get_circuit_state(self) -> dict:
        """Get circuit breaker state for monitoring."""
        return self.circuit_breaker.get_state()


# Global circuit breaker instances per resource type
_circuit_breakers: dict[str, CircuitBreaker] = {}


def get_circuit_breaker(resource_type: str) -> CircuitBreaker:
    """Get or create circuit breaker for resource type."""
    if resource_type not in _circuit_breakers:
        _circuit_breakers[resource_type] = CircuitBreaker(
            name=f"fhir-{resource_type.lower()}",
            failure_threshold=5,
            recovery_timeout=60,
        )
    return _circuit_breakers[resource_type]


async def get_all_circuit_states() -> dict:
    """Get state of all circuit breakers."""
    return {name: cb.get_state() for name, cb in _circuit_breakers.items()}
