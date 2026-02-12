"""
Text formatter module — LLM-based post-processing for transcribed text.
Supports multiple formatting modes using Ollama (Llama).
"""

import logging
import requests
from typing import Optional

from .config import get_config, MODES

logger = logging.getLogger(__name__)

# Formatting prompts for each mode
PROMPTS = {
    "smart": """Correggi errori di trascrizione e aggiungi punteggiatura appropriata.
Mantieni il tono originale. NON aggiungere virgolette o altri caratteri extra.
Rispondi SOLO con il testo corretto, nient'altro.

Testo: {text}

Testo corretto:""",
    
    "email": """Trasforma il seguente testo in una email formale italiana.
Aggiungi saluto, corpo strutturato e chiusura professionale.
NON usare virgolette. Rispondi SOLO con l'email.

Testo: {text}

Email:""",
    
    "code-comment": """Trasforma in un commento di codice chiaro (docstring Python).
Includi descrizione, parametri e return se applicabile.
NON usare virgolette esterne. Rispondi SOLO con il commento.

Testo: {text}

Commento:""",
    
    "prompt": """Trasforma il testo in un prompt breve, conciso e diretto per un'IA.
Elimina ripetizioni, mantieni solo l'essenziale, usa linguaggio chiaro.
Massimo 2-3 frasi. NON usare virgolette. Rispondi SOLO con il prompt.

Testo: {text}

Prompt ottimizzato:""",
}


class TextFormatter:
    """LLM-based text formatter using Ollama."""

    def __init__(self):
        self.config = get_config()
        self.base_url = self.config.get("ollama_base_url")
        self.model = self.config.get("ollama_model")
        self.timeout = self.config.get("timeout_seconds", 5)

    def format(self, text: str, mode: str = None) -> str:
        """
        Format text using LLM based on mode.

        Args:
            text: Raw transcribed text
            mode: Formatting mode (smart, email, code-comment, prompt, raw)

        Returns:
            Formatted text, or original if mode is 'raw' or on error
        """
        if not text or not text.strip():
            return text

        # Use config default if mode not specified
        if mode is None:
            mode = self.config.current_mode

        # No processing for raw mode
        if mode == "raw":
            logger.info("📝 Mode: raw (no formatting)")
            return text

        # Validate mode
        if mode not in PROMPTS:
            logger.warning("⚠️ Invalid mode '%s', falling back to raw", mode)
            return text

        logger.info("🤖 Formatting with mode: %s", mode)

        try:
            formatted = self._call_ollama(text, mode)
            if formatted:
                logger.info("✅ Formatted successfully (%d → %d chars)", len(text), len(formatted))
                return formatted
            else:
                logger.warning("⚠️ LLM returned empty, using original")
                return text

        except Exception as e:
            logger.error("❌ Formatting failed: %s. Using original text.", e)
            return text

    def _call_ollama(self, text: str, mode: str) -> Optional[str]:
        """Call Ollama API to format text."""
        prompt = PROMPTS[mode].format(text=text)

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,  # Low temperature for consistency
                "num_predict": 500,  # Max tokens
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            formatted_text = result.get("response", "").strip()
            
            # Strip surrounding quotes if present (LLM sometimes adds them)
            if formatted_text and len(formatted_text) >= 2:
                if (formatted_text[0] == '"' and formatted_text[-1] == '"') or \
                   (formatted_text[0] == "'" and formatted_text[-1] == "'"):
                    formatted_text = formatted_text[1:-1].strip()
            
            return formatted_text if formatted_text else None

        except requests.exceptions.Timeout:
            logger.error("⏱️ Ollama timeout after %ds", self.timeout)
            return None
        except requests.exceptions.ConnectionError:
            logger.error("🔌 Cannot connect to Ollama at %s", self.base_url)
            logger.info("💡 Hint: Start Ollama with 'ollama serve'")
            return None
        except Exception as e:
            logger.error("❌ Ollama API error: %s", e)
            return None

    def is_available(self) -> bool:
        """Check if Ollama is running and model is available."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            response.raise_for_status()
            
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]
            
            if self.model in model_names:
                logger.info("✅ Ollama ready with model: %s", self.model)
                return True
            else:
                logger.warning("⚠️ Model '%s' not found. Available: %s", self.model, model_names)
                logger.info("💡 Pull model with: ollama pull %s", self.model)
                return False

        except Exception as e:
            logger.warning("⚠️ Ollama not available: %s", e)
            return False
