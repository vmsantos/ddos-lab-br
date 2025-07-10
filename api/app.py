from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import logging
import time
import hashlib
import requests
import os

app = Flask(__name__)
limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")

# Configurar logging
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
    try:
        # Tente acessar o endpoint vulnerável localmente
        requests.get("http://localhost:5000/api/v1/data", timeout=1)
        return "ONLINE", 200
    except:
        return "OFFLINE", 503

@app.route('/api/v1/data')
def vulnerable():
    start_time = time.time()
    
    # Processamento pesado para consumir CPU
    for _ in range(10000):
        hashlib.sha256(b"heavy_computation").hexdigest()
    
    # Simular acesso a banco de dados
    time.sleep(0.01)
    
    logger.info(f"Request processada em {time.time()-start_time:.4f}s")
    return jsonify({
        "status": "success",
        "message": "Endpoint vulnerável acessado",
        "processing_time": time.time()-start_time
    })

@app.route('/api/v2/data')
@limiter.limit("5 per minute")
def protected():
    return jsonify({
        "status": "success",
        "message": "Endpoint protegido acessado"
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
