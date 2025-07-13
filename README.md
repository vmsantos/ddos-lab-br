# DDoS Simulation Project - Enhanced Edition

A comprehensive educational platform for learning about DDoS attacks, defense mechanisms, and system resilience.

## 🚀 **Quick Start**

### **Automated Setup:**
```bash
./setup_and_test.sh
```

### **Manual Setup:**
```bash
# 1. Start infrastructure
docker compose up -d nginx api

# 2. Run monitoring (in separate terminal)
python3 monitor.py

# 3. Launch attack
./start_attack.sh /api/v1/data 120

# 4. Stop attack
./stop_attack.sh
```

## 🎯 **Available Endpoints**
- **`/api/v1/data`** - Vulnerable endpoint (no protection)
- **`/api/v2/data`** - Protected endpoint (rate limited: 60 req/min)
- **`/health`** - Health check endpoint
- **`/status`** - Performance status endpoint  
- **`/metrics`** - Detailed metrics (new!)

## 🔧 **Enhanced Features**

### **Advanced Monitoring:**
```bash
# Enhanced monitoring with CSV export
./enhanced_monitor.sh 10  # Monitor for 10 minutes

# Simple analysis (no additional dependencies required)
python3 simple_analyze.py --latest

# Advanced analysis with charts (requires additional packages)
python3 analyze_attack.py --latest

# Install analysis dependencies (choose one method):
# Method 1: Virtual environment (recommended)
python3 -m venv analysis_env
source analysis_env/bin/activate
pip install -r analysis_requirements.txt
python3 analyze_attack.py --latest

# Method 2: System packages (Ubuntu/Debian)
sudo apt install python3-pandas python3-matplotlib python3-seaborn

# Method 3: Force install (not recommended)
pip3 install --break-system-packages -r analysis_requirements.txt
```

### **High-Performance Attacks:**
```bash
# Async attacker for higher concurrency
python3 attacker/async_attacker.py --url http://localhost/api/v1/data --concurrency 2000 --duration 300
```

### **Attack Scenarios:**
```bash
# Scenario 1: Light attack on vulnerable endpoint
./start_attack.sh /api/v1/data 60 100 2

# Scenario 2: Heavy attack on protected endpoint  
./start_attack.sh /api/v2/data 120 200 5

# Scenario 3: Multi-endpoint stress test
./start_attack.sh /status 180 150 3
```

## 📊 **Monitoring & Analysis**

### **Real-time Monitoring:**
- System resources (CPU, Memory)
- Network connections
- Response times per endpoint
- Success/failure rates

### **Data Analysis:**
- Response time distributions
- Attack impact timelines  
- Success rate comparisons
- System performance trends

## 🛡️ **Protection Mechanisms**

### **Nginx Level:**
- Connection limits (10 per IP, 1000 per server)
- Rate limiting (60 req/min for protected endpoints)
- Request size limits (10KB max)
- Timeout controls

### **Application Level:**
- Sliding window rate limiting (100 req/sec)
- Thread-safe request tracking
- Graceful degradation (503 responses)
- Comprehensive metrics collection

## 📋 **Project Structure**
```
ddos-sim4/
├── api/                    # Flask API application
│   ├── app.py             # Main application (enhanced)
│   └── requirements.txt   # Updated dependencies
├── attacker/              # Attack tools
│   ├── attacker.py        # Standard multi-threaded attacker
│   ├── async_attacker.py  # High-performance async attacker (new!)
│   └── requirements.txt   # Updated dependencies
├── monitoring_logs/       # Generated monitoring data
├── setup_and_test.sh     # Automated setup script (new!)
├── enhanced_monitor.sh   # Advanced monitoring (new!)
├── simple_analyze.py     # Lightweight analysis tool (new!)
├── analyze_attack.py     # Advanced analysis with charts (new!)
├── analysis_requirements.txt  # Analysis dependencies (new!)
├── IMPROVEMENTS.md       # Detailed improvement guide (new!)
└── docker-compose.yml    # Container orchestration
```

## 🎓 **Educational Scenarios**

### **Beginner Level:**
1. Compare vulnerable vs protected endpoints
2. Observe basic rate limiting effects
3. Monitor system resource usage

### **Intermediate Level:**
1. Tune rate limiting parameters
2. Implement custom protection mechanisms
3. Analyze attack patterns and effectiveness

### **Advanced Level:**
1. Design adaptive rate limiting
2. Implement ML-based attack detection
3. Create comprehensive monitoring dashboards

## 📈 **Performance Metrics**

The system tracks comprehensive metrics including:
- **Request throughput** (requests per second)
- **Response time percentiles** (P50, P95, P99)  
- **Error rates** by endpoint
- **System resource utilization**
- **Network connection counts**
- **Attack effectiveness measures**

## ⚠️ **Important Notes**

- **Educational Use Only**: This tool is designed for learning and testing
- **Controlled Environment**: Use only in isolated/containerized environments
- **Resource Management**: Monitor system resources during attacks
- **Cleanup**: Always run `./stop_attack.sh` to clean up containers

## 🔍 **Troubleshooting**

### **Common Issues:**
1. **Services not starting**: Check Docker daemon and port availability
2. **Attack not effective**: Increase thread count or container instances
3. **Monitoring issues**: Ensure Python dependencies are installed
4. **Analysis errors**: 
   - Use `python3 simple_analyze.py --latest` for basic analysis
   - For advanced charts: install analysis dependencies (see Advanced Monitoring section)
   - Check virtual environment setup if using external packages
5. **Permission errors**: Ensure scripts are executable with `chmod +x script_name.sh`

### **Getting Help:**
- Check logs: `docker compose logs`
- Monitor metrics: `curl http://localhost/metrics`
- View container status: `docker compose ps`