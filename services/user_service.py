"""
User Service - A sample microservice with circuit breaker protection.

This service simulates a user management API that can be configured to fail
for demonstrating circuit breaker behavior.
"""

import random
import time
import logging
from flask import Flask, jsonify, request
import threading

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Service state for failure simulation
service_state = {
    "should_fail": False,
    "failure_rate": 0.0,
    "response_delay": 0.0
}

# Sample user data
users_db = {
    "1": {"id": "1", "name": "John Doe", "email": "john@example.com"},
    "2": {"id": "2", "name": "Jane Smith", "email": "jane@example.com"},
    "3": {"id": "3", "name": "Bob Johnson", "email": "bob@example.com"}
}


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "user-service"}), 200


@app.route('/users', methods=['GET'])
def get_users():
    """Get all users."""
    simulate_behavior()
    
    logger.info("Fetching all users")
    return jsonify({
        "users": list(users_db.values()),
        "total": len(users_db)
    }), 200


@app.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user by ID."""
    simulate_behavior()
    
    user = users_db.get(user_id)
    if not user:
        logger.warning(f"User {user_id} not found")
        return jsonify({"error": "User not found"}), 404
    
    logger.info(f"Fetching user {user_id}")
    return jsonify(user), 200


@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user."""
    simulate_behavior()
    
    data = request.get_json()
    if not data or 'name' not in data or 'email' not in data:
        return jsonify({"error": "Name and email are required"}), 400
    
    user_id = str(len(users_db) + 1)
    user = {
        "id": user_id,
        "name": data['name'],
        "email": data['email']
    }
    users_db[user_id] = user
    
    logger.info(f"Created user {user_id}")
    return jsonify(user), 201


@app.route('/admin/config', methods=['GET'])
def get_config():
    """Get current service configuration."""
    return jsonify(service_state), 200


@app.route('/admin/config', methods=['POST'])
def update_config():
    """Update service configuration for failure simulation."""
    data = request.get_json()
    
    if 'should_fail' in data:
        service_state['should_fail'] = bool(data['should_fail'])
    if 'failure_rate' in data:
        service_state['failure_rate'] = float(data['failure_rate'])
    if 'response_delay' in data:
        service_state['response_delay'] = float(data['response_delay'])
    
    logger.info(f"Service configuration updated: {service_state}")
    return jsonify(service_state), 200


def simulate_behavior():
    """Simulate service behavior based on configuration."""
    # Add response delay if configured
    if service_state['response_delay'] > 0:
        time.sleep(service_state['response_delay'])
    
    # Fail if configured to always fail
    if service_state['should_fail']:
        logger.error("Service configured to fail")
        raise Exception("Service intentionally failing")
    
    # Random failure based on failure rate
    if service_state['failure_rate'] > 0 and random.random() < service_state['failure_rate']:
        logger.error("Service randomly failing")
        raise Exception("Random service failure")


if __name__ == '__main__':
    logger.info("Starting User Service on port 8001")
    app.run(host='0.0.0.0', port=8001, debug=False, threaded=True)
