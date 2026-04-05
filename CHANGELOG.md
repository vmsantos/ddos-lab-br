# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-04-05
### Added
- Simulador DDoS com múltiplos padrões: `flood`, `slowloris`, `postflood`, `mixed`.
- Proteção via Nginx com rate limiting e regras básicas de WAF.
- Monitoramento com exportador em formato Prometheus (`prometheus_monitor.py`).
- Ferramentas de análise e scripts de demonstração (`DEMO_GUIDE.md`, `TECHNICAL_REPORT.md`).
- Docker Compose orchestration e orquestração dos atacantes.

### Changed
- Tradução completa para PT-BR e melhorias na documentação.

### Notes
- This is an educational project; do not use it against systems you do not own.
