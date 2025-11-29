// Circuit Breaker Demo JavaScript

let autoRefreshInterval = null;
let isAutoRefreshing = false;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeRangeInputs();
    refreshStats();
    startAutoRefresh();
    logActivity('info', 'Demo application initialized');
});

// Initialize range input displays
function initializeRangeInputs() {
    const failureRateSlider = document.getElementById('failure-rate');
    const responseDelaySlider = document.getElementById('response-delay');
    
    failureRateSlider.addEventListener('input', function() {
        document.getElementById('failure-rate-value').textContent = this.value + '%';
    });
    
    responseDelaySlider.addEventListener('input', function() {
        document.getElementById('response-delay-value').textContent = this.value + 's';
    });
}

// Auto-refresh functionality
function startAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
    }
    
    autoRefreshInterval = setInterval(refreshStats, 2000);
    isAutoRefreshing = true;
    showAutoRefreshIndicator();
}

function stopAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
        autoRefreshInterval = null;
    }
    isAutoRefreshing = false;
    hideAutoRefreshIndicator();
}

function showAutoRefreshIndicator() {
    if (!document.querySelector('.auto-refresh')) {
        const indicator = document.createElement('div');
        indicator.className = 'auto-refresh';
        indicator.innerHTML = '<i class="fas fa-sync-alt"></i> Auto-refresh';
        document.body.appendChild(indicator);
    }
}

function hideAutoRefreshIndicator() {
    const indicator = document.querySelector('.auto-refresh');
    if (indicator) {
        indicator.remove();
    }
}

// Refresh statistics and circuit breaker status
async function refreshStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        updateStatistics(data.stats);
        updateCircuitBreakerStatus(data.circuit_breakers);
        
    } catch (error) {
        console.error('Failed to refresh stats:', error);
        logActivity('error', 'Failed to refresh statistics: ' + error.message);
    }
}

// Update statistics display
function updateStatistics(stats) {
    document.getElementById('total-requests').textContent = stats.total_requests;
    document.getElementById('successful-requests').textContent = stats.successful_requests;
    document.getElementById('failed-requests').textContent = stats.failed_requests;
    document.getElementById('circuit-breaker-blocks').textContent = stats.circuit_breaker_blocks;
}

// Update circuit breaker status display
function updateCircuitBreakerStatus(circuitBreakers) {
    const container = document.getElementById('circuit-breaker-status');
    container.innerHTML = '';
    
    Object.entries(circuitBreakers).forEach(([name, status]) => {
        const item = createCircuitBreakerStatusItem(name, status);
        container.appendChild(item);
    });
}

// Create circuit breaker status item
function createCircuitBreakerStatusItem(name, status) {
    const item = document.createElement('div');
    item.className = `circuit-breaker-item state-${status.state.toLowerCase()}`;
    
    const displayName = name.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
    
    item.innerHTML = `
        <div class="circuit-breaker-name">
            <span class="status-indicator status-${getStatusIndicatorClass(status.state)}"></span>
            ${displayName}
        </div>
        <div class="circuit-breaker-state state-${status.state.toLowerCase()}">
            ${status.state}
        </div>
        <div class="circuit-breaker-details">
            Failures: ${status.failure_count}/${status.failure_threshold} | 
            ${status.time_until_retry > 0 ? `Retry in: ${status.time_until_retry.toFixed(1)}s` : 'Ready'}
        </div>
    `;
    
    return item;
}

// Get status indicator class
function getStatusIndicatorClass(state) {
    switch (state.toLowerCase()) {
        case 'closed': return 'healthy';
        case 'open': return 'unhealthy';
        case 'half_open': return 'warning';
        default: return 'warning';
    }
}

// Test service functionality
async function testService(serviceType) {
    const button = event.target;
    const originalText = button.innerHTML;
    
    // Show loading state
    button.innerHTML = '<span class="spinner"></span> Testing...';
    button.disabled = true;
    
    try {
        const response = await fetch(`/api/test/${serviceType}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            logActivity('success', `${serviceType} service test successful`);
        } else {
            logActivity('error', `${serviceType} service test failed: ${data.message}`);
        }
        
        // Refresh stats immediately
        refreshStats();
        
    } catch (error) {
        console.error(`Failed to test ${serviceType} service:`, error);
        logActivity('error', `Failed to test ${serviceType} service: ${error.message}`);
    } finally {
        // Restore button
        button.innerHTML = originalText;
        button.disabled = false;
    }
}

// Reset circuit breakers
async function resetCircuitBreakers() {
    try {
        const response = await fetch('/api/control/circuit-breaker/reset', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            logActivity('info', 'All circuit breakers reset');
            refreshStats();
        } else {
            logActivity('error', 'Failed to reset circuit breakers');
        }
        
    } catch (error) {
        console.error('Failed to reset circuit breakers:', error);
        logActivity('error', 'Failed to reset circuit breakers: ' + error.message);
    }
}

// Reset specific circuit breaker
async function resetCircuitBreaker(service) {
    try {
        const response = await fetch('/api/control/circuit-breaker/reset', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ service: service })
        });
        
        const data = await response.json();
        
        if (data.success) {
            logActivity('info', `${service} circuit breaker reset`);
            refreshStats();
        } else {
            logActivity('error', `Failed to reset ${service} circuit breaker`);
        }
        
    } catch (error) {
        console.error(`Failed to reset ${service} circuit breaker:`, error);
        logActivity('error', `Failed to reset ${service} circuit breaker: ${error.message}`);
    }
}

// Apply failure configuration
async function applyFailureConfig() {
    const failureMode = document.getElementById('failure-mode').value;
    const failureRate = document.getElementById('failure-rate').value;
    const responseDelay = document.getElementById('response-delay').value;
    
    const config = {
        should_fail: failureMode === 'always',
        failure_rate: failureMode === 'random' ? parseFloat(failureRate) / 100 : 0,
        response_delay: parseFloat(responseDelay)
    };
    
    try {
        const response = await fetch('/api/control/user-service', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });
        
        const data = await response.json();
        
        if (data.success) {
            logActivity('info', `Failure configuration applied: mode=${failureMode}, rate=${failureRate}%, delay=${responseDelay}s`);
        } else {
            logActivity('error', 'Failed to apply failure configuration');
        }
        
    } catch (error) {
        console.error('Failed to apply failure configuration:', error);
        logActivity('error', 'Failed to apply failure configuration: ' + error.message);
    }
}

// Start load test
async function startLoadTest() {
    const service = document.getElementById('load-test-service').value;
    const requests = parseInt(document.getElementById('load-test-requests').value);
    const delay = parseFloat(document.getElementById('load-test-delay').value);
    
    const config = {
        service: service,
        requests: requests,
        delay: delay
    };
    
    try {
        const response = await fetch('/api/load-test', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });
        
        const data = await response.json();
        
        if (data.success) {
            logActivity('info', `Load test started: ${requests} requests to ${service} service`);
        } else {
            logActivity('error', 'Failed to start load test');
        }
        
    } catch (error) {
        console.error('Failed to start load test:', error);
        logActivity('error', 'Failed to start load test: ' + error.message);
    }
}

// Activity logging
function logActivity(type, message) {
    const log = document.getElementById('activity-log');
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    
    const timestamp = new Date().toLocaleTimeString();
    entry.innerHTML = `<span class="timestamp">[${timestamp}]</span> ${message}`;
    
    log.appendChild(entry);
    log.scrollTop = log.scrollHeight;
    
    // Limit log entries to prevent memory issues
    const entries = log.querySelectorAll('.log-entry');
    if (entries.length > 100) {
        entries[0].remove();
    }
}

// Clear activity log
function clearLog() {
    document.getElementById('activity-log').innerHTML = '';
    logActivity('info', 'Activity log cleared');
}

// Handle page visibility changes
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        stopAutoRefresh();
    } else {
        startAutoRefresh();
        refreshStats();
    }
});

// Global error handler
window.addEventListener('error', function(event) {
    logActivity('error', `JavaScript error: ${event.error.message}`);
});

// Utility functions
function formatTimestamp(timestamp) {
    if (!timestamp) return 'Never';
    return new Date(timestamp * 1000).toLocaleString();
}

function formatDuration(seconds) {
    if (seconds < 60) {
        return `${seconds.toFixed(1)}s`;
    } else if (seconds < 3600) {
        return `${(seconds / 60).toFixed(1)}m`;
    } else {
        return `${(seconds / 3600).toFixed(1)}h`;
    }
}
