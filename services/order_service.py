"""
Order Service - A sample microservice that depends on User Service.

This service demonstrates circuit breaker usage when calling other services.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import logging
from flask import Flask, jsonify, request
from circuit_breaker import CircuitBreaker
from config import CIRCUIT_BREAKER_CONFIG, SERVICE_CONFIG

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Create circuit breaker for User Service calls
user_service_cb = CircuitBreaker(
    failure_threshold=CIRCUIT_BREAKER_CONFIG.failure_threshold,
    timeout_duration=CIRCUIT_BREAKER_CONFIG.timeout_duration,
    expected_exception=requests.RequestException,
    name="UserServiceCircuitBreaker"
)

# Sample order data
orders_db = {
    "1": {"id": "1", "user_id": "1", "product": "Laptop", "amount": 999.99, "status": "pending"},
    "2": {"id": "2", "user_id": "2", "product": "Phone", "amount": 599.99, "status": "completed"},
    "3": {"id": "3", "user_id": "1", "product": "Tablet", "amount": 399.99, "status": "pending"}
}


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "order-service"}), 200


@app.route('/orders', methods=['GET'])
def get_orders():
    """Get all orders with user information."""
    logger.info("Fetching all orders")
    
    orders_with_users = []
    for order in orders_db.values():
        order_copy = order.copy()
        
        # Try to fetch user information through circuit breaker
        try:
            user_info = user_service_cb.call(fetch_user_info, order['user_id'])
            order_copy['user'] = user_info
        except Exception as e:
            logger.warning(f"Failed to fetch user info for order {order['id']}: {e}")
            order_copy['user'] = None
        
        orders_with_users.append(order_copy)
    
    return jsonify({
        "orders": orders_with_users,
        "total": len(orders_with_users),
        "circuit_breaker_status": user_service_cb.get_status()
    }), 200


@app.route('/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific order with user information."""
    order = orders_db.get(order_id)
    if not order:
        logger.warning(f"Order {order_id} not found")
        return jsonify({"error": "Order not found"}), 404
    
    order_copy = order.copy()
    
    # Try to fetch user information through circuit breaker
    try:
        user_info = user_service_cb.call(fetch_user_info, order['user_id'])
        order_copy['user'] = user_info
    except Exception as e:
        logger.warning(f"Failed to fetch user info for order {order_id}: {e}")
        order_copy['user'] = None
    
    logger.info(f"Fetching order {order_id}")
    return jsonify({
        "order": order_copy,
        "circuit_breaker_status": user_service_cb.get_status()
    }), 200


@app.route('/orders', methods=['POST'])
def create_order():
    """Create a new order."""
    data = request.get_json()
    if not data or 'user_id' not in data or 'product' not in data or 'amount' not in data:
        return jsonify({"error": "user_id, product, and amount are required"}), 400
    
    # Verify user exists through circuit breaker
    try:
        user_info = user_service_cb.call(fetch_user_info, data['user_id'])
        if not user_info:
            return jsonify({"error": "User not found"}), 404
    except Exception as e:
        logger.error(f"Failed to verify user {data['user_id']}: {e}")
        return jsonify({"error": "Unable to verify user"}), 503
    
    order_id = str(len(orders_db) + 1)
    order = {
        "id": order_id,
        "user_id": data['user_id'],
        "product": data['product'],
        "amount": float(data['amount']),
        "status": "pending"
    }
    orders_db[order_id] = order
    
    logger.info(f"Created order {order_id}")
    return jsonify(order), 201


@app.route('/circuit-breaker/status', methods=['GET'])
def get_circuit_breaker_status():
    """Get circuit breaker status."""
    return jsonify(user_service_cb.get_status()), 200


@app.route('/circuit-breaker/reset', methods=['POST'])
def reset_circuit_breaker():
    """Reset circuit breaker."""
    user_service_cb.reset()
    return jsonify({"message": "Circuit breaker reset", "status": user_service_cb.get_status()}), 200


def fetch_user_info(user_id: str) -> dict:
    """Fetch user information from User Service."""
    url = f"{SERVICE_CONFIG.user_service_url}/users/{user_id}"
    logger.info(f"Calling User Service: {url}")
    
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    
    return response.json()


if __name__ == '__main__':
    logger.info("Starting Order Service on port 8002")
    app.run(host='0.0.0.0', port=8002, debug=False, threaded=True)
