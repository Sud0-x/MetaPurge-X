#!/usr/bin/env bash
set -euo pipefail

echo "🚀 Installing MetaPurge-X..."

# Check if build exists
if [[ ! -f "dist/metapurge" ]]; then
    echo "❌ Build not found. Run 'make build' first."
    exit 1
fi

# Create installation directory
INSTALL_DIR="/usr/local/bin"
if [[ -w "$INSTALL_DIR" ]]; then
    echo "📁 Installing to $INSTALL_DIR"
    cp dist/metapurge "$INSTALL_DIR/"
    chmod +x "$INSTALL_DIR/metapurge"
    echo "✅ MetaPurge-X installed successfully!"
    echo "   You can now run: metapurge --help"
else
    echo "🔐 Need sudo privileges to install to $INSTALL_DIR"
    echo "   Run: sudo ./install.sh"
    echo "   Or copy manually: sudo cp dist/metapurge /usr/local/bin/"
fi

# Check for external dependencies
echo ""
echo "🔍 Checking external dependencies:"
if command -v ffmpeg >/dev/null 2>&1; then
    echo "✅ ffmpeg: $(command -v ffmpeg)"
else
    echo "⚠️  ffmpeg not found - install for media file support"
    echo "   apt install ffmpeg"
fi

if command -v exiftool >/dev/null 2>&1; then
    echo "✅ exiftool: $(command -v exiftool)"
else
    echo "⚠️  exiftool not found - install for better metadata extraction"
    echo "   apt install libimage-exiftool-perl"
fi

echo ""
echo "🎉 Installation complete!"