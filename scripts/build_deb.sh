#!/bin/bash
# Script to build .deb package
set -e

VERSION="0.1.0"
PKG_NAME="overlay-mic"
BUILD_DIR="build_deb"
DEB_NAME="${PKG_NAME}_${VERSION}_all.deb"

echo "📦 Building $DEB_NAME..."

# Cleanup previous build
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR/DEBIAN"
mkdir -p "$BUILD_DIR/usr/bin"
mkdir -p "$BUILD_DIR/opt/$PKG_NAME"

# Copy package metadata
cp packaging/DEBIAN/control "$BUILD_DIR/DEBIAN/"
cp packaging/DEBIAN/postinst "$BUILD_DIR/DEBIAN/"
chmod 755 "$BUILD_DIR/DEBIAN/postinst"

# Copy wrapper script
cp packaging/usr/bin/overlay-mic "$BUILD_DIR/usr/bin/"
chmod 755 "$BUILD_DIR/usr/bin/overlay-mic"

# Copy application source code (excluding venv, git, packaging)
rsync -av --exclude '.venv' \
          --exclude '.git' \
          --exclude 'packaging' \
          --exclude 'scripts' \
          --exclude '__pycache__' \
          . "$BUILD_DIR/opt/$PKG_NAME/"

# Build the package
dpkg-deb --build "$BUILD_DIR" "$DEB_NAME"

echo "🎉 Package built successfully: $DEB_NAME"
echo "👉 Install with: sudo apt install ./$DEB_NAME"
