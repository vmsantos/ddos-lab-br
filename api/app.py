from flask import Flask, jsonify, request
import time
import hashlib
import logging
from collections import deque, defaultdict
import threading
import psutil
import json

app = Flask(__name__)

# Configuração mínima de logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Variável de saúde
app_start_time = time.time()

# Sliding window for request throttling (only for protected endpoint)
protected_request_timestamps = deque()
MAX_REQUESTS = 100  # requests per second
WINDOW_SECONDS = 1
lock = threading.Lock()

# Enhanced metrics tracking
request_metrics = {
    'total_requests': 0,
    'successful_requests': 0,
    'failed_requests': 0,
    'endpoint_stats': defaultdict(lambda: {'count': 0, 'avg_latency': 0.0})
}
metrics_lock = threading.Lock()

def track_request(endpoint, latency, success=True):
    """Track request metrics for monitoring"""
    with metrics_lock:
        request_metrics['total_requests'] += 1
        if success:
            request_metrics['successful_requests'] += 1
        else:
            request_metrics['failed_requests'] += 1
        
        stats = request_metrics['endpoint_stats'][endpoint]
        # Simple moving average
        stats['avg_latency'] = (stats['avg_latency'] * stats['count'] + latency) / (stats['count'] + 1)
        stats['count'] += 1

@app.route('/')
def home():
    return "API DDoS Simulator"

@app.route('/health')
def health():
    # Increase startup time to 10 seconds
    if time.time() - app_start_time > 10:
        return "OK", 200
    return "STARTING", 200

@app.route('/status')
def status():
    try:
        # Verificação de desempenho
        start_time = time.time()
        hashlib.sha256(b"status_check").hexdigest()
        latency = time.time() - start_time
        
        if latency > 0.5:
            return "DEGRADED", 200
        return "ONLINE", 200
    except Exception as e:
        return f"ERROR: {str(e)}", 500

@app.route('/api/v1/data')
def vulnerable():
    # Processamento leve - no protection
    start_time = time.time()
    for _ in range(50):
        hashlib.sha256(b"light_compute").hexdigest()
    latency = time.time() - start_time
    track_request('/api/v1/data', latency)
    return jsonify({
        "status": "success",
        "processing_time": latency
    })

@app.route('/api/v2/data')
def protected():
    current_time = time.time()
    
    # Use a lock to avoid concurrent access to the deque
    with lock:
        # Remove old timestamps
        cutoff = current_time - WINDOW_SECONDS
        while protected_request_timestamps and protected_request_timestamps[0] < cutoff:
            protected_request_timestamps.popleft()
        
        # Check if limit exceeded
        if len(protected_request_timestamps) >= MAX_REQUESTS:
            return "Service Unavailable", 503
        
        # Add current request
        protected_request_timestamps.append(current_time)
    
    # Normal processing with simulated work
    time.sleep(0.05)
    track_request('/api/v2/data', 0.05)
    return jsonify({
        "status": "success",
        "message": "Protected endpoint"
    }), 200

@app.route('/metrics')
def metrics():
    """Enhanced metrics endpoint for monitoring"""
    with metrics_lock:
        system_metrics = {
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'uptime_seconds': time.time() - app_start_time,
            'request_metrics': dict(request_metrics),
            'protected_queue_size': len(protected_request_timestamps)
        }
    return jsonify(system_metrics)

if __name__ == '__main__':
    logger.info("🚀 Starting Flask application on port 5000")
    app.run(host='0.0.0.0', port=5000, threaded=True)