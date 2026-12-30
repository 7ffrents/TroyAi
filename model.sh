#!/bin/sh
# Qwen 3.5 4B'yi kurar (ilk seferde yaklasik 3.3 GB indirir) ve acar.  Calistirma: sh model.sh
# Sohbetten cikmak icin: /bye
set -e

if ! command -v ollama >/dev/null 2>&1; then
    sudo apt-get update || true
    sudo apt-get install -y zstd
    curl -fsSL https://ollama.com/install.sh | sh
fi

if ! ollama list >/dev/null 2>&1; then
    ollama serve > /tmp/ollama.log 2>&1 &
    sleep 5
fi

ollama run qwen3.5:4b --think=false
