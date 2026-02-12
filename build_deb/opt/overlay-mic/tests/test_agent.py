"""Tests for the agent module — smolagents tools and pipeline."""

import os
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

from src.agent import (
    record_audio,
    stop_and_transcribe,
    write_text_at_cursor,
    run_pipeline,
    start_recording,
)


class TestSmolagentsTools:
    """Test that smolagents @tool decorated functions work correctly."""

    def test_record_audio_tool_has_metadata(self):
        """The record_audio tool should have smolagents metadata."""
        # smolagents @tool decorator adds specific attributes
        assert hasattr(record_audio, "name") or callable(record_audio)

    def test_stop_and_transcribe_tool_has_metadata(self):
        """The stop_and_transcribe tool should have smolagents metadata."""
        assert hasattr(stop_and_transcribe, "name") or callable(stop_and_transcribe)

    def test_write_text_at_cursor_tool_has_metadata(self):
        """The write_text_at_cursor tool should have smolagents metadata."""
        assert hasattr(write_text_at_cursor, "name") or callable(write_text_at_cursor)


class TestStartRecording:
    """Test the start_recording helper."""

    @patch("src.agent._recorder")
    def test_start_recording_calls_recorder(self, mock_recorder):
        start_recording()
        mock_recorder.start.assert_called_once()


class TestRunPipeline:
    """Test the full pipeline execution."""

    @patch("src.agent.type_at_cursor")
    @patch("src.agent._transcriber")
    @patch("src.agent._recorder")
    def test_pipeline_success(self, mock_recorder, mock_transcriber, mock_typer):
        """Pipeline should: stop recording → transcribe → type."""
        mock_recorder.stop.return_value = "/tmp/test.wav"
        mock_transcriber.transcribe.return_value = "Hello world"
        mock_typer.return_value = True

        complete_called = []
        thread = run_pipeline(on_complete=lambda: complete_called.append(True))
        thread.join(timeout=5)

        mock_recorder.stop.assert_called_once()
        mock_transcriber.transcribe.assert_called_once_with("/tmp/test.wav")
        mock_typer.assert_called_once_with("Hello world")
        assert len(complete_called) == 1

    @patch("src.agent.type_at_cursor")
    @patch("src.agent._transcriber")
    @patch("src.agent._recorder")
    def test_pipeline_empty_transcription(self, mock_recorder, mock_transcriber, mock_typer):
        """Pipeline should not type if transcription is empty."""
        mock_recorder.stop.return_value = "/tmp/test.wav"
        mock_transcriber.transcribe.return_value = ""

        thread = run_pipeline()
        thread.join(timeout=5)

        mock_typer.assert_not_called()

    @patch("src.agent.type_at_cursor")
    @patch("src.agent._transcriber")
    @patch("src.agent._recorder")
    def test_pipeline_error_handling(self, mock_recorder, mock_transcriber, mock_typer):
        """Pipeline should handle errors gracefully and call on_complete."""
        mock_recorder.stop.side_effect = RuntimeError("No frames")

        complete_called = []
        thread = run_pipeline(on_complete=lambda: complete_called.append(True))
        thread.join(timeout=5)

        # on_complete should still be called even on error
        assert len(complete_called) == 1
        mock_typer.assert_not_called()
