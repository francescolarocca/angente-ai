"""Tests for the AudioRecorder module."""

import os
import tempfile
import wave
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from src.recorder import AudioRecorder, SAMPLE_RATE, CHANNELS


class TestAudioRecorder:
    """Test suite for AudioRecorder."""

    def test_initial_state(self):
        """Recorder should not be recording initially."""
        recorder = AudioRecorder()
        assert recorder.is_recording is False

    def test_start_sets_recording_flag(self):
        """Starting recording should set is_recording to True."""
        recorder = AudioRecorder()
        with patch("src.recorder.sd.InputStream") as mock_stream_cls:
            mock_stream = MagicMock()
            mock_stream_cls.return_value = mock_stream
            recorder.start()
            assert recorder.is_recording is True
            # Cleanup
            recorder._recording = False
            mock_stream.stop.return_value = None
            mock_stream.close.return_value = None

    def test_start_twice_ignores_second_call(self):
        """Calling start() twice should not crash or restart."""
        recorder = AudioRecorder()
        with patch("src.recorder.sd.InputStream") as mock_stream_cls:
            mock_stream = MagicMock()
            mock_stream_cls.return_value = mock_stream
            recorder.start()
            recorder.start()  # Should log warning but not crash
            assert mock_stream_cls.call_count == 1  # Only one stream created

    def test_stop_without_start_raises(self):
        """Stopping without starting should raise RuntimeError."""
        recorder = AudioRecorder()
        with pytest.raises(RuntimeError, match="Not currently recording"):
            recorder.stop()

    def test_stop_with_no_frames_raises(self):
        """Stopping with no captured frames should raise RuntimeError."""
        recorder = AudioRecorder()
        with patch("src.recorder.sd.InputStream") as mock_stream_cls:
            mock_stream = MagicMock()
            mock_stream_cls.return_value = mock_stream
            recorder.start()
            # No frames added — simulate immediate stop
            with pytest.raises(RuntimeError, match="No audio frames captured"):
                recorder.stop()

    def test_record_and_save_wav(self):
        """Full record cycle should produce a valid WAV file."""
        recorder = AudioRecorder()

        with patch("src.recorder.sd.InputStream") as mock_stream_cls:
            mock_stream = MagicMock()
            mock_stream_cls.return_value = mock_stream
            recorder.start()

            # Simulate audio frames
            fake_audio = np.random.randint(-1000, 1000, (SAMPLE_RATE, 1), dtype=np.int16)
            recorder._frames.append(fake_audio)

            wav_path = recorder.stop()

            try:
                # Verify WAV file
                assert os.path.exists(wav_path)
                with wave.open(wav_path, "rb") as wf:
                    assert wf.getnchannels() == CHANNELS
                    assert wf.getframerate() == SAMPLE_RATE
                    assert wf.getsampwidth() == 2
                    assert wf.getnframes() == SAMPLE_RATE  # 1 second of audio
            finally:
                os.unlink(wav_path)

    def test_audio_callback_appends_frames(self):
        """The audio callback should append frame copies."""
        recorder = AudioRecorder()
        recorder._recording = True

        frame = np.zeros((512, 1), dtype=np.int16)
        recorder._audio_callback(frame, 512, None, None)

        assert len(recorder._frames) == 1
        assert recorder._frames[0].shape == (512, 1)

    def test_audio_callback_ignores_when_not_recording(self):
        """The audio callback should not append frames when not recording."""
        recorder = AudioRecorder()
        recorder._recording = False

        frame = np.zeros((512, 1), dtype=np.int16)
        recorder._audio_callback(frame, 512, None, None)

        assert len(recorder._frames) == 0
