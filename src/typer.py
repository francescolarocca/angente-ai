"""
Cursor typer module — types text at the current cursor position.
Uses pynput for cross-platform support (Windows, Linux, macOS).
"""

import logging
import time
from pynput.keyboard import Controller

logger = logging.getLogger(__name__)

# Delay before typing to let focus return to the original window
FOCUS_DELAY_SECONDS = 1.0

# Shared keyboard controller instance
_keyboard = Controller()

def type_at_cursor(text: str) -> bool:
    """
    Type text at the current cursor position using pynput.

    Args:
        text: The text to type.

    Returns:
        True if typing was successful, False otherwise.
    """
    if not text:
        logger.warning("Empty text, nothing to type")
        return False

    # Brief delay to let the overlay lose focus and return to the previous window
    time.sleep(FOCUS_DELAY_SECONDS)

    try:
        # pynput.keyboard.Controller.type simulates keystrokes
        _keyboard.type(text)
        logger.info("⌨️  Typed %d characters at cursor position (x-platform)", len(text))
        return True

    except Exception as e:
        logger.error("Failed to type text with pynput: %s", e)
        return False
