# 🚀 GPU Acceleration Setup (RTX 3060 Ti)

## Quick Setup

Hai già i driver NVIDIA installati! Devi solo installare PyTorch con supporto CUDA:

```bash
# Esegui questo script dalla root del progetto
bash scripts/setup_gpu.sh
```

Questo installerà PyTorch con CUDA 12.1 (~2GB di download).

## Cosa Cambia

Dopo l'installazione, l'app **rileverà automaticamente** la GPU e:

- ✅ Userà il modello **`medium`** invece di `small` (migliore qualità)
- ✅ Trascrizione **5-10x più veloce** (quasi istantanea!)
- ✅ Compute type `float16` invece di `int8` (migliore accuratezza)

## Verifica

Dopo aver eseguito lo script, riavvia l'app:

```bash
python3 -m src.main
```

Nei log vedrai:
```
🎮 GPU detected: NVIDIA GeForce RTX 3060 Ti
🧠 Loading Whisper model 'medium' (device=cuda, compute=float16)...
```

## Personalizzazione Manuale

Se vuoi usare il modello `large-v3` (massima qualità), modifica `src/transcriber.py`:

```python
DEFAULT_MODEL = "large-v3"  # ~3GB, qualità massima
```

## Rollback a CPU

Se preferisci tornare alla CPU, modifica `src/transcriber.py`:

```python
DEFAULT_DEVICE = "cpu"
DEFAULT_COMPUTE_TYPE = "int8"
DEFAULT_MODEL = "small"
```

## Note

- La prima volta che usi un nuovo modello, verrà scaricato automaticamente
- `medium` su GPU è più veloce di `small` su CPU!
- La tua 3060 Ti ha 8GB VRAM, sufficiente anche per `large-v3`
