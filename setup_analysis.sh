#!/bin/bash

# Analysis environment setup script
# This script creates a virtual environment for analysis tools

echo "🔬 Setting up DDoS Analysis Environment"
echo "======================================"

# Check if python3-venv is available
if ! /bin/python3 -m venv --help >/dev/null 2>&1; then
    echo "📦 Installing python3-venv..."
    sudo apt update
    sudo apt install -y python3-venv python3-full
fi

# Create virtual environment
VENV_DIR="analysis_env"

if [ -d "$VENV_DIR" ]; then
    echo "🔄 Virtual environment already exists. Updating..."
    rm -rf "$VENV_DIR"
fi

echo "🏗️  Creating virtual environment..."
/bin/python3 -m venv "$VENV_DIR"

# Activate and install packages
echo "📦 Installing analysis packages..."
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r analysis_requirements.txt

echo "✅ Analysis environment setup complete!"
echo ""
echo "📋 Usage:"
echo "   1. Activate environment: source analysis_env/bin/activate"
echo "   2. Run analysis: python3 analyze_attack.py --latest"
echo "   3. Deactivate when done: deactivate"
echo ""
echo "💡 Or run analysis directly:"
echo "   analysis_env/bin/python3 analyze_attack.py --latest"
