import time
import psutil
import requests
import logging
import datetime

# Configuração
API_URL = "http://localhost:80"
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
    
    endpoints = [
        "/health",
        "/status",
        # "/api/v1/data",
        # "/api/v2/data"
    ]
    
    try:
        while True:
            # Coletar métricas do sistema
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            
            results = []
            for endpoint in endpoints:
                # Add 0.5s delay between endpoint checks
                time.sleep(0.5)
                status_code, latency = test_endpoint(endpoint)
                results.append((status_code, latency))
            
            # Log
            logger.info(
                f"CPU: {cpu:.1f}% | "
                f"MEM: {mem:.1f}% | "
                f"Health: {results[0][0]} ({results[0][1]:.3f}s) | "
                f"Status: {results[1][0]} ({results[1][1]:.3f}s) | "
                # f"V1: {results[2][0]} ({results[2][1]:.3f}s) | "
                # f"V2: {results[3][0]} ({results[3][1]:.3f}s)"
            )
            
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        logger.info("Monitoramento encerrado")
    except Exception as e:
        logger.error(f"Erro: {str(e)}")

if __name__ == "__main__":
    main()