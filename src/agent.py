"""
Agent module — smolagents pipeline that orchestrates recording, transcription, and typing.
Defines tools and wires them together via a CodeAgent.
"""

import logging
import os
import threading

from smolagents import CodeAgent, tool

from src.recorder import AudioRecorder
from src.transcriber import Transcriber
from src.typer import type_at_cursor
from src.formatter import TextFormatter
from src.config import get_config

logger = logging.getLogger(__name__)

# ── Shared state ─────────────────────────────────────────────────────────

_recorder = AudioRecorder()
_transcriber = Transcriber()
_formatter = TextFormatter()
_config = get_config()


def preload_model():
    """Pre-load the Whisper model in a background thread."""
    logger.info("Pre-loading Whisper model in background...")
    thread = threading.Thread(target=_transcriber.load_model, daemon=True)
    thread.start()
    return thread


# ── Smolagents Tools ─────────────────────────────────────────────────────

@tool
def record_audio() -> str:
    """
    Start recording audio from the microphone. Returns immediately.
    The recording continues until stop_and_transcribe is called.
    
    Returns:
        A confirmation message that recording has started.
    """
    _recorder.start()
    return "Recording started. Call stop_and_transcribe() when done."


@tool
def stop_and_transcribe() -> str:
    """
    Stop the current recording, transcribe the audio to text using a local
    Whisper model, and return the transcribed text.

    Returns:
        The transcribed text from the recorded audio, or a message if no audio was captured.
    """
    audio_path = _recorder.stop()
    if audio_path is None:
        return "(No audio captured — click and hold for a bit longer)"

    try:
        text = _transcriber.transcribe(audio_path)
        return text if text else "(No speech detected)"
    finally:
        # Clean up temp audio file
        try:
            os.unlink(audio_path)
        except OSError:
            pass


@tool
def write_text_at_cursor(text: str) -> str:
    """
    Type the given text at the current cursor position in the active window.
    Uses xdotool on X11.

    Args:
        text: The text to type at the cursor position.

    Returns:
        A success or failure message.
    """
    success = type_at_cursor(text)
    return f"Text typed successfully: '{text[:50]}...'" if success else "Failed to type text"


# ── Pipeline (direct, no LLM needed) ────────────────────────────────────

def run_pipeline(on_complete=None):
    """
    Run the full voice-to-text pipeline:
      1. Stop recording (already started via overlay)
      2. Transcribe audio
      3. Type at cursor

    This is called directly by the overlay — no LLM inference needed
    since the workflow is deterministic.

    Args:
        on_complete: Optional callback() called when pipeline finishes.
    """

    def _pipeline():
        try:
            # Step 1: Stop recording and get audio path
            audio_path = _recorder.stop()
            if audio_path is None:
                logger.warning("Pipeline: no audio captured, skipping.")
                return

            logger.info("Pipeline: audio saved to %s", audio_path)

            # Step 2: Transcribe
            text = _transcriber.transcribe(audio_path)
            logger.info("Pipeline: transcribed text = '%s'", text[:100] if text else "(empty)")

            # Step 3: Clean up audio file
            try:
                os.unlink(audio_path)
            except OSError:
                pass

            # Step 4: Format text (LLM post-processing)
            if text and _config.current_mode != "raw":
                formatted_text = _formatter.format(text, mode=_config.current_mode)
                if formatted_text and formatted_text != text:
                    logger.info("Pipeline: formatted (%s mode)", _config.current_mode)
                    text = formatted_text

            # Step 5: Type at cursor
            if text:
                type_at_cursor(text)
            else:
                logger.warning("Pipeline: no text to type (empty transcription)")

        except Exception as e:
            logger.error("Pipeline failed: %s", e, exc_info=True)
        finally:
            if on_complete:
                on_complete()

    thread = threading.Thread(target=_pipeline, daemon=True)
    thread.start()
    return thread


def start_recording():
    """Start recording audio (called by overlay on button press)."""
    _recorder.start()


def get_transcriber() -> Transcriber:
    """Get the shared transcriber instance (for pre-loading)."""
    return _transcriber
