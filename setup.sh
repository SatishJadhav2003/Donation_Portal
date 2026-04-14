#!/bin/bash

# Charity Platform - Quick Start Script for macOS/Linux

echo "🚀 Starting Charity Platform Setup..."
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
cd API
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Display instructions
echo "================================================"
echo "           ✓ Setup Complete!"
echo "================================================"
echo ""
echo "To run the application:"
echo ""
echo "1️⃣  Start the Backend Server:"
echo "    cd Donation_Portal/API"
echo "    python app.py"
echo ""
echo "2️⃣  In a new terminal, start the Frontend Server:"
echo "    cd Donation_Portal/UI"
echo "    python -m http.server 8000"
echo ""
echo "3️⃣  Open your browser:"
echo "    http://localhost:8000"
echo ""
echo "================================================"
echo "          🎉 Happy Donating!"
echo "================================================"
