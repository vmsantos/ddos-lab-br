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
        echo "❌ Alvo inválido. Use:"
        echo "   vulnerable (ou v1) - Ataca API vulnerável diretamente"
        echo "   protected (ou v2)  - Ataca API protegida via Nginx"
        echo ""
        echo "Exemplos:"
        echo "   ./start_attack.sh vulnerable 60 100 5      # Ataque leve na API vulnerável"
        echo "   ./start_attack.sh protected 120 200 10     # Ataque pesado na API protegida"
        echo "   ./start_attack.sh v1 60 100 5 async        # Ataque assíncrono na API vulnerável"
        exit 1
        ;;
esac

# Parar e remover containers existentes
echo "🧹 Limpando containers existentes..."
docker compose stop attacker 2>/dev/null
docker compose rm -f attacker 2>/dev/null

echo ""
echo "🔥 Iniciando Ataque DDoS"
echo "========================"
echo "🎯 Alvo: $DESCRIPTION"
echo "📍 URL: $TARGET_HOST:$TARGET_PORT$ENDPOINT"
echo "⏱️  Duração: $DURATION segundos"
echo "🧵 Threads por container: $THREADS"
echo "📦 Containers: $INSTANCES"
echo "⚡ Tipo: $ATTACKER_TYPE"
echo ""

if [ "$ATTACKER_TYPE" = "async" ]; then
    echo "🚀 Iniciando ataque assíncrono..."
    # Para ataques assíncronos, usar o async_attacker.py
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACKER_SCRIPT="async_attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
else
    echo "🔄 Iniciando ataque síncrono..."
    # Para ataques síncronos, usar o attacker.py padrão
    TARGET_HOST="$TARGET_HOST" \
    TARGET_PORT="$TARGET_PORT" \
    TARGET_ENDPOINT="$ENDPOINT" \
    ATTACK_DURATION="$DURATION" \
    THREADS="$THREADS" \
    ATTACKER_SCRIPT="attacker.py" \
    docker compose up -d --scale attacker=$INSTANCES
fi

echo ""
echo "✅ Ataque iniciado com sucesso!"
echo ""
echo "📊 Monitoramento:"
echo "   docker compose logs -f attacker    # Logs dos atacantes"
echo "   python3 monitor.py                 # Monitor básico"
echo "   ./enhanced_monitor.sh 5             # Monitor avançado (5 min)"
echo ""
echo "🛑 Para parar: ./stop_attack.sh"