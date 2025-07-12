from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import time
import hashlib
import logging
import os

app = Flask(__name__)
limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")

# Configuração mínima de logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Variável de saúde
health_status = "OK"
app_start_time = time.time()

@app.route('/')
def home():
    return "API DDoS Simulator"

@app.route('/health')
def health():
    # Sempre retorna OK após 5 segundos de inicialização
    if time.time() - app_start_time > 5:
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
    # Processamento leve
    start_time = time.time()
    for _ in range(50):
        hashlib.sha256(b"light_compute").hexdigest()
    latency = time.time() - start_time
    return jsonify({
        "status": "success",
        "processing_time": latency
    })

@app.route('/api/v2/data')
@limiter.limit("5 per minute per ip")  # Rate limiting readicionado
def protected():
    return jsonify({
        "status": "success",
        "message": "Protected endpoint"
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)