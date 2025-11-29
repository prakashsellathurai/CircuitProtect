"""
Configuration settings for the microservice infrastructure.
"""

import os
from dataclasses import dataclass


@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration."""
    failure_threshold: int = 3
    timeout_duration: float = 30.0


@dataclass
class ServiceConfig:
    """Service configuration."""
    user_service_url: str = "http://localhost:8001"
    order_service_url: str = "http://localhost:8002"
    demo_port: int = 5000


# Environment-based configuration
CIRCUIT_BREAKER_CONFIG = CircuitBreakerConfig(
    failure_threshold=int(os.getenv("CB_FAILURE_THRESHOLD", "3")),
    timeout_duration=float(os.getenv("CB_TIMEOUT_DURATION", "30.0"))
)

SERVICE_CONFIG = ServiceConfig(
    user_service_url=os.getenv("USER_SERVICE_URL", "http://localhost:8001"),
    order_service_url=os.getenv("ORDER_SERVICE_URL", "http://localhost:8002"),
    demo_port=int(os.getenv("DEMO_PORT", "5000"))
)

# Logging configuration
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        '': {
            'handlers': ['default'],
            'level': 'INFO',
            'propagate': False
        },
        'circuit_breaker': {
            'handlers': ['default'],
            'level': 'INFO',
            'propagate': False
        },
    }
}
