#!/usr/bin/env python3
"""
Monitor avançado com métricas Prometheus
Coleta e exporta métricas detalhadas do sistema e ataques
"""

import time
import psutil
import requests
import json
import threading
from datetime import datetime
import argparse
import os

class PrometheusMonitor:
    def __init__(self, api_url="http://localhost:80", interval=5):
        self.api_url = api_url
        self.interval = interval
        self.running = False
        self.metrics = {
            'system': {},
            'endpoints': {},
            'attacks': {}
        }
        
    def collect_system_metrics(self):
        """Coletar métricas do sistema"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            network = psutil.net_io_counters()
            
            # Número de conexões ativas
            connections = len(psutil.net_connections(kind='inet'))
            
            self.metrics['system'] = {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_used_gb': memory.used / (1024**3),
                'memory_total_gb': memory.total / (1024**3),
                'disk_percent': disk.percent,
                'disk_used_gb': disk.used / (1024**3),
                'network_bytes_sent': network.bytes_sent,
                'network_bytes_recv': network.bytes_recv,
                'network_packets_sent': network.packets_sent,
                'network_packets_recv': network.packets_recv,
                'active_connections': connections,
                'timestamp': time.time()
            }
        except Exception as e:
            print(f"Erro coletando métricas do sistema: {e}")
    
    def collect_endpoint_metrics(self):
        """Coletar métricas dos endpoints"""
        endpoints = [
            '/health',
            # '/api/v1/data', 
            # '/api/v2/data',
            # '/metrics'
        ]
        
        for endpoint in endpoints:
            url = f"{self.api_url}{endpoint}"
            start_time = time.time()
            
            try:
                response = requests.get(url, timeout=5)
                response_time = (time.time() - start_time) * 1000  # ms
                
                self.metrics['endpoints'][endpoint] = {
                    'status_code': response.status_code,
                    'response_time_ms': response_time,
                    'available': response.status_code < 500,
                    'timestamp': time.time()
                }
                
                # Para o endpoint de métricas, extrair dados adicionais
                if endpoint == '/metrics' and response.status_code == 200:
                    try:
                        metrics_data = response.json()
                        self.metrics['attacks'] = metrics_data.get('endpoints', {})
                    except:
                        pass
                        
            except requests.exceptions.Timeout:
                self.metrics['endpoints'][endpoint] = {
                    'status_code': 0,
                    'response_time_ms': 5000,
                    'available': False,
                    'timeout': True,
                    'timestamp': time.time()
                }
            except Exception as e:
                self.metrics['endpoints'][endpoint] = {
                    'status_code': 0,
                    'response_time_ms': 0,
                    'available': False,
                    'error': str(e),
                    'timestamp': time.time()
                }
    
    def export_prometheus_format(self):
        """Exportar métricas no formato Prometheus"""
        lines = []
        timestamp = int(time.time() * 1000)
        
        # Métricas do sistema
        sys_metrics = self.metrics.get('system', {})
        if sys_metrics:
            lines.append(f"# HELP ddos_cpu_percent Percentual de uso da CPU")
            lines.append(f"# TYPE ddos_cpu_percent gauge")
            lines.append(f"ddos_cpu_percent {sys_metrics.get('cpu_percent', 0)} {timestamp}")
            
            lines.append(f"# HELP ddos_memory_percent Percentual de uso da memória")
            lines.append(f"# TYPE ddos_memory_percent gauge") 
            lines.append(f"ddos_memory_percent {sys_metrics.get('memory_percent', 0)} {timestamp}")
            
            lines.append(f"# HELP ddos_active_connections Número de conexões ativas")
            lines.append(f"# TYPE ddos_active_connections gauge")
            lines.append(f"ddos_active_connections {sys_metrics.get('active_connections', 0)} {timestamp}")
            
            lines.append(f"# HELP ddos_network_bytes_total Total de bytes de rede")
            lines.append(f"# TYPE ddos_network_bytes_total counter")
            lines.append(f"ddos_network_bytes_total{{direction=\"sent\"}} {sys_metrics.get('network_bytes_sent', 0)} {timestamp}")
            lines.append(f"ddos_network_bytes_total{{direction=\"received\"}} {sys_metrics.get('network_bytes_recv', 0)} {timestamp}")
        
        # Métricas dos endpoints
        for endpoint, data in self.metrics.get('endpoints', {}).items():
            endpoint_label = endpoint.replace('/', '_').replace('-', '_')
            
            lines.append(f"# HELP ddos_endpoint_response_time Tempo de resposta do endpoint em ms")
            lines.append(f"# TYPE ddos_endpoint_response_time gauge")
            lines.append(f"ddos_endpoint_response_time{{endpoint=\"{endpoint}\"}} {data.get('response_time_ms', 0)} {timestamp}")
            
            lines.append(f"# HELP ddos_endpoint_status_code Código de status do endpoint")
            lines.append(f"# TYPE ddos_endpoint_status_code gauge")
            lines.append(f"ddos_endpoint_status_code{{endpoint=\"{endpoint}\"}} {data.get('status_code', 0)} {timestamp}")
            
            lines.append(f"# HELP ddos_endpoint_available Disponibilidade do endpoint (1=disponível, 0=indisponível)")
            lines.append(f"# TYPE ddos_endpoint_available gauge")
            lines.append(f"ddos_endpoint_available{{endpoint=\"{endpoint}\"}} {1 if data.get('available', False) else 0} {timestamp}")
        
        # Métricas de ataque
        for endpoint, data in self.metrics.get('attacks', {}).items():
            if isinstance(data, dict):
                endpoint_label = endpoint.replace('/', '_').replace('-', '_')
                
                lines.append(f"# HELP ddos_attack_requests_total Total de requisições de ataque")
                lines.append(f"# TYPE ddos_attack_requests_total counter")
                lines.append(f"ddos_attack_requests_total{{endpoint=\"{endpoint}\"}} {data.get('requests', 0)} {timestamp}")
                
                lines.append(f"# HELP ddos_attack_errors_total Total de erros de ataque")
                lines.append(f"# TYPE ddos_attack_errors_total counter")
                lines.append(f"ddos_attack_errors_total{{endpoint=\"{endpoint}\"}} {data.get('errors', 0)} {timestamp}")
        
        return '\n'.join(lines)
    
    def print_human_readable(self):
        """Imprimir métricas em formato legível"""
        print("\n" + "="*60)
        print(f"📊 MONITOR DDOS - {datetime.now().strftime('%H:%M:%S')}")
        print("="*60)
        
        # Métricas do sistema
        sys_metrics = self.metrics.get('system', {})
        if sys_metrics:
            print(f"🖥️  SISTEMA:")
            print(f"   CPU: {sys_metrics.get('cpu_percent', 0):.1f}%")
            print(f"   Memória: {sys_metrics.get('memory_percent', 0):.1f}% "
                  f"({sys_metrics.get('memory_used_gb', 0):.1f}GB / "
                  f"{sys_metrics.get('memory_total_gb', 0):.1f}GB)")
            print(f"   Conexões Ativas: {sys_metrics.get('active_connections', 0)}")
            print(f"   Rede: ↑{sys_metrics.get('network_bytes_sent', 0):,} ↓{sys_metrics.get('network_bytes_recv', 0):,} bytes")
        
        # Métricas dos endpoints
        endpoints = self.metrics.get('endpoints', {})
        if endpoints:
            print(f"\n🎯 ENDPOINTS:")
            for endpoint, data in endpoints.items():
                status = "🟢" if data.get('available', False) else "🔴"
                response_time = data.get('response_time_ms', 0)
                status_code = data.get('status_code', 0)
                print(f"   {status} {endpoint:<15} {status_code:>3} {response_time:>6.1f}ms")
        
        # Métricas de ataque
        attacks = self.metrics.get('attacks', {})
        if attacks:
            print(f"\n⚔️  ATAQUES:")
            for endpoint, data in attacks.items():
                if isinstance(data, dict):
                    requests = data.get('requests', 0)
                    errors = data.get('errors', 0)
                    success_rate = ((requests - errors) / requests * 100) if requests > 0 else 0
                    print(f"   {endpoint:<15} {requests:>6} req, {errors:>4} err ({success_rate:.1f}% sucesso)")
    
    def monitor_loop(self):
        """Loop principal de monitoramento"""
        while self.running:
            try:
                self.collect_system_metrics()
                self.collect_endpoint_metrics()
                
                # Imprimir métricas
                os.system('clear' if os.name == 'posix' else 'cls')
                self.print_human_readable()
                
                time.sleep(self.interval)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Erro no loop de monitoramento: {e}")
                time.sleep(self.interval)
    
    def start(self):
        """Iniciar monitoramento"""
        print("Iniciando monitor avançado DDoS...")
        print(f"URL da API: {self.api_url}")
        print(f"Intervalo: {self.interval}s")
        print("Pressione Ctrl+C para parar")
        
        self.running = True
        try:
            self.monitor_loop()
        finally:
            self.running = False
            print("\nMonitoramento parado.")
    
    def export_metrics(self, filename=None):
        """Exportar métricas para arquivo"""
        if filename is None:
            filename = f"metrics_prometheus_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(filename, 'w') as f:
            f.write(self.export_prometheus_format())
        
        print(f"Métricas exportadas para: {filename}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Monitor Avançado DDoS com Métricas Prometheus')
    parser.add_argument('--api-url', default='http://localhost:80', 
                        help='URL base da API (padrão: http://localhost:80)')
    parser.add_argument('--interval', type=int, default=5,
                        help='Intervalo entre coletas em segundos (padrão: 5)')
    parser.add_argument('--export', action='store_true',
                        help='Exportar métricas para arquivo e sair')
    parser.add_argument('--output', help='Nome do arquivo de saída para export')
    
    args = parser.parse_args()
    
    monitor = PrometheusMonitor(args.api_url, args.interval)
    
    if args.export:
        # Coletar métricas uma vez e exportar
        monitor.collect_system_metrics()
        monitor.collect_endpoint_metrics()
        monitor.export_metrics(args.output)
    else:
        # Iniciar monitoramento contínuo
        monitor.start()
