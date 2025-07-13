# 🎯 Guia Completo de Demonstração - Simulador DDoS

## 📋 **Pré-requisitos**
- Docker e Docker Compose instalados
- Python 3.8+ (para scripts locais)
- Pelo menos 4GB RAM livre
- Portas 80 e 5000 disponíveis

---

## 🚀 **FASE 1: Configuração Inicial**

### 1.1 Preparar o Ambiente
```bash
# Clonar/navegar para o projeto
cd ddos-sim4

# Dar permissões de execução
chmod +x *.sh

# Configurar ambiente de análise (opcional)
./setup_analysis.sh
```

### 1.2 Iniciar Infraestrutura
```bash
# Configuração automática e teste básico
./setup_and_test.sh

# OU manualmente:
docker compose up -d api nginx
```

### 1.3 Verificar Serviços
```bash
# Verificar se serviços estão rodando
docker compose ps

# Testar endpoints
curl http://localhost:80/health
curl http://localhost:80/api/v1/data  # Vulnerável
curl http://localhost:80/api/v2/data  # Protegido
```

---

## ⚔️ **FASE 2: Demonstração de Ataques**

### 2.1 Ataque Básico (GET Flood)
```bash
# Ataque leve no endpoint vulnerável
./start_attack.sh vulnerable 30 50 2 sync

# Monitorar em tempo real (nova janela)
python3 monitor.py

# Ver logs detalhados
docker compose logs -f attacker
```

### 2.2 Ataque Avançado (Múltiplos Padrões)
```bash
# Parar ataque anterior
./stop_attack.sh

# Ataque Slowloris (conexões lentas)
./start_attack.sh vulnerable 45 20 3 pattern slowloris

# Ataque POST Flood
./start_attack.sh vulnerable 45 30 3 pattern postflood

# Ataque Misto (vários padrões)
./start_attack.sh protected 60 40 4 pattern mixed
```

### 2.3 Teste de Proteções
```bash
# Atacar endpoint protegido vs vulnerável
./start_attack.sh protected 60 100 5 sync    # Rate limited
./start_attack.sh vulnerable 60 100 5 sync   # Sem proteção

# Comparar resultados nos logs
```

---

## 📊 **FASE 3: Monitoramento Avançado**

### 3.1 Monitor Prometheus (Tempo Real)
```bash
# Monitor avançado com métricas detalhadas
python3 prometheus_monitor.py

# Com intervalo personalizado
python3 prometheus_monitor.py --interval 3
```

### 3.2 Monitor Enhanced (CSV + Análise)
```bash
# Monitor com export de dados (executar em background)
./enhanced_monitor.sh 5 &

# Enquanto isso, executar ataques
./start_attack.sh protected 120 200 8 pattern mixed
```

### 3.3 Análise de Dados
```bash
# Após ataques, analisar dados coletados
python3 simple_analyze.py

# Análise avançada (se pandas/matplotlib disponível)
python3 analyze_attack.py

# Export de métricas Prometheus
python3 prometheus_monitor.py --export --output demo_metrics.txt
```

---

## 🛡️ **FASE 4: Demonstração de Mitigações**

### 4.1 Comparação de Proteções
```bash
# Cenário 1: Sem proteção (API direta)
./start_attack.sh vulnerable 60 200 10 sync
# Observe: Todas requisições passam

# Cenário 2: Com rate limiting (via Nginx)
./start_attack.sh protected 60 200 10 sync  
# Observe: Muitas requisições bloqueadas (429)
```

### 4.2 Teste de Diferentes Ataques
```bash
# Slowloris vs Rate Limiting
./start_attack.sh protected 90 30 5 pattern slowloris

# POST Flood vs Proteções
./start_attack.sh protected 90 50 5 pattern postflood

# Monitorar efetividade
curl http://localhost:80/metrics  # Ver estatísticas
```

### 4.3 Análise de Efetividade
```bash
# Comparar métricas antes/durante/após ataques
python3 prometheus_monitor.py --export --output pre_attack.txt
# [executar ataque]
python3 prometheus_monitor.py --export --output during_attack.txt
# [parar ataque]
python3 prometheus_monitor.py --export --output post_attack.txt
```

---

## 📈 **FASE 5: Resultados e Métricas**

### 5.1 Métricas do Sistema
- **CPU Usage**: Varia entre 20-80% durante ataques
- **Conexões Ativas**: Picos de 100-500+ durante ataques
- **Response Time**: Vulnerável ~50ms, Protegido ~200ms
- **Success Rate**: Vulnerável ~95%, Protegido ~30-60%

### 5.2 Efetividade das Proteções
- **Rate Limiting**: Reduz 40-70% das requisições maliciosas
- **Connection Limits**: Previne esgotamento de recursos
- **Timeouts**: Mitiga ataques Slowloris
- **WAF Rules**: Bloqueia user agents suspeitos

### 5.3 Comparação de Ataques
| Padrão    | RPS Médio | Taxa Sucesso | Impacto CPU | Efetivo Contra |
|-----------|-----------|--------------|-------------|----------------|
| Flood     | 300-500   | 95%→30%      | Alto        | Rate limiting  |
| Slowloris | 20-50     | 70%→10%      | Médio       | Timeouts       |
| POST      | 100-200   | 90%→20%      | Alto        | Rate + Size    |
| Mixed     | 200-400   | 85%→25%      | Muito Alto  | Múltiplas      |

---

## 🧹 **FASE 6: Limpeza**

### 6.1 Parar Todos os Serviços
```bash
# Parar ataques
./stop_attack.sh

# Parar infraestrutura
docker compose down

# Limpar recursos
docker system prune -f
```

### 6.2 Arquivos Gerados
```bash
# Ver dados coletados
ls monitoring_logs/
ls *.txt *.csv

# Exemplo de análise final
cat demo_metrics.txt | grep "ddos_endpoint_response_time"
```

---

## 🎥 **Roteiro de Demonstração (10 minutos)**

### Minutos 1-2: Setup
- `./setup_and_test.sh`
- Explicar arquitetura: API → Nginx → Proteções

### Minutos 3-4: Ataque Básico
- `./start_attack.sh vulnerable 30 100 5 sync`
- Mostrar monitor: `python3 monitor.py`
- Observar: sem proteção, tudo passa

### Minutos 5-6: Proteções
- `./start_attack.sh protected 30 100 5 sync`
- Mostrar diferença nos logs
- Observar rate limiting (429 errors)

### Minutos 7-8: Ataques Avançados
- `./start_attack.sh protected 45 30 3 pattern slowloris`
- Explicar diferentes padrões
- Mostrar métricas: `python3 prometheus_monitor.py`

### Minutos 9-10: Resultados
- `python3 simple_analyze.py`
- Comparar efetividade
- Discutir proteções reais

---

## 🔧 **Troubleshooting Comum**

### Portas em Uso
```bash
# Verificar portas
netstat -tulpn | grep ':80\|:5000'
# Matar processos se necessário
sudo fuser -k 80/tcp 5000/tcp
```

### Docker Issues
```bash
# Rebuild containers
docker compose down
docker compose build --no-cache
docker compose up -d
```

### Permissões
```bash
# Scripts não executam
chmod +x *.sh
# Python não encontrado
python3 --version
pip3 install -r analysis_requirements.txt
```

### Performance
```bash
# Sistema lento durante testes
# Reduzir threads/containers:
./start_attack.sh protected 30 50 3 sync
```

---

## 📊 **Entendendo as Métricas**

### Monitor Básico (monitor.py)
- **RPS**: Requisições por segundo
- **Status**: Códigos HTTP retornados
- **CPU/RAM**: Uso de recursos do sistema

### Monitor Prometheus (prometheus_monitor.py)
- **ddos_cpu_percent**: Uso da CPU
- **ddos_active_connections**: Conexões ativas
- **ddos_endpoint_response_time**: Tempo de resposta
- **ddos_attack_requests_total**: Total de requisições

### Monitor Enhanced (enhanced_monitor.sh)
- **CSV Export**: Dados históricos para análise
- **Métricas por Endpoint**: Performance individualizada
- **Timeline**: Evolução dos ataques ao longo do tempo

---

Este guia permite demonstrar completamente as capacidades do simulador, desde ataques básicos até análises avançadas com métricas Prometheus! 🚀
