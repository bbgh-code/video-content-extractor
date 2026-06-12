#!/usr/bin/env bash
# ==============================================
#  Video Content Extractor — Linux/macOS Installer
# ==============================================

set -e

echo ""
echo "=========================================="
echo " Video Content Extractor v1.0 - Installer"
echo "=========================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: python3 not found. Install Python >= 3.10 first."
    exit 1
fi

echo "[1/3] Installing from current directory..."
pip install . 2>&1

echo ""
echo "[2/3] Verifying installation..."
if command -v video-extract &> /dev/null; then
    echo "  video-extract command: OK"
else
    echo "  WARNING: video-extract not in PATH. Restart your shell."
fi

echo ""
echo "[3/3] Pre-downloading Whisper model (small, ~500MB)..."
python3 -c "import whisper; whisper.load_model('small'); print('Model ready.')" 2>&1

echo ""
echo "=========================================="
echo " Installation complete!"
echo "=========================================="
echo ""
echo "Usage:"
echo "  video-extract \"https://www.douyin.com/video/xxx\""
echo "  video-extract ./my_video.mp4"
echo "  vext \"URL\" -l en"
echo ""
