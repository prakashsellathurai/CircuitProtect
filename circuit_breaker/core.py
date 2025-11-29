"""
Circuit Breaker Core Implementation

Implements the Circuit Breaker pattern with CLOSED, OPEN, and HALF_OPEN states.
"""

import time
import threading
import logging
from enum import Enum
from typing import Callable, Any, Optional
from functools import wraps

from .exceptions import CircuitBreakerOpenException, CircuitBreakerTimeoutException


class CircuitBreakerState(Enum):
    """Circuit breaker states."""
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreaker:
    """
    Circuit Breaker implementation with configurable failure threshold and timeout.
    
    The circuit breaker monitors the failure rate of operations and prevents
    cascading failures by temporarily blocking requests when failure threshold is exceeded.
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout_duration: float = 60.0,
        expected_exception: type = Exception,
        name: str = "CircuitBreaker"
    ):
        """
        Initialize circuit breaker.
        
        Args:
            failure_threshold: Number of failures before opening circuit
            timeout_duration: Time in seconds to wait before attempting recovery
            expected_exception: Exception type to consider as failure
            name: Name for logging and identification
        """
        self.failure_threshold = failure_threshold
        self.timeout_duration = timeout_duration
        self.expected_exception = expected_exception
        self.name = name
        
        # State management
        self._state = CircuitBreakerState.CLOSED
        self._failure_count = 0
        self._last_failure_time = None
        self._lock = threading.RLock()
        
        # Setup logging
        self.logger = logging.getLogger(f"circuit_breaker.{name}")
        
    @property
    def state(self) -> CircuitBreakerState:
        """Get current circuit breaker state."""
        return self._state
    
    @property
    def failure_count(self) -> int:
        """Get current failure count."""
        return self._failure_count
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset from OPEN state."""
        if self._last_failure_time is None:
            return True
        return time.time() - self._last_failure_time >= self.timeout_duration
    
    def _record_success(self):
        """Record a successful operation."""
        with self._lock:
            self._failure_count = 0
            if self._state == CircuitBreakerState.HALF_OPEN:
                self._state = CircuitBreakerState.CLOSED
                self.logger.info(f"Circuit breaker {self.name} reset to CLOSED state")
    
    def _record_failure(self):
        """Record a failed operation."""
        with self._lock:
            self._failure_count += 1
            self._last_failure_time = time.time()
            
            if self._state == CircuitBreakerState.HALF_OPEN:
                self._state = CircuitBreakerState.OPEN
                self.logger.warning(f"Circuit breaker {self.name} failed in HALF_OPEN, returning to OPEN state")
            elif self._failure_count >= self.failure_threshold:
                self._state = CircuitBreakerState.OPEN
                self.logger.warning(f"Circuit breaker {self.name} opened after {self._failure_count} failures")
    
    def _call_protected_function(self, func: Callable, *args, **kwargs) -> Any:
        """Execute the protected function with circuit breaker logic."""
        with self._lock:
            # Check current state and determine if we should proceed
            if self._state == CircuitBreakerState.OPEN:
                if self._should_attempt_reset():
                    self._state = CircuitBreakerState.HALF_OPEN
                    self.logger.info(f"Circuit breaker {self.name} entering HALF_OPEN state for test")
                else:
                    time_remaining = self.timeout_duration - (time.time() - (self._last_failure_time or 0))
                    raise CircuitBreakerOpenException(
                        f"Circuit breaker {self.name} is OPEN. "
                        f"Retry after {time_remaining:.1f} seconds"
                    )
        
        # Execute the function
        try:
            result = func(*args, **kwargs)
            self._record_success()
            return result
        except Exception as e:
            if isinstance(e, self.expected_exception):
                self._record_failure()
            raise e
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Call a function through the circuit breaker.
        
        Args:
            func: Function to call
            *args: Arguments to pass to function
            **kwargs: Keyword arguments to pass to function
            
        Returns:
            Result of function call
            
        Raises:
            CircuitBreakerOpenException: When circuit breaker is open
            Original exception: When function fails
        """
        return self._call_protected_function(func, *args, **kwargs)
    
    def __call__(self, func: Callable) -> Callable:
        """
        Decorator interface for circuit breaker.
        
        Usage:
            @circuit_breaker
            def my_function():
                pass
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            return self._call_protected_function(func, *args, **kwargs)
        
        wrapper.circuit_breaker = self
        return wrapper
    
    def get_status(self) -> dict:
        """Get detailed status information."""
        return {
            "name": self.name,
            "state": self._state.value,
            "failure_count": self._failure_count,
            "failure_threshold": self.failure_threshold,
            "timeout_duration": self.timeout_duration,
            "last_failure_time": self._last_failure_time,
            "time_until_retry": (
                max(0, self.timeout_duration - (time.time() - self._last_failure_time))
                if self._last_failure_time else 0
            )
        }
    
    def reset(self):
        """Manually reset circuit breaker to CLOSED state."""
        with self._lock:
            self._state = CircuitBreakerState.CLOSED
            self._failure_count = 0
            self._last_failure_time = None
            self.logger.info(f"Circuit breaker {self.name} manually reset")
