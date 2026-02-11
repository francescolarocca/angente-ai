# 🪟 Angente AI - Windows Setup Guide

Questa è la versione cross-platform di Angente AI, ottimizzata per funzionare su **Windows**.

## 🚀 Istruzioni per Windows

### 1. Prerequisiti
- **Python 3.10+**: Scaricalo da [python.org](https://www.python.org/).
- **Microfono**: Assicurati che sia il dispositivo predefinito.
- **NVIDIA GPU (Opzionale)**: Se hai una GPU (es. RTX 3060 Ti), la trascrizione sarà istantanea.

### 2. Installazione
Apri **PowerShell** nella cartella del progetto:

```powershell
# Crea ambiente virtuale
python -m venv .venv

# Attiva ambiente
.\.venv\Scripts\Activate.ps1

# Installa dipendenze base
pip install -e .

# [Opzionale] Supporto GPU (per RTX 3060 Ti)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 3. Avvio
```powershell
python -m src.main
```

## 🛠️ Cosa cambia rispetto alla versione Linux?

- **Pynput**: Invece di `xdotool`, usiamo `pynput` per scrivere il testo. Funziona su Windows senza installare pacchetti di sistema extra.
- **GTK3 su Windows**: Se non vedi l'overlay, segui [queste istruzioni](https://www.gtk.org/docs/installations/windows/) per installare le runtime GTK o usa MSYS2.

## 🖱️ Controlli
- **Click Sinistro**: Registra (min 0.5s).
- **Click Destro + Trascina**: Sposta l'overlay.
- **Transcribe**: Testo apparirà automaticamente dove sta lampeggiando il cursore.
