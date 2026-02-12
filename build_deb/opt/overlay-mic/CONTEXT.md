# Angente AI - Context per Iterazioni

## 🎯 Obiettivo
Voice overlay agent Linux: registra voce → trascrivi localmente → scrivi al cursore.

## 🏗️ Architettura

### Stack Tecnologico
- **AI Agent**: smolagents (HuggingFace) - orchestrazione pipeline
- **STT**: faster-whisper (Whisper + CTranslate2) - trascrizione locale
- **UI**: GTK3 - overlay trasparente always-on-top
- **Audio**: sounddevice - registrazione microfono
- **Typing**: xdotool - scrittura al cursore (X11 only)
- **GPU**: PyTorch + CUDA 12.1 (RTX 3060 Ti)

### Moduli Core (`src/`)
```
recorder.py      → AudioRecorder: registra audio → WAV temporaneo
transcriber.py   → Transcriber: WAV → testo (auto-detect GPU)
typer.py         → type_at_cursor(): xdotool wrapper
overlay.py       → OverlayWindow: GTK UI + eventi mouse
agent.py         → Pipeline: recorder → transcriber → typer
main.py          → Entry point + GTK main loop
```

## 🔑 Decisioni Chiave

### 1. Focus Management
**Problema**: Overlay rubava focus, xdotool scriveva nell'overlay stesso.
**Soluzione**: `set_accept_focus(False)` in `_setup_window()` - overlay mai prende focus.

### 2. Dragging
**Problema**: Bottone occupa tutta la finestra, impossibile trascinare.
**Soluzione**: Tasto destro = drag, tasto sinistro = registrazione.

### 3. Click Accidentali
**Problema**: Click rapidi causavano "No audio frames captured".
**Soluzione**: `MIN_RECORD_DURATION = 0.5s` - ignora stop se < 0.5s.

### 4. GPU Auto-Detection
**Problema**: Configurazione manuale CPU/GPU.
**Soluzione**: `_detect_device()` in transcriber.py - auto-switch modello e compute type.

### 5. Virtual Environment
**Problema**: Ubuntu "externally-managed-environment".
**Soluzione**: Venv con `python3.12-venv`, PyGObject dal sistema (non pip).

## ⚙️ Configurazione Attuale

### GPU (RTX 3060 Ti)
```python
DEFAULT_MODEL = "medium"           # ~1.5GB, ottima qualità
DEFAULT_DEVICE = "cuda"            # Auto-detected
DEFAULT_COMPUTE_TYPE = "float16"   # GPU precision
```

### CPU Fallback
```python
DEFAULT_MODEL = "small"            # ~500MB, buona qualità
DEFAULT_DEVICE = "cpu"
DEFAULT_COMPUTE_TYPE = "int8"      # CPU efficient
```

### Audio
```python
SAMPLE_RATE = 16000  # 16kHz - ottimale per Whisper
CHANNELS = 1         # Mono
```

### UI
```python
BUTTON_SIZE = 64
MIN_RECORD_DURATION = 0.5  # Previene click accidentali
FOCUS_DELAY_SECONDS = 1.0  # Delay prima di type_at_cursor
```

## 🚀 Setup Rapido

```bash
# 1. Dipendenze sistema
bash scripts/install_deps.sh

# 2. Virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Dipendenze Python (senza PyGObject - usa sistema)
pip install smolagents faster-whisper sounddevice pycairo

# 4. GPU (opzionale ma consigliato)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 5. Run
python3 -m src.main
```

## 🐛 Bug Risolti

1. **TypeError in overlay cleanup** → `_pulse_timer = None` in `__init__`
2. **No audio frames** → `stop()` ritorna `None` invece di raise
3. **Focus stealing** → `set_accept_focus(False)` permanente
4. **Drag non funziona** → Right-click invece di area-based detection
5. **PyGObject build fail** → Usa sistema invece di pip install

## 📊 Performance

| Configurazione | Modello | Tempo (10s audio) | Qualità |
|----------------|---------|-------------------|---------|
| RTX 3060 Ti    | medium  | ~2-3s            | ⭐⭐⭐⭐⭐ |
| RTX 3060 Ti    | large-v3| ~4-5s            | ⭐⭐⭐⭐⭐ |
| CPU (fallback) | small   | ~3-5s            | ⭐⭐⭐⭐   |

## 🔄 Workflow Utente

1. **Click sinistro** → `STATE_IDLE` → `STATE_RECORDING`
2. **Parla** (min 0.5s)
3. **Click sinistro** → `STATE_PROCESSING`
4. **Pipeline automatica**:
   - `recorder.stop()` → WAV file
   - `transcriber.transcribe()` → testo
   - `type_at_cursor()` → scrive (dopo 1s delay)
5. **Ritorna** → `STATE_IDLE`

## 🎨 Stati UI

```python
STATE_IDLE       # Grigio scuro, pronto
STATE_RECORDING  # Rosso pulsante + animazione
STATE_PROCESSING # Arancione, "..." text
```

## 📝 Note Importanti

- **X11 only**: xdotool non funziona su Wayland (serve wtype/ydotool)
- **PyGObject**: Usa versione sistema, non installare via pip
- **GPU memory**: 8GB VRAM sufficiente anche per large-v3
- **smolagents**: Attualmente non usato per LLM (pipeline diretta), ma pronto per estensioni future
- **Thread safety**: `recorder._lock` protegge stato registrazione

## 🔮 Estensioni Future

- [ ] Scorciatoie tastiera globali (es. Ctrl+Shift+R)
- [ ] Supporto Wayland (wtype/ydotool)
- [ ] UI configurazione (modello, lingua, hotkey)
- [ ] Export trascrizioni → file/clipboard
- [ ] Multi-lingua con auto-detect
- [ ] Integrazione smolagents per comandi vocali intelligenti
