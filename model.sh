#!/bin/sh
# Qwen 3.5 4B'yi kurar (ilk seferde yaklasik 3.3 GB indirir), TroyAI yapar ve acar.  Calistirma: sh model.sh
# Sohbetten cikmak icin: /bye
set -e
cd "$(dirname "$0")"

if ! command -v ollama >/dev/null 2>&1; then
    sudo apt-get update || true
    sudo apt-get install -y zstd
    curl -fsSL https://ollama.com/install.sh | sh
fi

if ! ollama list >/dev/null 2>&1; then
    ollama serve > /tmp/ollama.log 2>&1 &
    sleep 5
fi

ollama pull qwen3.5:4b
ollama create troyai -f Modelfile
ollama run troyai --think=false
