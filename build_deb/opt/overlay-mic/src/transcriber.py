"""
Transcriber module — local speech-to-text using faster-whisper.
Downloads the model automatically on first use.
"""

import logging
import os

logger = logging.getLogger(__name__)

# Auto-detect GPU availability
def _detect_device():
    """Detect if CUDA GPU is available."""
    try:
        import torch
        if torch.cuda.is_available():
            logger.info("🎮 GPU detected: %s", torch.cuda.get_device_name(0))
            return "cuda", "float16"
    except ImportError as e:
        logger.warning("⚠️ GPU detection failed (ImportError): %s", e)
    except Exception as e:
        logger.warning("⚠️ GPU detection failed (Exception): %s", e)
    
    logger.info("💻 Using CPU (install PyTorch with CUDA for GPU acceleration)")
    return "cpu", "int8"

_DEFAULT_DEVICE, _DEFAULT_COMPUTE = _detect_device()

# Default configuration
DEFAULT_MODEL = "medium" if _DEFAULT_DEVICE == "cuda" else "small"  # Better model on GPU
DEFAULT_LANGUAGE = "it"  # Italian
DEFAULT_DEVICE = _DEFAULT_DEVICE
DEFAULT_COMPUTE_TYPE = _DEFAULT_COMPUTE


class Transcriber:
    """Speech-to-text transcriber using faster-whisper (local, offline)."""

    def __init__(
        self,
        model_size: str = DEFAULT_MODEL,
        device: str = DEFAULT_DEVICE,
        compute_type: str = DEFAULT_COMPUTE_TYPE,
        language: str = DEFAULT_LANGUAGE,
    ):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self._model = None

    def load_model(self) -> None:
        """Pre-load the Whisper model (downloads on first use)."""
        if self._model is not None:
            return

        logger.info(
            "🧠 Loading Whisper model '%s' (device=%s, compute=%s)...",
            self.model_size,
            self.device,
            self.compute_type,
        )

        from faster_whisper import WhisperModel

        self._model = WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type,
        )
        logger.info("🧠 Model loaded successfully.")

    def transcribe(self, audio_path: str) -> str:
        """
        Transcribe an audio file to text.

        Args:
            audio_path: Path to a WAV audio file.

        Returns:
            Transcribed text as a string.

        Raises:
            FileNotFoundError: If the audio file doesn't exist.
            RuntimeError: If transcription fails.
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Lazy-load model if not already loaded
        self.load_model()

        logger.info("📝 Transcribing %s...", audio_path)

        try:
            segments, info = self._model.transcribe(
                audio_path,
                language=self.language,
                beam_size=5,
                vad_filter=True,  # Filter out silence
            )

            # Collect all segment texts
            texts = []
            for segment in segments:
                texts.append(segment.text.strip())
                logger.debug("  [%.1fs → %.1fs] %s", segment.start, segment.end, segment.text.strip())

            full_text = " ".join(texts).strip()
            logger.info("📝 Transcription complete: '%s' (lang=%s, prob=%.2f)", 
                        full_text[:80], info.language, info.language_probability)
            return full_text

        except Exception as e:
            logger.error("Transcription failed: %s", e)
            raise RuntimeError(f"Transcription failed: {e}") from e
