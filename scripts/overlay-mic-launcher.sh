#!/usr/bin/env bash
# Script di avvio per overlay-mic
# Assicura che venga usato il virtual environment corretto con il supporto CUDA

# Percorso assoluto alla directory del progetto
PROJECT_DIR="/home/resla/Work/cashflowbrothers/angente-ai-"
VENV_ACTIVATE="$PROJECT_DIR/.venv/bin/activate"

# Controlla se il venv esiste
if [ ! -f "$VENV_ACTIVATE" ]; then
    echo "❌ Errore: Virtual environment non trovato in $PROJECT_DIR/.venv"
    echo "   Esegui prima l'installazione delle dipendenze."
    exit 1
fi

# Attiva il venv
source "$VENV_ACTIVATE"

# Avvia l'applicazione
python3 -m src.main "$@"
