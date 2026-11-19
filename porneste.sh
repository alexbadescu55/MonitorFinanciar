#!/bin/bash

# Pornește aplicația Monitor Financiar.
# La prima rulare creează mediul virtual și instalează bibliotecile necesare.

cd "$(dirname "$0")"

if [ ! -d .venv ]; then
    virtualenv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
else
    source .venv/bin/activate
fi

python3 main.py
