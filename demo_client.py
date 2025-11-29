"""
Demo Client Application

A web application that demonstrates circuit breaker behavior by calling
the sample microservices and showing real-time circuit breaker states.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import logging
import time
import threading
from flask import Flask, jsonify, request, render_template_string, send_from_directory
from circuit_breaker import CircuitBreaker, CircuitBreakerOpenException
from config import SERVICE_CONFIG, CIRCUIT_BREAKER_CONFIG

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static')

# Circuit breakers for different services
order_service_cb = CircuitBreaker(
    failure_threshold=CIRCUIT_BREAKER_CONFIG.failure_threshold,
    timeout_duration=CIRCUIT_BREAKER_CONFIG.timeout_duration,
    expected_exception=requests.RequestException,
    name="OrderServiceCircuitBreaker"
)

user_service_cb = CircuitBreaker(
    failure_threshold=CIRCUIT_BREAKER_CONFIG.failure_threshold,
    timeout_duration=CIRCUIT_BREAKER_CONFIG.timeout_duration,
    expected_exception=requests.RequestException,
    name="UserServiceCircuitBreaker"
)

# Statistics tracking
stats = {
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0,
    "circuit_breaker_blocks": 0
}


@app.route('/')
def index():
    """Serve the demo web interface."""
    return send_from_directory('static', 'index.html')


@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files."""
    return send_from_directory('static', filename)


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get current statistics and circuit breaker states."""
    return jsonify({
        "stats": stats,
        "circuit_breakers": {
            "order_service": order_service_cb.get_status(),
            "user_service": user_service_cb.get_status()
        }
    })


@app.route('/api/test/users', methods=['POST'])
def test_user_service():
    """Test User Service through circuit breaker."""
    global stats
    stats["total_requests"] += 1
    
    try:
        result = user_service_cb.call(call_user_service)
        stats["successful_requests"] += 1
        
        return jsonify({
            "success": True,
            "result": result,
            "circuit_breaker": user_service_cb.get_status()
        })
        
    except CircuitBreakerOpenException as e:
        stats["circuit_breaker_blocks"] += 1
        logger.warning(f"Circuit breaker blocked request: {e}")
        
        return jsonify({
            "success": False,
            "error": "Circuit breaker is open",
            "message": str(e),
            "circuit_breaker": user_service_cb.get_status()
        }), 503
        
    except Exception as e:
        stats["failed_requests"] += 1
        logger.error(f"User service call failed: {e}")
        
        return jsonify({
            "success": False,
            "error": "Service call failed",
            "message": str(e),
            "circuit_breaker": user_service_cb.get_status()
        }), 500


@app.route('/api/test/orders', methods=['POST'])
def test_order_service():
    """Test Order Service through circuit breaker."""
    global stats
    stats["total_requests"] += 1
    
    try:
        result = order_service_cb.call(call_order_service)
        stats["successful_requests"] += 1
        
        return jsonify({
            "success": True,
            "result": result,
            "circuit_breaker": order_service_cb.get_status()
        })
        
    except CircuitBreakerOpenException as e:
        stats["circuit_breaker_blocks"] += 1
        logger.warning(f"Circuit breaker blocked request: {e}")
        
        return jsonify({
            "success": False,
            "error": "Circuit breaker is open",
            "message": str(e),
            "circuit_breaker": order_service_cb.get_status()
        }), 503
        
    except Exception as e:
        stats["failed_requests"] += 1
        logger.error(f"Order service call failed: {e}")
        
        return jsonify({
            "success": False,
            "error": "Service call failed",
            "message": str(e),
            "circuit_breaker": order_service_cb.get_status()
        }), 500


@app.route('/api/control/user-service', methods=['POST'])
def control_user_service():
    """Control User Service behavior for testing."""
    data = request.get_json()
    
    try:
        response = requests.post(
            f"{SERVICE_CONFIG.user_service_url}/admin/config",
            json=data,
            timeout=5
        )
        response.raise_for_status()
        
        return jsonify({
            "success": True,
            "message": "User service configuration updated",
            "config": response.json()
        })
        
    except Exception as e:
        logger.error(f"Failed to update user service config: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/control/circuit-breaker/reset', methods=['POST'])
def reset_circuit_breakers():
    """Reset all circuit breakers."""
    data = request.get_json()
    service = data.get('service', 'all') if data else 'all'
    
    if service == 'all' or service == 'user':
        user_service_cb.reset()
    if service == 'all' or service == 'order':
        order_service_cb.reset()
    
    return jsonify({
        "success": True,
        "message": f"Circuit breaker(s) reset: {service}",
        "circuit_breakers": {
            "order_service": order_service_cb.get_status(),
            "user_service": user_service_cb.get_status()
        }
    })


@app.route('/api/load-test', methods=['POST'])
def start_load_test():
    """Start a load test to demonstrate circuit breaker behavior."""
    data = request.get_json()
    service = data.get('service', 'users')
    requests_count = data.get('requests', 10)
    delay = data.get('delay', 1.0)
    
    def run_load_test():
        """Run load test in background thread."""
        logger.info(f"Starting load test: {requests_count} requests to {service} service")
        
        for i in range(requests_count):
            try:
                # Update global stats
                global stats
                stats["total_requests"] += 1
                
                if service == 'users':
                    user_service_cb.call(call_user_service)
                    stats["successful_requests"] += 1
                elif service == 'orders':
                    order_service_cb.call(call_order_service)
                    stats["successful_requests"] += 1
                
                time.sleep(delay)
                
            except CircuitBreakerOpenException:
                stats["circuit_breaker_blocks"] += 1
                logger.warning(f"Load test request {i+1} blocked by circuit breaker")
            except Exception as e:
                stats["failed_requests"] += 1
                logger.error(f"Load test request {i+1} failed: {e}")
    
    # Start load test in background thread
    thread = threading.Thread(target=run_load_test)
    thread.daemon = True
    thread.start()
    
    return jsonify({
        "success": True,
        "message": f"Load test started: {requests_count} requests to {service} service"
    })


def call_user_service():
    """Call User Service."""
    url = f"{SERVICE_CONFIG.user_service_url}/users"
    logger.info(f"Calling User Service: {url}")
    
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    
    return response.json()


def call_order_service():
    """Call Order Service."""
    url = f"{SERVICE_CONFIG.order_service_url}/orders"
    logger.info(f"Calling Order Service: {url}")
    
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    
    return response.json()


if __name__ == '__main__':
    logger.info(f"Starting Demo Client on port {SERVICE_CONFIG.demo_port}")
    app.run(host='0.0.0.0', port=SERVICE_CONFIG.demo_port, debug=False, threaded=True)
