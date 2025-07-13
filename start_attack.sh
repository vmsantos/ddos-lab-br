#!/bin/bash

# Script para ataques DDoS com múltiplos padrões
# Usage: ./start_attack.sh [TARGET] [DURATION] [THREADS] [INSTANCES] [ATTACKER_TYPE] [PATTERN]

# Parâmetros
TARGET=${1:-"vulnerable"}  # "vulnerable" ou "protected"
DURATION=${2:-120}          # Duração em segundos
THREADS=${3:-200}           # Threads por container
INSTANCES=${4:-10}          # Número de containers
ATTACKER_TYPE=${5:-"sync"}  # "sync", "async" ou "pattern"
PATTERN=${6:-"flood"}       # "flood", "slowloris", "postflood", "mixed" (apenas para pattern)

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
        echo "ERRO: Alvo inválido. Use:"
        echo "   vulnerable (ou v1) - Atacar API vulnerável diretamente"
        echo "   protected (ou v2)  - Atacar API protegida via Nginx"
        echo ""
        echo "Tipos de atacante:"
        echo "   sync     - Ataque síncrono tradicional"
        echo "   async    - Ataque assíncrono de alta performance"
        echo "   pattern  - Ataques com padrões específicos"
        echo ""
        echo "Padrões de ataque (apenas para type=pattern):"
        echo "   flood     - Flood tradicional de requisições GET"
        echo "   slowloris - Conexões lentas que ficam abertas"
        echo "   postflood - Flood de requisições POST"
        echo "   mixed     - Combinação de diferentes padrões"
        echo ""
        echo "Exemplos:"
        echo "   ./start_attack.sh vulnerable 60 100 5 sync"
        echo "   ./start_attack.sh protected 120 200 10 async"
        echo "   ./start_attack.sh vulnerable 90 50 3 pattern slowloris"
        echo "   ./start_attack.sh protected 60 100 5 pattern mixed"
        exit 1
        ;;
esac

# Parar e remover containers existentes
echo "Limpando containers existentes..."
docker compose stop attacker 2>/dev/null
docker compose rm -f attacker 2>/dev/null

echo ""
echo "Iniciando Ataque DDoS"
echo "===================="
echo "Alvo: $DESCRIPTION"
echo "URL: $TARGET_HOST:$TARGET_PORT$ENDPOINT"
echo "Duração: $DURATION segundos"
echo "Threads por container: $THREADS"
echo "Containers: $INSTANCES"
echo "Tipo: $ATTACKER_TYPE"
if [ "$ATTACKER_TYPE" = "pattern" ]; then
    echo "Padrão: $PATTERN"
fi
echo ""

if [ "$ATTACKER_TYPE" = "async" ]; then
    echo "Iniciando ataque assíncrono..."
    # Para ataques assíncronos, usar async_attacker.py
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACKER_SCRIPT="async_attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
elif [ "$ATTACKER_TYPE" = "pattern" ]; then
    echo "Iniciando ataque com padrão $PATTERN..."
    # Para ataques com padrões, usar pattern_attacker.py
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACK_PATTERN="$PATTERN" \
    ATTACKER_SCRIPT="pattern_attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
else
    echo "Iniciando ataque síncrono..."
    # Para ataques síncronos, usar attacker.py padrão
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACKER_SCRIPT="attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
fi

echo ""
echo "Ataque iniciado com sucesso!"
echo ""
echo "Monitoramento:"
echo "   docker compose logs -f attacker    # Logs dos atacantes"
echo "   python3 monitor.py                 # Monitor básico"
echo "   ./enhanced_monitor.sh 5             # Monitor avançado (5 min)"
echo ""
echo "Para parar: ./stop_attack.sh"