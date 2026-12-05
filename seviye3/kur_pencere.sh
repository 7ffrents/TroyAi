#!/bin/bash
# TroyAI kurulum: sanal ortam + PyTorch (CPU) + tokenizers. Bir kere çalıştır.
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv || { echo "Sanal ortam açılamadı. Şunu çalıştırıp tekrar dene: sudo apt install -y python3-venv"; exit 1; }
fi
echo "PyTorch (CPU) kuruluyor, birkaç dakika sürebilir..."
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install tokenizers numpy
if ! .venv/bin/python3 -c "import tkinter" 2>/dev/null; then
  echo ""
  echo "Pencere için tkinter eksik. Şunu çalıştır: sudo apt install -y python3-tk"
  exit 1
fi
echo ""
echo "Kurulum tamam! Başlatmak için:  .venv/bin/python3 TroyAI.py"
