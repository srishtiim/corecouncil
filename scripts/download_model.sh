#!/bin/bash
MODEL_DIR="models"
mkdir -p $MODEL_DIR

# Model: Llama-3.2-3B-Instruct GGUF (Small, efficient)
# URL: https://huggingface.co/hugging-quants/Llama-3.2-3B-Instruct-Q4_K_M-GGUF/resolve/main/llama-3.2-3b-instruct-q4_k_m.gguf

MODEL_Url="https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf"
MODEL_NAME="mistral-7b-instruct-v0.2.Q4_K_M.gguf"

if [ -f "$MODEL_DIR/$MODEL_NAME" ]; then
    echo "Model $MODEL_NAME already exists in $MODEL_DIR."
else
    echo "Downloading $MODEL_NAME..."
    # Check if wget exists, else use curl
    if command -v wget &> /dev/null; then
        wget -O "$MODEL_DIR/$MODEL_NAME" "$MODEL_Url"
    else
        curl -L -o "$MODEL_DIR/$MODEL_NAME" "$MODEL_Url"
    fi
    echo "Download complete."
fi
