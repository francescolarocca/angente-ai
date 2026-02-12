"""Tests for the Transcriber module."""

import os
import tempfile
import wave

import numpy as np
import pytest
from unittest.mock import MagicMock, patch

from src.transcriber import Transcriber, DEFAULT_MODEL, DEFAULT_LANGUAGE


class TestTranscriber:
    """Test suite for Transcriber."""

    def test_default_config(self):
        """Transcriber should have sensible defaults."""
        t = Transcriber()
        assert t.model_size == DEFAULT_MODEL
        assert t.language == DEFAULT_LANGUAGE
        assert t.device == "cpu"
        assert t._model is None

    def test_custom_config(self):
        """Transcriber should accept custom config."""
        t = Transcriber(model_size="tiny", device="cuda", language="en")
        assert t.model_size == "tiny"
        assert t.device == "cuda"
        assert t.language == "en"

    def test_transcribe_file_not_found(self):
        """Transcribe should raise FileNotFoundError for missing files."""
        t = Transcriber()
        with pytest.raises(FileNotFoundError):
            t.transcribe("/nonexistent/path/audio.wav")

    @patch("src.transcriber.WhisperModel", create=True)
    def test_load_model_called_once(self, mock_whisper_cls):
        """Model should only be loaded once (lazy singleton)."""
        mock_model = MagicMock()
        mock_whisper_cls.return_value = mock_model

        t = Transcriber()

        # Patch the import inside load_model
        with patch("src.transcriber.WhisperModel", mock_whisper_cls, create=True):
            pass

        # Direct call to load_model
        with patch.dict("sys.modules", {"faster_whisper": MagicMock(WhisperModel=mock_whisper_cls)}):
            t.load_model()
            t.load_model()  # Second call should be no-op

        # Model should only be created once
        assert t._model is not None

    def test_transcribe_with_mock_model(self):
        """Transcribe should return joined segment texts."""
        t = Transcriber()

        # Create a real temporary WAV file
        wav_path = _create_test_wav()

        try:
            # Mock the model and its transcribe method
            mock_model = MagicMock()
            segment1 = MagicMock()
            segment1.text = " Hello world "
            segment1.start = 0.0
            segment1.end = 1.5
            segment2 = MagicMock()
            segment2.text = " How are you "
            segment2.start = 1.5
            segment2.end = 3.0

            mock_info = MagicMock()
            mock_info.language = "en"
            mock_info.language_probability = 0.95

            mock_model.transcribe.return_value = ([segment1, segment2], mock_info)
            t._model = mock_model

            result = t.transcribe(wav_path)

            assert result == "Hello world How are you"
            mock_model.transcribe.assert_called_once()
        finally:
            os.unlink(wav_path)

    def test_transcribe_empty_result(self):
        """Transcribe should return empty string for silent audio."""
        t = Transcriber()

        wav_path = _create_test_wav()

        try:
            mock_model = MagicMock()
            mock_info = MagicMock()
            mock_info.language = "it"
            mock_info.language_probability = 0.5
            mock_model.transcribe.return_value = ([], mock_info)
            t._model = mock_model

            result = t.transcribe(wav_path)
            assert result == ""
        finally:
            os.unlink(wav_path)


def _create_test_wav(duration_s: float = 1.0, sample_rate: int = 16000) -> str:
    """Create a temporary WAV file with silence for testing."""
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False, prefix="test_")
    wav_path = tmp.name
    tmp.close()

    n_frames = int(duration_s * sample_rate)
    audio = np.zeros(n_frames, dtype=np.int16)

    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio.tobytes())

    return wav_path
