#!/bin/bash

# Script simplificado para ataques DDoS
# Usage: ./start_attack.sh [TARGET] [DURATION] [THREADS] [INSTANCES] [ATTACKER_TYPE]

# Parâmetros
TARGET=${1:-"vulnerable"}  # "vulnerable" ou "protected"
DURATION=${2:-120}          # Duração em segundos
THREADS=${3:-200}           # Threads por container
INSTANCES=${4:-10}          # Número de containers
ATTACKER_TYPE=${5:-"sync"}  # "sync" ou "async"

# Configurações dos alvos
case $TARGET in
    "vulnerable"|"v1")
        ENDPOINT="/api/v1/data"
        TARGET_HOST="api"
        TARGET_PORT="5000"
        DESCRIPTION="API Vulnerável (direto na aplicação)"
        ;;
    "protected"|"v2")
        ENDPOINT="/api/v2/data"
        TARGET_HOST="nginx"
        TARGET_PORT="80"
        DESCRIPTION="API Protegida (via Nginx com rate limiting)"
        ;;
    *)
        echo "ERROR: Invalid target. Use:"
        echo "   vulnerable (or v1) - Attack vulnerable API directly"
        echo "   protected (or v2)  - Attack protected API via Nginx"
        echo ""
        echo "Examples:"
        echo "   ./start_attack.sh vulnerable 60 100 5      # Light attack on vulnerable API"
        echo "   ./start_attack.sh protected 120 200 10     # Heavy attack on protected API"
        echo "   ./start_attack.sh v1 60 100 5 async        # Async attack on vulnerable API"
        exit 1
        ;;
esac

# Stop and remove existing containers
echo "Cleaning up existing containers..."
docker compose stop attacker 2>/dev/null
docker compose rm -f attacker 2>/dev/null

echo ""
echo "Starting DDoS Attack"
echo "==================="
echo "Target: $DESCRIPTION"
echo "URL: $TARGET_HOST:$TARGET_PORT$ENDPOINT"
echo "Duration: $DURATION seconds"
echo "Threads per container: $THREADS"
echo "Containers: $INSTANCES"
echo "Type: $ATTACKER_TYPE"
echo ""

if [ "$ATTACKER_TYPE" = "async" ]; then
    echo "Starting async attack..."
    # For async attacks, use async_attacker.py
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACKER_SCRIPT="async_attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
else
    echo "Starting sync attack..."
    # For sync attacks, use standard attacker.py
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACKER_SCRIPT="attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
fi

echo ""
echo "Attack started successfully!"
echo ""
echo "Monitoring:"
echo "   docker compose logs -f attacker    # Attacker logs"
echo "   python3 monitor.py                 # Basic monitor"
echo "   ./enhanced_monitor.sh 5             # Advanced monitor (5 min)"
echo ""
echo "To stop: ./stop_attack.sh"