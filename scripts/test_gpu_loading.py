import logging
import sys
from faster_whisper import WhisperModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_gpu")

print("1. Testing PyTorch CUDA...")
try:
    import torch
    print(f"   PyTorch: {torch.__version__}")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("   ⚠️ CUDA NOT AVAILABLE in PyTorch")
except ImportError:
    print("   ⚠️ PyTorch not installed")

print("\n2. Testing faster-whisper on GPU...")
try:
    # Try to load tiny model on CUDA
    model = WhisperModel("tiny", device="cuda", compute_type="float16")
    print("   ✅ SUCCESS: faster-whisper loaded on CUDA!")
except Exception as e:
    print(f"   ❌ FAILED: {e}")
    print("\n   Trying CPU fallback...")
    try:
        model = WhisperModel("tiny", device="cpu", compute_type="int8")
        print("   ✅ SUCCESS: faster-whisper loaded on CPU")
    except Exception as e_cpu:
        print(f"   ❌ FAILED on CPU too: {e_cpu}")
