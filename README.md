# Microservice Circuit Breaker

A Python implementation of the Circuit Breaker pattern for microservice resilience and fault tolerance.

## Overview

This library provides a comprehensive circuit breaker implementation that helps prevent cascading failures in distributed systems by monitoring service calls and temporarily blocking requests when failure thresholds are exceeded.

## Features

- **Three States**: CLOSED, OPEN, and HALF_OPEN states for robust failure handling
- **Configurable Thresholds**: Customizable failure count and timeout duration
- **Thread-Safe**: Built with threading primitives for concurrent usage
- **Multiple Usage Patterns**: Decorator pattern and direct call methods
- **Real-time Monitoring**: Get detailed status and statistics
- **Manual Control**: Reset circuit breaker state when needed

## Installation

```bash
pip install microservice-circuit-breaker
```

## Quick Start

### Basic Usage

```python
from circuit_breaker import CircuitBreaker
import requests

# Create circuit breaker
cb = CircuitBreaker(
    failure_threshold=5,
    timeout_duration=60.0,
    expected_exception=requests.RequestException,
    name="ServiceAPI"
)

# Use as decorator
@cb
def call_api():
    response = requests.get("https://api.example.com/data")
    response.raise_for_status()
    return response.json()

# Or call directly
try:
    result = cb.call(requests.get, "https://api.example.com/data")
except CircuitBreakerOpenException:
    print("Service temporarily unavailable")
```

### Configuration Options

- `failure_threshold`: Number of failures before circuit opens (default: 5)
- `timeout_duration`: Time in seconds to wait before attempting recovery (default: 60.0)
- `expected_exception`: Exception type to consider as failure (default: Exception)
- `name`: Identifier for logging and monitoring (default: "CircuitBreaker")

### Monitoring

```python
# Get circuit breaker status
status = cb.get_status()
print(f"State: {status['state']}")
print(f"Failures: {status['failure_count']}/{status['failure_threshold']}")
print(f"Time until retry: {status['time_until_retry']}")

# Manual reset
cb.reset()
```

## Demo Application

This package includes a complete demo application showcasing circuit breaker usage across microservices:

```bash
python app.py
```

Visit http://localhost:5000 to see the interactive demo with:
- Real-time circuit breaker monitoring
- Service failure simulation
- Load testing capabilities
- Statistics dashboard

## License

MIT License. See LICENSE file for details.