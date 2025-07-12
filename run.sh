#!/bin/bash

API_URL="http://localhost:5000"
ATTACK_DURATION=120

docker compose down >/dev/null 2>&1

echo "Starting containers..."
docker compose up -d --scale attacker=5

echo -n "Waiting for API..."
while true; do
    if curl -s "$API_URL/health" >/dev/null; then
        break
    fi
    sleep 1
    echo -n "."
done
echo " OK"

echo -e "\n=== INITIAL TESTS ==="
echo "Root endpoint:"
curl -s "$API_URL"
echo -e "\n\nVulnerable endpoint:"
curl -s "$API_URL/api/v1/data" | jq
echo -e "\nProtected endpoint (5/min):"
for i in {1..6}; do
    echo -n "Request $i: "
    curl -s -w "HTTP %{http_code}\n" "$API_URL/api/v2/data" -o /dev/null
    sleep 1
done
echo -n "Status API: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/status" -o /dev/null

echo -e "\n=== STARTING ATTACK ==="
echo "Attack running for $ATTACK_DURATION seconds..."

echo -e "\n=== MONITORING ==="
printf "%-8s | %-8s | %-12s | %-8s | %-8s | %-8s | %-8s | %-8s\n" \
    "Time" "Conn" "Memory" "CPU" "Latency" "Status" "ReqCount" "Errors"

start_time=$(date +%s)
for i in $(seq 1 $ATTACK_DURATION); do
    connections=$(docker exec api sh -c "ss -ant | grep 'ESTAB' | grep ':5000' | wc -l" 2>/dev/null || echo "0")
    api_stats=$(docker stats api --no-stream --format "{{.MemUsage}}|{{.CPUPerc}}" 2>/dev/null || echo "N/A|N/A")
    
    start_measure=$(date +%s.%N)
    curl -s -o /dev/null "$API_URL/api/v1/data"
    latency=$(echo "$(date +%s.%N) - $start_measure" | bc | awk '{printf "%.2f", $0}')
    
    status_code=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL/status")
    status=$([ "$status_code" == "200" ] && echo "ONLINE" || echo "OFFLINE")
    
    request_count=$(docker logs api 2>&1 | grep "Request processada" | wc -l)
    error_count=$(docker logs api 2>&1 | grep -i "error\|exception\|timeout" | wc -l)
    
    elapsed_sec=$(( $(date +%s) - start_time ))
    min=$(( elapsed_sec / 60 ))
    sec=$(( elapsed_sec % 60 ))
    
    printf "%02d:%02d | %8s | %12s | %8s | %8s | %8s | %8s | %8s\n" \
        $min $sec \
        "$connections" \
        "$(echo "$api_stats" | cut -d '|' -f 1 | awk '{print $1}')" \
        "$(echo "$api_stats" | cut -d '|' -f 2)" \
        "$latency" \
        "$status" \
        "$request_count" \
        "$error_count"
    
    sleep 1
done

echo -e "\n=== RESULTS ==="
echo "Testing endpoints after attack:"
echo -n "Vulnerable endpoint: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/api/v1/data" -o /dev/null
echo -n "Protected endpoint: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/api/v2/data" -o /dev/null
echo -n "Status API: "
curl -s -w "HTTP %{http_code}\n" "$API_URL/status" -o /dev/null

echo -e "\nAttack logs:"
docker compose logs --tail=50 attacker

docker compose down