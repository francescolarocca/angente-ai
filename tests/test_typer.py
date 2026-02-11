"""Tests for the cursor typer module."""

from unittest.mock import patch, MagicMock

import pytest

from src.typer import type_at_cursor, check_xdotool


class TestCheckXdotool:
    """Test xdotool availability check."""

    @patch("src.typer.shutil.which", return_value="/usr/bin/xdotool")
    def test_xdotool_available(self, mock_which):
        assert check_xdotool() is True

    @patch("src.typer.shutil.which", return_value=None)
    def test_xdotool_not_available(self, mock_which):
        assert check_xdotool() is False


class TestTypeAtCursor:
    """Test suite for type_at_cursor."""

    def test_empty_text_returns_false(self):
        """Empty text should return False without calling xdotool."""
        assert type_at_cursor("") is False
        assert type_at_cursor("   ") is False  # Whitespace-only is valid, should call xdotool

    @patch("src.typer.check_xdotool", return_value=False)
    def test_no_xdotool_returns_false(self, mock_check):
        """Should return False if xdotool is not installed."""
        assert type_at_cursor("hello") is False

    @patch("src.typer.time.sleep")  # Skip the delay in tests
    @patch("src.typer.check_xdotool", return_value=True)
    @patch("src.typer.subprocess.run")
    def test_successful_typing(self, mock_run, mock_check, mock_sleep):
        """Should call xdotool with correct arguments and return True."""
        mock_run.return_value = MagicMock(returncode=0)

        result = type_at_cursor("Hello world", delay_ms=10)

        assert result is True
        mock_run.assert_called_once()
        args = mock_run.call_args[0][0]
        assert args[0] == "xdotool"
        assert args[1] == "type"
        assert "--clearmodifiers" in args
        assert "Hello world" in args
        assert "--delay" in args

    @patch("src.typer.time.sleep")
    @patch("src.typer.check_xdotool", return_value=True)
    @patch("src.typer.subprocess.run")
    def test_xdotool_failure(self, mock_run, mock_check, mock_sleep):
        """Should return False if xdotool returns non-zero exit code."""
        mock_run.return_value = MagicMock(returncode=1, stderr="Error")

        result = type_at_cursor("hello")
        assert result is False

    @patch("src.typer.time.sleep")
    @patch("src.typer.check_xdotool", return_value=True)
    @patch("src.typer.subprocess.run", side_effect=Exception("Unexpected"))
    def test_exception_handling(self, mock_run, mock_check, mock_sleep):
        """Should return False on unexpected exceptions."""
        result = type_at_cursor("hello")
        assert result is False

    @patch("src.typer.time.sleep")
    @patch("src.typer.check_xdotool", return_value=True)
    @patch("src.typer.subprocess.run")
    def test_special_characters(self, mock_run, mock_check, mock_sleep):
        """Should handle special characters in text."""
        mock_run.return_value = MagicMock(returncode=0)

        result = type_at_cursor("Ciao, come stai? È tutto ok!")
        assert result is True
