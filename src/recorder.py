"""
Audio recorder module — captures microphone input and saves to WAV file.
Uses sounddevice for cross-platform audio capture.
"""

import logging
import tempfile
import threading
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd

logger = logging.getLogger(__name__)

# Recording parameters
SAMPLE_RATE = 16000  # 16kHz — optimal for Whisper models
CHANNELS = 1         # Mono
DTYPE = "int16"


class AudioRecorder:
    """Thread-safe audio recorder that captures microphone input to WAV files."""

    def __init__(self, sample_rate: int = SAMPLE_RATE, channels: int = CHANNELS):
        self.sample_rate = sample_rate
        self.channels = channels
        self._frames: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._recording = False
        self._lock = threading.Lock()

    @property
    def is_recording(self) -> bool:
        return self._recording

    def start(self) -> None:
        """Start recording audio from the default microphone."""
        with self._lock:
            if self._recording:
                logger.warning("Already recording, ignoring start()")
                return

            self._frames = []
            self._recording = True

            self._stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=DTYPE,
                callback=self._audio_callback,
            )
            self._stream.start()
            logger.info("🎤 Recording started (rate=%d, channels=%d)", self.sample_rate, self.channels)

    def stop(self) -> str | None:
        """
        Stop recording and save audio to a temporary WAV file.

        Returns:
            Path to the saved WAV file, or None if no audio was captured.

        Raises:
            RuntimeError: If not currently recording.
        """
        with self._lock:
            if not self._recording:
                raise RuntimeError("Not currently recording")

            self._recording = False

            if self._stream is not None:
                self._stream.stop()
                self._stream.close()
                self._stream = None

            if not self._frames:
                logger.warning("🎤 Recording stopped but no audio frames were captured.")
                return None

            audio_data = np.concatenate(self._frames, axis=0)
            wav_path = self._save_wav(audio_data)
            logger.info("🎤 Recording stopped. Saved to %s (%d frames, %.2fs)", 
                        wav_path, len(audio_data), len(audio_data) / self.sample_rate)
            return wav_path

    def _audio_callback(self, indata: np.ndarray, frames: int, time_info, status) -> None:
        """Callback invoked by sounddevice for each audio block."""
        if status:
            logger.warning("Audio stream status: %s", status)
        if self._recording:
            self._frames.append(indata.copy())

    def _save_wav(self, audio_data: np.ndarray) -> str:
        """Save numpy audio array to a temporary WAV file."""
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False, prefix="angente_")
        wav_path = tmp.name
        tmp.close()

        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)  # 16-bit = 2 bytes
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_data.tobytes())

        return wav_path
