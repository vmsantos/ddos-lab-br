# Grafana Dashboard

Import the dashboard `grafana/ddos-lab-dashboard.json` into Grafana:

1. Open Grafana and go to "+" → Import
2. Upload `grafana/ddos-lab-dashboard.json` or paste its JSON
3. Set the Prometheus datasource to your Prometheus instance (default name: `Prometheus`)
4. Import and open the dashboard

Queries used (Prometheus):
- `ddos_cpu_percent`
- `ddos_memory_percent`
- `ddos_endpoint_response_time{endpoint="/health"}`
- `ddos_attack_requests_total`
- `ddos_attack_errors_total`
- `ddos_network_bytes_total{direction="sent"}`

Provisioning (automatic import)
1. Mount directories into the Grafana container so provisioning can load the datasource and dashboards:

```yaml
services:
	grafana:
		image: grafana/grafana:latest
		volumes:
			- ./grafana/provisioning:/etc/grafana/provisioning
			- ./grafana/dashboards:/var/lib/grafana/dashboards
		environment:
			- GF_SECURITY_ADMIN_PASSWORD=admin
		ports:
			- 3000:3000
```

2. Start Grafana and it will provision the Prometheus datasource and import the `DDoS Lab - Overview` dashboard automatically.
