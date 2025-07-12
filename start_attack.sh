#!/bin/bash

# Parar tudo primeiro
docker compose stop attacker
docker compose rm -f attacker

# Reiniciar containers
docker compose up -d --scale attacker=10

# Executar ataque em TODOS os containers
for container in $(docker ps --filter "name=ddos-sim4-attacker" --format "{{.Names}}"); do
  echo "Iniciando ataque no container $container"
  docker exec -d $container python attacker.py
done

echo "Ataque iniciado em todos os containers. Verifique os logs:"
echo "docker compose logs attacker"