"""
Configuration management for overlay-mic.
Handles user preferences, LLM settings, and formatting modes.
"""

import json
import logging
import os
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Default configuration
DEFAULT_CONFIG = {
    "llm_provider": "ollama",
    "ollama_model": "llama3.1:8b",
    "ollama_base_url": "http://localhost:11434",
    "default_mode": "smart",
    "timeout_seconds": 5,
}

# Formatting modes
MODES = {
    "raw": "No processing (original transcription)",
    "smart": "Auto-correct + punctuation",
    "email": "Formal email format",
    "code-comment": "Code documentation style",
    "prompt": "Optimize for LLM prompting",
}


class Config:
    """Configuration manager for overlay-mic."""

    def __init__(self):
        self.config_dir = Path.home() / ".config" / "overlay-mic"
        self.config_file = self.config_dir / "config.json"
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if self.config_file.exists():
            try:
                with open(self.config_file, "r") as f:
                    config = json.load(f)
                    logger.info("📋 Loaded config from %s", self.config_file)
                    return {**DEFAULT_CONFIG, **config}
            except Exception as e:
                logger.warning("Failed to load config: %s. Using defaults.", e)
                return DEFAULT_CONFIG.copy()
        else:
            logger.info("📋 No config found, creating default at %s", self.config_file)
            self._save_config(DEFAULT_CONFIG)
            return DEFAULT_CONFIG.copy()

    def _save_config(self, config: Dict[str, Any]) -> None:
        """Save configuration to file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, "w") as f:
            json.dump(config, f, indent=2)
        logger.info("💾 Saved config to %s", self.config_file)

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set configuration value and save."""
        self._config[key] = value
        self._save_config(self._config)

    @property
    def current_mode(self) -> str:
        """Get current formatting mode."""
        return self.get("default_mode", "smart")

    @current_mode.setter
    def current_mode(self, mode: str) -> None:
        """Set current formatting mode."""
        if mode not in MODES:
            raise ValueError(f"Invalid mode: {mode}. Valid modes: {list(MODES.keys())}")
        self.set("default_mode", mode)


# Global config instance
_config = None


def get_config() -> Config:
    """Get global config instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config
