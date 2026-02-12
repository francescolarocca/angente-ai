# LLM Post-Processing Feature

## Overview
Overlay-mic ora supporta la **formattazione intelligente** del testo trascritto usando un LLM locale (Llama via Ollama).

## Modalità Disponibili

| Modalità | Descrizione |
|----------|-------------|
| `raw` | Nessuna elaborazione (trascrizione originale) |
| `smart` | Auto-correzione + punteggiatura intelligente |
| `email` | Formatta come email formale italiana |
| `code-comment` | Genera commenti codice (docstring Python) |
| `prompt` | Ottimizza per uso come prompt LLM |

## Setup Rapido

### 1. Installa Ollama
```bash
bash scripts/setup_ollama.sh
```

Questo installerà Ollama e scaricherà il modello `llama3.1:8b` (~4.7GB).

### 2. Testa il Formatter
```bash
python scripts/test_formatter.py
```

### 3. Usa l'App
```bash
./run.sh
```

La modalità di default è `smart`. Il testo verrà automaticamente corretto e formattato prima di essere scritto al cursore.

## Configurazione

Il file di configurazione si trova in: `~/.config/overlay-mic/config.json`

```json
{
  "llm_provider": "ollama",
  "ollama_model": "llama3.1:8b",
  "ollama_base_url": "http://localhost:11434",
  "default_mode": "smart",
  "timeout_seconds": 5
}
```

### Cambiare Modalità

Modifica `default_mode` nel config file:
```bash
nano ~/.config/overlay-mic/config.json
```

Oppure usa Python:
```python
from src.config import get_config
config = get_config()
config.current_mode = "email"  # o "code-comment", "prompt", "raw"
```

## Performance

- **Whisper (GPU)**: ~2-3s per 10s di audio
- **Llama 3.1 (8B)**: ~1-2s per formattazione
- **Totale**: ~3-5s end-to-end

## Troubleshooting

### Ollama non si connette
```bash
# Verifica che Ollama sia in esecuzione
pgrep ollama

# Se non è attivo, avvialo
ollama serve
```

### Modello non trovato
```bash
# Scarica il modello
ollama pull llama3.1:8b
```

### Timeout
Se la formattazione è troppo lenta, aumenta il timeout nel config:
```json
{
  "timeout_seconds": 10
}
```

## Modelli Alternativi

Puoi usare modelli più piccoli/veloci:
```bash
# Più veloce ma meno accurato
ollama pull llama3.1:3b

# Poi aggiorna il config
nano ~/.config/overlay-mic/config.json
# Cambia "ollama_model": "llama3.1:3b"
```

## Disabilitare LLM

Imposta la modalità su `raw`:
```json
{
  "default_mode": "raw"
}
```
