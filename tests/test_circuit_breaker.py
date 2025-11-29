"""
Basic tests for the circuit breaker library.
"""

import pytest
import time
from circuit_breaker import CircuitBreaker, CircuitBreakerOpenException


def test_circuit_breaker_creation():
    """Test circuit breaker initialization."""
    cb = CircuitBreaker(failure_threshold=3, timeout_duration=30.0)
    assert cb.failure_threshold == 3
    assert cb.timeout_duration == 30.0
    assert cb.failure_count == 0


def test_circuit_breaker_closed_state():
    """Test circuit breaker in CLOSED state."""
    cb = CircuitBreaker(failure_threshold=3, timeout_duration=1.0)
    
    def success_function():
        return "success"
    
    result = cb.call(success_function)
    assert result == "success"
    assert cb.state.value == "CLOSED"


def test_circuit_breaker_failure_tracking():
    """Test circuit breaker tracks failures."""
    cb = CircuitBreaker(failure_threshold=3, timeout_duration=1.0)
    
    def failure_function():
        raise Exception("Test failure")
    
    # Test failures are tracked
    for i in range(2):
        try:
            cb.call(failure_function)
        except Exception:
            pass
    
    assert cb.failure_count == 2
    assert cb.state.value == "CLOSED"  # Still closed


def test_circuit_breaker_opens():
    """Test circuit breaker opens after threshold."""
    cb = CircuitBreaker(failure_threshold=3, timeout_duration=1.0)
    
    def failure_function():
        raise Exception("Test failure")
    
    # Trigger failures to open circuit
    for i in range(3):
        try:
            cb.call(failure_function)
        except Exception:
            pass
    
    assert cb.state.value == "OPEN"
    
    # Next call should be blocked
    with pytest.raises(CircuitBreakerOpenException):
        cb.call(failure_function)


def test_circuit_breaker_reset():
    """Test circuit breaker manual reset."""
    cb = CircuitBreaker(failure_threshold=2, timeout_duration=10.0)
    
    def failure_function():
        raise Exception("Test failure")
    
    # Open the circuit
    for i in range(2):
        try:
            cb.call(failure_function)
        except Exception:
            pass
    
    assert cb.state.value == "OPEN"
    
    # Reset and verify
    cb.reset()
    assert cb.state.value == "CLOSED"
    assert cb.failure_count == 0


def test_circuit_breaker_status():
    """Test circuit breaker status reporting."""
    cb = CircuitBreaker(failure_threshold=5, timeout_duration=30.0, name="TestCB")
    
    status = cb.get_status()
    assert status["name"] == "TestCB"
    assert status["state"] == "CLOSED"
    assert status["failure_count"] == 0
    assert status["failure_threshold"] == 5
    assert status["timeout_duration"] == 30.0


def test_circuit_breaker_decorator():
    """Test circuit breaker as decorator."""
    cb = CircuitBreaker(failure_threshold=2, timeout_duration=1.0)
    
    @cb
    def decorated_function():
        return "decorated_success"
    
    result = decorated_function()
    assert result == "decorated_success"
    assert hasattr(decorated_function, 'circuit_breaker')