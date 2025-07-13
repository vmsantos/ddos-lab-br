#!/bin/bash

# Enhanced monitoring script with visualization
# Usage: ./enhanced_monitor.sh [duration_minutes]

DURATION_MINUTES=${1:-5}
DURATION_SECONDS=$((DURATION_MINUTES * 60))
API_URL="http://localhost:80"
LOG_DIR="monitoring_logs"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create monitoring directory
mkdir -p $LOG_DIR

echo "Monitoramento Avançado de Ataque DDoS"
echo "Duração: $DURATION_MINUTES minutos"
echo "Logs serão salvos em: $LOG_DIR/"

# Start background monitoring
{
    echo "timestamp,cpu_percent,memory_percent,health_status,health_latency,status_status,status_latency,v1_status,v1_latency,v2_status,v2_latency,network_connections"
    
    END_TIME=$(($(date +%s) + DURATION_SECONDS))
    
    while [ $(date +%s) -lt $END_TIME ]; do
        TIMESTAMP=$(date +%s)
        
        # System metrics
        CPU=$(python3 -c "import psutil; print(f'{psutil.cpu_percent():.1f}')")
        MEM=$(python3 -c "import psutil; print(f'{psutil.virtual_memory().percent:.1f}')")
        CONNECTIONS=$(netstat -tn | grep :80 | wc -l)
        
        # Endpoint testing
        HEALTH_RESULT=$(curl -s -w "%{http_code},%{time_total}" -o /dev/null "$API_URL/health" || echo "0,999")
        STATUS_RESULT=$(curl -s -w "%{http_code},%{time_total}" -o /dev/null "$API_URL/status" || echo "0,999")
        V1_RESULT=$(curl -s -w "%{http_code},%{time_total}" -o /dev/null "$API_URL/api/v1/data" || echo "0,999")
        V2_RESULT=$(curl -s -w "%{http_code},%{time_total}" -o /dev/null "$API_URL/api/v2/data" || echo "0,999")
        
        # Parse results
        HEALTH_STATUS=$(echo $HEALTH_RESULT | cut -d',' -f1)
        HEALTH_LATENCY=$(echo $HEALTH_RESULT | cut -d',' -f2)
        STATUS_STATUS=$(echo $STATUS_RESULT | cut -d',' -f1)
        STATUS_LATENCY=$(echo $STATUS_RESULT | cut -d',' -f2)
        V1_STATUS=$(echo $V1_RESULT | cut -d',' -f1)
        V1_LATENCY=$(echo $V1_RESULT | cut -d',' -f2)
        V2_STATUS=$(echo $V2_RESULT | cut -d',' -f1)
        V2_LATENCY=$(echo $V2_RESULT | cut -d',' -f2)
        
        echo "$TIMESTAMP,$CPU,$MEM,$HEALTH_STATUS,$HEALTH_LATENCY,$STATUS_STATUS,$STATUS_LATENCY,$V1_STATUS,$V1_LATENCY,$V2_STATUS,$V2_LATENCY,$CONNECTIONS"
        
        sleep 2
    done
} > "$LOG_DIR/metrics_$TIMESTAMP.csv" &

MONITOR_PID=$!

# Real-time display
python3 -c "
import time
import subprocess
import signal
import sys

def signal_handler(sig, frame):
    print('\n📋 Monitoring stopped. Check logs in $LOG_DIR/')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

print('Real-time monitoring (Press Ctrl+C to stop):')
print('=' * 80)

while True:
    try:
        # Get latest metrics from API
        result = subprocess.run(['curl', '-s', '$API_URL/metrics'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            import json
            try:
                data = json.loads(result.stdout)
                print(f'\\rCPU: {data.get(\"cpu_percent\", 0):.1f}% | '
                      f'MEM: {data.get(\"memory_percent\", 0):.1f}% | '
                      f'Queue: {data.get(\"protected_queue_size\", 0)} | '
                      f'Requests: {data.get(\"request_metrics\", {}).get(\"total_requests\", 0)}', 
                      end='', flush=True)
            except:
                print('\\rMetrics unavailable', end='', flush=True)
        else:
            print('\\rAPI unavailable', end='', flush=True)
        time.sleep(1)
    except KeyboardInterrupt:
        break
    except:
        time.sleep(1)
        continue
"

# Clean up
kill $MONITOR_PID 2>/dev/null
echo -e "\nMonitoramento concluído. Dados salvos em $LOG_DIR/metrics_$TIMESTAMP.csv"
