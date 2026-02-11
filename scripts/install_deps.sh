#!/usr/bin/env bash
# Install system dependencies for angente-ai (Ubuntu/Debian)
set -e

echo "📦 Installing system dependencies..."

sudo apt update
sudo apt install -y \
    xdotool \
    libgirepository1.0-dev \
    gir1.2-gtk-3.0 \
    portaudio19-dev \
    python3-gi \
    python3-gi-cairo \
    gir1.2-gdk-3.0 \
    libcairo2-dev \
    pkg-config

echo "✅ System dependencies installed."
echo ""
echo "Now install Python dependencies:"
echo "  pip install -e ."
