from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import logging
import time
import hashlib
import os

app = Flask(__name__)
limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def home():
    return "API DDoS Simulator - /api/v1/data | /api/v2/data | /metrics | /health | /status"

@app.route('/health')
def health():
    return "OK", 200

@app.route('/status')
def status():
    return "ONLINE", 200  # Simplified status check

@app.route('/api/v1/data')
def vulnerable():
    start_time = time.time()
    
    # Heavy processing to consume CPU
    for _ in range(10000):
        hashlib.sha256(b"heavy_computation").hexdigest()
    
    # Simulate database access
    time.sleep(0.01)
    
    logger.info(f"Request processed in {time.time()-start_time:.4f}s")
    return jsonify({
        "status": "success",
        "message": "Vulnerable endpoint accessed",
        "processing_time": time.time()-start_time
    })

@app.route('/api/v2/data')
@limiter.limit("5 per minute")
def protected():
    return jsonify({
        "status": "success",
        "message": "Protected endpoint accessed"
    })

@app.route('/metrics')
def metrics():
    return jsonify({
        "status": "running",
        "endpoints": {
            "/api/v1/data": "unprotected",
            "/api/v2/data": "rate-limited"
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)