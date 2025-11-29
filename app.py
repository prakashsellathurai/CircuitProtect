"""
Main application launcher for the microservice infrastructure demo.

This script provides a simple way to start all services for demonstration.
"""

import subprocess
import sys
import time
import logging
import signal
import os
from multiprocessing import Process

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Service configurations
SERVICES = {
    "user_service": {
        "script": "services/user_service.py",
        "port": 8001,
        "name": "User Service"
    },
    "order_service": {
        "script": "services/order_service.py", 
        "port": 8002,
        "name": "Order Service"
    },
    "demo_client": {
        "script": "demo_client.py",
        "port": 5000,
        "name": "Demo Client"
    }
}

processes = []


def start_service(service_name, service_config):
    """Start a single service."""
    try:
        logger.info(f"Starting {service_config['name']} on port {service_config['port']}")
        
        # Start the service
        process = subprocess.Popen([
            sys.executable, service_config['script']
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        return process
        
    except Exception as e:
        logger.error(f"Failed to start {service_config['name']}: {e}")
        return None


def stop_all_services():
    """Stop all running services."""
    logger.info("Stopping all services...")
    
    for process in processes:
        if process and process.poll() is None:
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            except Exception as e:
                logger.error(f"Error stopping process: {e}")


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    logger.info("Received shutdown signal")
    stop_all_services()
    sys.exit(0)


def main():
    """Main function to start all services."""
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("Starting microservice infrastructure demo...")
    
    # Start services in order
    service_order = ["user_service", "order_service", "demo_client"]
    
    for service_name in service_order:
        service_config = SERVICES[service_name]
        process = start_service(service_name, service_config)
        
        if process:
            processes.append(process)
            time.sleep(2)  # Give service time to start
        else:
            logger.error(f"Failed to start {service_name}, stopping all services")
            stop_all_services()
            return 1
    
    logger.info("All services started successfully!")
    logger.info("Demo application available at: http://localhost:5000")
    logger.info("User Service API at: http://localhost:8001")
    logger.info("Order Service API at: http://localhost:8002")
    logger.info("Press Ctrl+C to stop all services")
    
    try:
        # Monitor processes
        while True:
            time.sleep(1)
            
            # Check if any process has died
            for i, process in enumerate(processes):
                if process and process.poll() is not None:
                    service_name = service_order[i]
                    return_code = process.returncode
                    
                    if return_code != 0:
                        logger.error(f"{SERVICES[service_name]['name']} crashed with return code {return_code}")
                        
                        # Read error output
                        try:
                            stdout, stderr = process.communicate(timeout=1)
                            if stderr:
                                logger.error(f"Service error output: {stderr}")
                        except:
                            pass
                        
                        stop_all_services()
                        return 1
                    
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        stop_all_services()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
