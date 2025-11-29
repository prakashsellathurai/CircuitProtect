# Circuit Breaker Microservice Demo

## Overview

This is a demonstration application showcasing the Circuit Breaker pattern implementation across a microservice architecture. The project includes a custom circuit breaker library and demonstrates its usage through sample microservices (User Service and Order Service) with a web-based demo client. The application simulates service failures and shows how circuit breakers prevent cascading failures in distributed systems.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Architecture Pattern
The application implements the Circuit Breaker pattern with three distinct states (CLOSED, OPEN, HALF_OPEN) to provide resilience in microservice communications. The circuit breaker monitors failure rates and temporarily blocks requests when thresholds are exceeded to prevent cascading failures.

### Service Layer
- **Microservice Architecture**: Three main components - User Service (port 8001), Order Service (port 8002), and Demo Client (port 5000)
- **Service Discovery**: Simple port-based configuration with environment variable overrides
- **Inter-Service Communication**: HTTP-based REST APIs with circuit breaker protection

### Circuit Breaker Implementation
- **Custom Library**: Built-in circuit_breaker module with configurable failure thresholds and timeout durations
- **State Management**: Thread-safe implementation using Python threading primitives
- **Exception Handling**: Custom exception hierarchy for different failure scenarios

### Frontend Architecture
- **Web Interface**: HTML/CSS/JavaScript dashboard using Bootstrap for styling
- **Real-time Monitoring**: Auto-refreshing statistics and circuit breaker state visualization
- **Interactive Controls**: Manual service failure simulation and circuit breaker reset capabilities

### Configuration Management
- **Environment-based Config**: Centralized configuration using dataclasses with environment variable support
- **Service Configuration**: Configurable URLs, ports, and circuit breaker parameters
- **Logging Configuration**: Structured logging setup with customizable formatters

### Application Orchestration
- **Multi-process Management**: Single launcher script (app.py) to start all services simultaneously
- **Process Lifecycle**: Coordinated startup and shutdown of all microservices

## External Dependencies

### Python Libraries
- **Flask**: Web framework for REST API services and demo client
- **Requests**: HTTP client library for inter-service communication
- **Threading**: Python standard library for concurrent operations and state management

### Frontend Libraries
- **Bootstrap 5.1.3**: CSS framework for responsive UI components
- **Font Awesome 6.0.0**: Icon library for visual indicators

### Development Tools
- **Subprocess**: Python module for process management and service orchestration
- **Logging**: Standard Python logging for application monitoring and debugging

### Runtime Environment
- **Multi-process**: Each service runs as separate Python process
- **HTTP Communication**: RESTful APIs over HTTP for service-to-service calls
- **No Database**: In-memory data storage using Python dictionaries for demo purposes