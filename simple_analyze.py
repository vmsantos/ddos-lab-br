#!/usr/bin/env python3
"""
Simple analysis script that works without heavy dependencies
Provides basic statistics and insights from monitoring data
"""

import json
import csv
import os
import glob
import argparse
from collections import defaultdict
import statistics

def simple_analyze(csv_file):
    """Analyze attack data using only standard library"""
    
    if not os.path.exists(csv_file):
        print(f"❌ File not found: {csv_file}")
        return
    
    print(f"Analisando: {csv_file}")
    print("=" * 60)
    
    # Read CSV data
    data = []
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            data = list(reader)
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return
    
    if not data:
        print("❌ No data found in CSV file")
        return
    
    print(f"Total de pontos de dados: {len(data)}")
    
    # Convert numeric fields
    numeric_fields = ['cpu_percent', 'memory_percent', 'health_latency', 
                     'v1_latency', 'v2_latency', 'network_connections']
    
    for row in data:
        for field in numeric_fields:
            try:
                row[field] = float(row[field]) if row[field] not in ['', 'None'] else 0
            except (ValueError, KeyError):
                row[field] = 0
    
    # System Performance Analysis
    print("\n💻 System Performance:")
    print("-" * 30)
    
    cpu_values = [row['cpu_percent'] for row in data if row['cpu_percent'] > 0]
    mem_values = [row['memory_percent'] for row in data if row['memory_percent'] > 0]
    
    if cpu_values:
        print(f"CPU Usage - Avg: {statistics.mean(cpu_values):.1f}%, "
              f"Max: {max(cpu_values):.1f}%, "
              f"Min: {min(cpu_values):.1f}%")
    
    if mem_values:
        print(f"Memory Usage - Avg: {statistics.mean(mem_values):.1f}%, "
              f"Max: {max(mem_values):.1f}%, "
              f"Min: {min(mem_values):.1f}%")
    
    # Network Analysis
    connections = [row['network_connections'] for row in data if row['network_connections'] > 0]
    if connections:
        print(f"Network Connections - Avg: {statistics.mean(connections):.0f}, "
              f"Peak: {max(connections):.0f}")
    
    # Endpoint Performance Analysis
    print("\nDesempenho dos Endpoints:")
    print("-" * 30)
    
    endpoints = {
        'Health': 'health_latency',
        'V1 (Vulnerable)': 'v1_latency', 
        'V2 (Protected)': 'v2_latency'
    }
    
    for name, field in endpoints.items():
        latencies = [row[field] for row in data if 0 < row[field] < 10]  # Filter invalid values
        
        if latencies:
            avg_latency = statistics.mean(latencies)
            max_latency = max(latencies)
            p95_latency = sorted(latencies)[int(len(latencies) * 0.95)] if len(latencies) > 20 else max_latency
            
            print(f"{name}:")
            print(f"  Avg: {avg_latency:.3f}s, Max: {max_latency:.3f}s, P95: {p95_latency:.3f}s")
            
            # Performance assessment
            if avg_latency < 0.1:
                status = "🟢 Excellent"
            elif avg_latency < 0.5:
                status = "🟡 Good"
            elif avg_latency < 2.0:
                status = "🟠 Degraded"
            else:
                status = "🔴 Severely Impacted"
            
            print(f"  Status: {status}")
    
    # Success Rate Analysis
    print("\nAnálise da Taxa de Sucesso:")
    print("-" * 30)
    
    status_fields = {
        'Health': 'health_status',
        'V1': 'v1_status',
        'V2': 'v2_status'
    }
    
    for name, field in status_fields.items():
        if field in data[0]:
            total_requests = len([row for row in data if row[field] != ''])
            successful_requests = len([row for row in data if row[field] == '200'])
            
            if total_requests > 0:
                success_rate = (successful_requests / total_requests) * 100
                print(f"{name}: {success_rate:.1f}% ({successful_requests}/{total_requests})")
    
    # Attack Impact Timeline
    print("\nAnálise do Impacto do Ataque:")
    print("-" * 30)
    
    # Detect attack periods (high CPU or high latency)
    attack_indicators = []
    for i, row in enumerate(data):
        cpu_high = row['cpu_percent'] > 70
        latency_high = row['v1_latency'] > 1.0 or row['v2_latency'] > 1.0
        
        if cpu_high or latency_high:
            attack_indicators.append(i)
    
    if attack_indicators:
        attack_duration = len(attack_indicators) * 2  # Assuming 2-second intervals
        print(f"Attack detected for approximately {attack_duration} seconds")
        print(f"Attack coverage: {len(attack_indicators)}/{len(data)} data points")
        
        # Recovery analysis
        if attack_indicators[-1] < len(data) - 5:  # If attack ended before monitoring
            recovery_start = attack_indicators[-1]
            recovery_data = data[recovery_start:]
            
            normal_cpu = [row['cpu_percent'] for row in recovery_data if row['cpu_percent'] < 30]
            if normal_cpu:
                recovery_time = len(recovery_data) - len(normal_cpu)
                print(f"Estimated recovery time: {recovery_time * 2} seconds")
    else:
        print("No significant attack impact detected")
    
    # Recommendations
    print("\n💡 Recommendations:")
    print("-" * 30)
    
    if cpu_values and max(cpu_values) > 90:
        print("🔥 High CPU usage detected - consider implementing CPU-based rate limiting")
    
    if any(row['v1_latency'] > 2.0 for row in data):
        print("🐌 High latency on vulnerable endpoint - attack was effective")
    
    if any(row['v2_latency'] > 1.0 for row in data):
        print("Endpoint protegido mostrando estresse - considere rate limiting mais forte")
    
    connection_peaks = [c for c in connections if c > 500] if connections else []
    if connection_peaks:
        print("🌐 High connection count detected - monitor for connection exhaustion")
    
    print(f"\n📄 Full analysis report available in: analysis_simple_{os.path.basename(csv_file).replace('.csv', '')}.txt")

def main():
    parser = argparse.ArgumentParser(description='Simple DDoS attack data analysis')
    parser.add_argument('--file', help='Specific CSV file to analyze')
    parser.add_argument('--latest', action='store_true', help='Analyze the latest CSV file')
    
    args = parser.parse_args()
    
    if args.file:
        files = [args.file]
    elif args.latest:
        files = glob.glob('monitoring_logs/metrics_*.csv')
        if files:
            files = [max(files, key=os.path.getctime)]
        else:
            print("❌ No monitoring data found. Run enhanced monitoring first:")
            print("   ./enhanced_monitor.sh 5")
            return
    else:
        # Default to latest if no args provided
        files = glob.glob('monitoring_logs/metrics_*.csv')
        if files:
            files = [max(files, key=os.path.getctime)]
        else:
            print("❌ No monitoring data found. Run enhanced monitoring first:")
            print("   ./enhanced_monitor.sh 5")
            return
    
    if not files:
        print("❌ No CSV files found to analyze")
        return
    
    for file in files:
        simple_analyze(file)

if __name__ == "__main__":
    main()
