"""
Main entry point — launches the voice overlay agent.
"""

import logging
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

from src.agent import preload_model, run_pipeline, start_recording
from src.overlay import OverlayWindow

# ── Logging setup ────────────────────────────────────────────────────────

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_DATE_FORMAT = "%H:%M:%S"


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format=LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
    # Quieten noisy libraries
    logging.getLogger("faster_whisper").setLevel(logging.WARNING)
    logging.getLogger("ctranslate2").setLevel(logging.WARNING)


# ── Main ─────────────────────────────────────────────────────────────────

def main():
    setup_logging(verbose="--verbose" in sys.argv or "-v" in sys.argv)
    logger = logging.getLogger("angente")

    logger.info("🚀 Angente AI — Voice Overlay Agent starting...")

    # Pre-load the Whisper model in background
    preload_model()

    def on_record_toggle(is_recording: bool):
        """Called by the overlay when the record button is toggled."""
        if is_recording:
            logger.info("▶️  Recording started by user")
            start_recording()
        else:
            logger.info("⏹️  Recording stopped by user — running pipeline...")
            run_pipeline(on_complete=lambda: GLib.idle_add(overlay.reset_to_idle))

    overlay = OverlayWindow(on_record_toggle=on_record_toggle)
    overlay.show_all()

    logger.info("✅ Overlay ready — click the 🎤 button to start recording")

    try:
        Gtk.main()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        sys.exit(0)


if __name__ == "__main__":
    main()
