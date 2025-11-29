"""
Circuit Breaker Exceptions

Custom exceptions for circuit breaker functionality.
"""


class CircuitBreakerException(Exception):
    """Base exception for circuit breaker related errors."""
    pass


class CircuitBreakerOpenException(CircuitBreakerException):
    """Exception raised when circuit breaker is in OPEN state."""
    pass


class CircuitBreakerTimeoutException(CircuitBreakerException):
    """Exception raised when operation times out."""
    pass
