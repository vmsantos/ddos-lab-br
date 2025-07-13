#!/bin/bash

# Comprehensive project setup and testing script
# Usage: ./setup_and_test.sh

set -e  # Exit on any error

echo "🚀 DDoS Simulator - Setup and Test"
echo "=================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."
if ! command_exists docker; then
    echo "❌ Docker is required but not installed"
    exit 1
fi

if ! command_exists docker-compose; then
    echo "❌ Docker Compose is required but not installed"
    exit 1
fi

if ! command_exists python3; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Clean up any existing containers
echo "🧹 Cleaning up existing containers..."
docker-compose down --remove-orphans 2>/dev/null || true

# Build and start infrastructure
echo "🏗️  Building and starting infrastructure..."
docker-compose up -d --build nginx api

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
for i in {1..30}; do
    if curl -sf http://localhost/health >/dev/null 2>&1; then
        echo "✅ Services are ready!"
        break
    fi
    echo "   Waiting... ($i/30)"
    sleep 2
done

if ! curl -sf http://localhost/health >/dev/null 2>&1; then
    echo "❌ Services failed to start properly"
    docker-compose logs
    exit 1
fi

# Test endpoints before attack
echo "🧪 Testing endpoints..."
echo "Health endpoint:"
curl -s http://localhost/health
echo -e "\nStatus endpoint:"
curl -s http://localhost/status
echo -e "\nV1 endpoint:"
curl -s http://localhost/api/v1/data | head -c 100
echo -e "\nV2 endpoint:"
curl -s http://localhost/api/v2/data | head -c 100
echo ""

# Install monitoring dependencies if needed
if ! python3 -c "import psutil" 2>/dev/null; then
    echo "📦 Installing monitoring dependencies..."
    pip3 install psutil requests
fi

# Start monitoring in background
echo "📊 Starting monitoring..."
python3 monitor.py &
MONITOR_PID=$!

# Optional: Install analysis dependencies
read -p "📈 Setup advanced analysis environment with charts? [y/N]: " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "� Setting up analysis environment..."
    ./setup_analysis.sh
else
    echo "💡 You can always set up analysis later with: ./setup_analysis.sh"
    echo "   Or use simple analysis: python3 simple_analyze.py --latest"
fi

# Run a short test attack
echo "⚔️  Running test attack (30 seconds)..."
echo "Target: Vulnerable endpoint (/api/v1/data)"
./start_attack.sh /api/v1/data 30 50 2

# Wait for attack to complete
sleep 35

# Stop attack and monitoring
echo "🛑 Stopping test attack..."
./stop_attack.sh
kill $MONITOR_PID 2>/dev/null || true

# Final status check
echo "🏁 Final status check..."
curl -s http://localhost/metrics | python3 -m json.tool || echo "Metrics endpoint not available"

echo ""
echo "✅ Setup and test completed!"
echo ""
echo "📋 Next steps:"
echo "   1. Run attacks: ./start_attack.sh <target> <duration> <threads> <containers> [type]"
echo "      Examples: ./start_attack.sh vulnerable 60 100 2"
echo "                ./start_attack.sh protected 120 200 5 async"
echo "   2. Monitor: python3 monitor.py"
echo "   3. Enhanced monitoring: ./enhanced_monitor.sh <minutes>"
echo "   4. Stop attacks: ./stop_attack.sh"
echo "   5. Simple analysis: python3 simple_analyze.py --latest"
echo "   6. Advanced analysis: source analysis_env/bin/activate && python3 analyze_attack.py --latest"
echo "   7. Setup analysis environment: ./setup_analysis.sh"
echo ""
echo "🎯 Available targets:"
echo "   - vulnerable (v1): API vulnerável - ataque direto na aplicação Flask"
echo "   - protected (v2): API protegida - ataque via Nginx com rate limiting"
echo "   - /health (health check)"
echo "   - /status (performance status)"
echo "   - /metrics (detailed metrics)"
