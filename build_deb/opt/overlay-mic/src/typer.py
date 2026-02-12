"""
Cursor typer module — types text at the current cursor position using xdotool.
Only works on X11 (Xorg).
"""

import logging
import shutil
import subprocess
import time

logger = logging.getLogger(__name__)

# Delay before typing to let focus return to the original window
FOCUS_DELAY_SECONDS = 1.0

# Typing delay between keystrokes (ms) — prevents dropped characters
KEYSTROKE_DELAY_MS = 12


def check_xdotool() -> bool:
    """Check if xdotool is installed and available."""
    return shutil.which("xdotool") is not None


def type_at_cursor(text: str, delay_ms: int = KEYSTROKE_DELAY_MS) -> bool:
    """
    Type text at the current cursor position using xdotool.

    Args:
        text: The text to type.
        delay_ms: Delay between keystrokes in milliseconds.

    Returns:
        True if typing was successful, False otherwise.
    """
    if not text:
        logger.warning("Empty text, nothing to type")
        return False

    if not check_xdotool():
        logger.error("xdotool is not installed. Run: sudo apt install xdotool")
        return False

    # Brief delay to let the overlay lose focus and return to the previous window
    time.sleep(FOCUS_DELAY_SECONDS)

    try:
        result = subprocess.run(
            [
                "xdotool",
                "type",
                "--clearmodifiers",
                "--delay",
                str(delay_ms),
                text,
            ],
            capture_output=True,
            text=True,
            timeout=30,  # Safety timeout
        )

        if result.returncode != 0:
            logger.error("xdotool failed: %s", result.stderr)
            return False

        logger.info("⌨️  Typed %d characters at cursor position", len(text))
        return True

    except subprocess.TimeoutExpired:
        logger.error("xdotool timed out after 30s")
        return False
    except Exception as e:
        logger.error("Failed to type text: %s", e)
        return False
