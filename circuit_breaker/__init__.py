"""
Custom Circuit Breaker Library

A Python implementation of the Circuit Breaker pattern for microservice resilience.
"""

from .core import CircuitBreaker
from .exceptions import CircuitBreakerOpenException, CircuitBreakerException

__version__ = "1.0.0"
__all__ = ["CircuitBreaker", "CircuitBreakerOpenException", "CircuitBreakerException"]
