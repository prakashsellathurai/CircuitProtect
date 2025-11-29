"""
Setup configuration for the circuit breaker library.
"""

from setuptools import setup, find_packages

with open("circuit_breaker/__init__.py", "r") as f:
    for line in f:
        if line.startswith("__version__"):
            version = line.split("=")[1].strip().strip('"')
            break

setup(
    name="microservice-circuit-breaker",
    version=version,
    author="Circuit Breaker Demo",
    author_email="demo@example.com",
    description="A Python circuit breaker implementation for microservice resilience",
    long_description="A comprehensive circuit breaker library implementing the Circuit Breaker pattern with CLOSED, OPEN, and HALF_OPEN states for preventing cascading failures in distributed systems.",
    long_description_content_type="text/plain",
    url="https://github.com/your-username/microservice-circuit-breaker",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Distributed Computing",
    ],
    python_requires=">=3.8",
    install_requires=[],
    keywords="circuit-breaker microservices resilience fault-tolerance",
    project_urls={
        "Bug Reports": "https://github.com/your-username/microservice-circuit-breaker/issues",
        "Source": "https://github.com/your-username/microservice-circuit-breaker",
    },
)