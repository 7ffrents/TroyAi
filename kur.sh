#!/bin/bash
# TroyAI kurulum: sanal ortam açar ve PyTorch'un işlemci (CPU) sürümünü kurar.
# Ekran kartı gerekmez. Bir kere çalıştırman yeterli.
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "📦 Sanal ortam (.venv) açılıyor..."
  python3 -m venv .venv || {
    echo "❌ Sanal ortam açılamadı. Şunu çalıştırıp tekrar dene:"
    echo "   sudo apt install -y python3-venv"
    exit 1
  }
fi

echo "🧠 PyTorch (CPU sürümü) kuruluyor, birkaç dakika sürebilir..."
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu

echo ""
echo "✅ Kurulum tamam! Eğitmek için:  .venv/bin/python3 egit.py"
