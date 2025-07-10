#!/bin/bash

# Configuração
API_URL="http://localhost:5000"
ATTACK_DURATION=120

# Parar containers existentes
docker compose down >/dev/null 2>&1

# Iniciar containers
echo "Iniciando containers..."
docker compose up -d

# Aguardar API iniciar
echo -n "Aguardando API iniciar..."
while true; do
    if curl -s "$API_URL/health" >/dev/null; then
        break
    fi
    sleep 1
    echo -n "."
done
echo " OK"

# Testar endpoints
echo -e "\n=== TESTES INICIAIS ==="
echo "Endpoint raiz:"
curl -s "$API_URL"
echo -e "\n\nEndpoint vulnerável:"
curl -s "$API_URL/api/v1/data" | jq
echo -e "\nEndpoint protegido (5/min):"
for i in {1..6}; do
    echo -n "Requisição $i: "
    curl -s -w "HTTP %{http_code}\n" "$API_URL/api/v2/data" -o /dev/null
    sleep 1
done
echo -n "Status API: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/status" -o /dev/null

# Iniciar ataque
echo -e "\n=== 🚀 INICIANDO ATAQUE ==="
echo "Ataque em andamento por $ATTACK_DURATION segundos..."

# Monitoramento
echo -e "\n=== 📊 MONITORAMENTO ==="
echo "Tempo | Conexões | Memória API | CPU API | Latência | Status"
start_time=$(date +%s)
for i in $(seq 1 $ATTACK_DURATION); do
    # Obter métricas
    connections=$(docker exec api sh -c "netstat -an | grep ':5000' | grep ESTABLISHED | wc -l" 2>/dev/null || echo "0")
    api_stats=$(docker stats api --no-stream --format "{{.MemUsage}}|{{.CPUPerc}}" 2>/dev/null || echo "N/A|N/A")
    
    # Medir latência
    start_measure=$(date +%s.%N)
    curl -s -o /dev/null "$API_URL/api/v1/data"
    latency=$(echo "$(date +%s.%N) - $start_measure" | bc | awk '{printf "%.2f", $0}')
    
    # Verificar status
    status_code=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL/status")
    status=$([ "$status_code" == "200" ] && echo "ONLINE" || echo "OFFLINE")
    
    # Formatar tempo
    elapsed_sec=$(( $(date +%s) - start_time ))
    min=$(( elapsed_sec / 60 ))
    sec=$(( elapsed_sec % 60 ))
    
    printf "%02d:%02d | %6d | %12s | %6s | %5ss | %7s\n" \
        $min $sec \
        "$connections" \
        "$(echo "$api_stats" | cut -d '|' -f 1)" \
        "$(echo "$api_stats" | cut -d '|' -f 2)" \
        "$latency" \
        "$status"
    
    sleep 1
done

# Resultados finais
echo -e "\n=== 📈 RESULTADOS ==="
echo "Testando endpoints após ataque:"
echo -n "Endpoint vulnerável: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/api/v1/data" -o /dev/null
echo -n "Endpoint protegido: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/api/v2/data" -o /dev/null
echo -n "Status API: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/status" -o /dev/null

# Coletar logs do ataque
echo -e "\nLogs do atacante:"
docker logs attacker | tail -n 20

# Parar containers
docker compose down
