#!/bin/bash

# Pornește aplicația Monitor Financiar.
# La prima rulare creează mediul virtual și instalează bibliotecile necesare.
# Pe Ubuntu, dacă biblioteca Tkinter lipsește, o instalează cu apt-get.
# Cu opțiunea -c (./porneste.sh -c) doar șterge fișierele temporare ale aplicației,
# fără să o pornească.

cd "$(dirname "$0")"

if [ "$1" = "-c" ]; then
    rm -rf date/istoric date/jurnal.txt
    rm -rf aplicatie_financiara/__pycache__ aplicatie_financiara/*/__pycache__
    echo "Fișierele temporare ale aplicației au fost șterse."
    # Scriptul se oprește aici, fără să pornească aplicația
    exit
fi

if [ ! -d .venv ]; then
    virtualenv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
else
    source .venv/bin/activate
fi

if ! python3 -c "import tkinter" 2> /dev/null; then
    echo "Biblioteca Tkinter lipsește și va fi instalată (se cere parola de administrator)."
    sudo apt-get update
    sudo apt-get install -y python3-tk
fi

python3 main.py
