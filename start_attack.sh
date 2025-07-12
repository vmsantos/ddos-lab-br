#!/bin/bash

# Default values
ENDPOINT=${1:-"/api/v1/data"}
DURATION=${2:-120}
THREADS=${3:-200}
INSTANCES=${4:-10}

# Stop and remove existing attackers
docker compose stop attacker
docker compose rm -f attacker

# Start new attackers with environment variables
TARGET_ENDPOINT="$ENDPOINT" \
ATTACK_DURATION="$DURATION" \
THREADS="$THREADS" \
docker compose up -d --scale attacker=$INSTANCES

echo "🔥 Ataque iniciado!"
echo "Endpoint: $ENDPOINT"
echo "Duração: $DURATION segundos"
echo "Threads por container: $THREADS"
echo "Containers: $INSTANCES"