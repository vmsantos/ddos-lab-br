from flask import Flask, jsonify
import time
import hashlib
import logging
from collections import deque
import threading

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
    return jsonify({
        "status": "success",
        "message": "Protected endpoint"
    }), 200

if __name__ == '__main__':
    logger.info("🚀 Starting Flask application on port 5000")
    app.run(host='0.0.0.0', port=5000, threaded=True)