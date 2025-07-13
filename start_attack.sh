#!/bin/bash

# Default values
ENDPOINT=${1:-"/api/v1/data"}
DURATION=${2:-120}
THREADS=${3:-200}
INSTANCES=${4:-10}
TARGET_HOST=${5:-"nginx"}
TARGET_PORT=${6:-"80"}

# Stop and remove existing attackers
docker compose stop attacker
docker compose rm -f attacker

echo "🔥 Iniciando ataque DDoS..."
echo "Alvo: $TARGET_HOST:$TARGET_PORT$ENDPOINT"
echo "Duração: $DURATION segundos"
echo "Threads por container: $THREADS"
echo "Containers: $INSTANCES"

# Start new attackers with environment variables
TARGET_HOST="$TARGET_HOST" \
TARGET_PORT="$TARGET_PORT" \
TARGET_ENDPOINT="$ENDPOINT" \
ATTACK_DURATION="$DURATION" \
THREADS="$THREADS" \
docker compose up -d --scale attacker=$INSTANCES

echo "✅ Ataque iniciado com sucesso!"
echo "Monitorar logs: docker compose logs -f attacker"