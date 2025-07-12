#!/bin/bash

# Parar e remover containers
docker compose stop attacker
docker compose rm -f attacker

# Matar todos os processos python remanescentes
pkill -f "python attacker.py"

echo "💀 Todos os ataques foram exterminados"