#!/usr/bin/env bash
# Avvia Angente AI assicurandosi che il virtual environment sia attivo

# Ottieni la directory dello script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$DIR"

# Controlla se .venv esiste
if [ -d "$PROJECT_ROOT/.venv" ]; then
    echo "🔌 Activating virtual environment..."
    source "$PROJECT_ROOT/.venv/bin/activate"
else
    echo "⚠️  Virtual environment not found! Running with system python..."
fi

# Avvia l'app
echo "🚀 Starting Angente AI..."
python3 -m src.main
