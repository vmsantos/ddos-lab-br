import time
import psutil
import requests
import logging
import datetime

# Configuração
API_URL = "http://localhost:5000"
LOG_FILE = "attack_monitor.log"
INTERVAL = 2  # segundos

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%H:%M:%S',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def test_endpoint(endpoint):
    try:
        start = time.time()
        response = requests.get(f"{API_URL}{endpoint}", timeout=3)
        latency = time.time() - start
        return response.status_code, latency
    except Exception as e:
        return 0, 999

def main():
    logger.info("Iniciando monitoramento. Pressione Ctrl+C para parar.")
    
    try:
        while True:
            # Coletar métricas do sistema
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            
            # Testar endpoints
            health_status, health_latency = test_endpoint("/health")
            status_code, status_latency = test_endpoint("/status")
            v1_status, v1_latency = test_endpoint("/api/v1/data")
            v2_status, v2_latency = test_endpoint("/api/v2/data")
            
            # Log
            logger.info(
                f"CPU: {cpu:.1f}% | "
                f"MEM: {mem:.1f}% | "
                f"Health: {health_status} ({health_latency:.3f}s) | "
                f"Status: {status_code} ({status_latency:.3f}s) | "
                f"V1: {v1_status} ({v1_latency:.3f}s) | "
                f"V2: {v2_status} ({v2_latency:.3f}s)"
            )
            
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        logger.info("Monitoramento encerrado")
    except Exception as e:
        logger.error(f"Erro: {str(e)}")

if __name__ == "__main__":
    main()