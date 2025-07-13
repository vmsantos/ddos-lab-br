import argparse
import glob
import os
from datetime import datetime

# Try to import analysis dependencies with graceful fallback
try:
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    ANALYSIS_AVAILABLE = True
except ImportError as e:
    print("⚠️  Analysis dependencies not available.")
    print("Install with: pip3 install -r analysis_requirements.txt")
    print("Or use the simple analyzer: python3 simple_analyze.py --latest")
    print(f"Missing: {e}")
    ANALYSIS_AVAILABLE = False

def analyze_attack_data(csv_file):
    """Analyze DDoS attack monitoring data and generate visualizations"""
    
    # Read the CSV data
    df = pd.read_csv(csv_file)
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
    
    # Set up the plotting style
    plt.style.use('seaborn-v0_8')
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('DDoS Attack Analysis Dashboard', fontsize=16, fontweight='bold')
    
    # 1. System Resource Usage
    axes[0, 0].plot(df['datetime'], df['cpu_percent'], label='CPU %', color='red', linewidth=2)
    axes[0, 0].plot(df['datetime'], df['memory_percent'], label='Memory %', color='blue', linewidth=2)
    axes[0, 0].set_title('System Resource Usage')
    axes[0, 0].set_ylabel('Percentage')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Response Times
    axes[0, 1].plot(df['datetime'], df['health_latency'], label='Health', alpha=0.7)
    axes[0, 1].plot(df['datetime'], df['v1_latency'], label='V1 (Vulnerable)', alpha=0.7)
    axes[0, 1].plot(df['datetime'], df['v2_latency'], label='V2 (Protected)', alpha=0.7)
    axes[0, 1].set_title('Endpoint Response Times')
    axes[0, 1].set_ylabel('Seconds')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. HTTP Status Codes
    status_data = []
    for endpoint in ['health', 'v1', 'v2']:
        status_col = f'{endpoint}_status'
        if status_col in df.columns:
            success_rate = (df[status_col] == 200).mean() * 100
            status_data.append({'endpoint': endpoint.upper(), 'success_rate': success_rate})
    
    if status_data:
        status_df = pd.DataFrame(status_data)
        bars = axes[0, 2].bar(status_df['endpoint'], status_df['success_rate'])
        axes[0, 2].set_title('Success Rate by Endpoint')
        axes[0, 2].set_ylabel('Success Rate (%)')
        axes[0, 2].set_ylim(0, 100)
        
        # Color bars based on success rate
        for bar, rate in zip(bars, status_df['success_rate']):
            if rate >= 95:
                bar.set_color('green')
            elif rate >= 80:
                bar.set_color('orange')
            else:
                bar.set_color('red')
    
    # 4. Network Connections
    axes[1, 0].plot(df['datetime'], df['network_connections'], color='purple', linewidth=2)
    axes[1, 0].set_title('Active Network Connections')
    axes[1, 0].set_ylabel('Connections')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 5. Response Time Distribution
    response_times = []
    labels = []
    for endpoint in ['health', 'v1', 'v2']:
        latency_col = f'{endpoint}_latency'
        if latency_col in df.columns:
            # Filter out error responses (999s)
            valid_times = df[df[latency_col] < 10][latency_col]
            if len(valid_times) > 0:
                response_times.append(valid_times)
                labels.append(endpoint.upper())
    
    if response_times:
        axes[1, 1].boxplot(response_times, labels=labels)
        axes[1, 1].set_title('Response Time Distribution')
        axes[1, 1].set_ylabel('Seconds')
        axes[1, 1].grid(True, alpha=0.3)
    
    # 6. Attack Impact Timeline
    axes[1, 2].fill_between(df['datetime'], 0, df['cpu_percent'], alpha=0.3, color='red', label='CPU')
    axes[1, 2].plot(df['datetime'], df['v1_latency'] * 1000, color='blue', label='V1 Latency (ms)')
    axes[1, 2].set_title('Attack Impact Over Time')
    axes[1, 2].set_ylabel('CPU % / Latency (ms)')
    axes[1, 2].legend()
    axes[1, 2].grid(True, alpha=0.3)
    
    # Adjust layout and save
    plt.tight_layout()
    
    # Generate filename based on CSV filename
    base_name = os.path.splitext(os.path.basename(csv_file))[0]
    output_file = f'analysis_{base_name}.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"📊 Analysis saved to: {output_file}")
    
    # Generate summary statistics
    print("\n📈 Summary Statistics:")
    print("=" * 50)
    
    # System performance
    avg_cpu = df['cpu_percent'].mean()
    max_cpu = df['cpu_percent'].max()
    avg_memory = df['memory_percent'].mean()
    
    print(f"Average CPU usage: {avg_cpu:.1f}%")
    print(f"Peak CPU usage: {max_cpu:.1f}%")
    print(f"Average Memory usage: {avg_memory:.1f}%")
    
    # Endpoint performance
    for endpoint in ['health', 'v1', 'v2']:
        latency_col = f'{endpoint}_latency'
        status_col = f'{endpoint}_status'
        
        if latency_col in df.columns:
            valid_latencies = df[df[latency_col] < 10][latency_col]
            success_rate = (df[status_col] == 200).mean() * 100 if status_col in df.columns else 0
            
            if len(valid_latencies) > 0:
                avg_latency = valid_latencies.mean()
                p95_latency = valid_latencies.quantile(0.95)
                print(f"{endpoint.upper()} endpoint - Success: {success_rate:.1f}%, "
                      f"Avg latency: {avg_latency:.3f}s, P95: {p95_latency:.3f}s")
    
    # Attack effectiveness
    connection_peak = df['network_connections'].max()
    print(f"Peak network connections: {connection_peak}")
    
    return df

def main():
    if not ANALYSIS_AVAILABLE:
        print("\n💡 Using simple analysis instead...")
        import subprocess
        import sys
        
        # Get the same arguments and pass them to simple analyzer
        parser = argparse.ArgumentParser(description='Analyze DDoS attack monitoring data')
        parser.add_argument('--file', help='Specific CSV file to analyze')
        parser.add_argument('--latest', action='store_true', help='Analyze the latest CSV file')
        parser.add_argument('--all', action='store_true', help='Analyze all CSV files')
        args = parser.parse_args()
        
        # Build command for simple analyzer
        cmd = [sys.executable, 'simple_analyze.py']
        if args.file:
            cmd.extend(['--file', args.file])
        elif args.latest:
            cmd.append('--latest')
        
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            print("❌ Error running simple analyzer")
        except FileNotFoundError:
            print("❌ simple_analyze.py not found")
        return
    
    parser = argparse.ArgumentParser(description='Analyze DDoS attack monitoring data')
    parser.add_argument('--file', help='Specific CSV file to analyze')
    parser.add_argument('--latest', action='store_true', help='Analyze the latest CSV file')
    parser.add_argument('--all', action='store_true', help='Analyze all CSV files')
    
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
    elif args.all:
        files = glob.glob('monitoring_logs/metrics_*.csv')
    else:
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
        print(f"\n🔍 Analyzing: {file}")
        try:
            analyze_attack_data(file)
        except Exception as e:
            print(f"❌ Error analyzing {file}: {str(e)}")

if __name__ == "__main__":
    main()
