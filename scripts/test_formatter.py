#!/usr/bin/env python3
"""
Quick test script to verify Ollama integration and formatting modes.
"""

import logging
logging.basicConfig(level=logging.INFO)

from src.formatter import TextFormatter
from src.config import get_config, MODES

def main():
    print("🧪 Testing Ollama Formatter\n")
    
    # Check config
    config = get_config()
    print(f"📋 Config loaded:")
    print(f"   - Model: {config.get('ollama_model')}")
    print(f"   - Default mode: {config.current_mode}")
    print(f"   - Available modes: {list(MODES.keys())}\n")
    
    # Check Ollama availability
    formatter = TextFormatter()
    if not formatter.is_available():
        print("❌ Ollama not available!")
        print("💡 Start Ollama with: ollama serve")
        print(f"💡 Pull model with: ollama pull {config.get('ollama_model')}")
        return
    
    print("✅ Ollama is ready!\n")
    
    # Test each mode
    test_text = "ho fatto un errore nel codice devo correggere la funzione principale"
    
    for mode in ["raw", "smart", "code-comment"]:
        print(f"🔄 Testing mode: {mode}")
        print(f"   Input:  '{test_text}'")
        
        result = formatter.format(test_text, mode=mode)
        print(f"   Output: '{result}'\n")

if __name__ == "__main__":
    main()
