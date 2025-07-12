# Simulador de Ataque DDoS API-Centric

## Como usar:

1. **Iniciar a infraestrutura:**
```bash
docker compose up -d api

Iniciar ataque a um endpoint:

bash
./start_attack.sh <endpoint> [duração]
# Exemplo: 
./start_attack.sh /api/v1/data 60

Monitorar o sistema:

bash
python3 monitor.py

Parar o ataque:

bash
./stop_attack.sh


Endpoints:
/api/v1/data - Endpoint vulnerável

/api/v2/data - Endpoint protegido (rate-limited)

/health - Health check

/status - Status de desempenho



### Como usar o sistema:

1. **Inicie a API:**
```bash
docker compose up -d api

python3 monitor.py


# Ataque ao endpoint vulnerável por 120 segundos
./start_attack.sh /api/v1/data 120

# Ataque ao endpoint protegido por 60 segundos
./start_attack.sh /api/v2/data 60

./stop_attack.sh