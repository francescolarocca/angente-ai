# Angente AI 🎙️

**Angente AI** is a lightweight, open-source Linux desktop voice assistant that runs as an overlay. It records your voice, transcribes it locally using high-performance models, and types the text directly at your cursor position effortlessly.

inspired by ["Ralph Wiggum"](https://www.youtube.com/watch?v=EaGFSdk-pcg) and the *smolagents* philosophy.

## ✨ Features

- **Always-on-top Overlay**: A minimal, transparent floating button (GTK3) that stays out of your way.
- **Local Transcription**: Uses `faster-whisper` for fast, private, and offline speech-to-text.
- **GPU Acceleration**: Automatically detects NVIDIA GPUs (CUDA) for blazing-fast transcription (5-10x faster).
- **Cursor Typing**: Types transcribed text directly into any active application using `xdotool`.
- **Draggable UI**: Right-click and drag the overlay anywhere on your screen.
- **Smart UX**: 
  - Visual feedback (Recording 🔴, Processing 🟠, Idle ⚫)
  - Minimum recording duration (0.5s) to prevent accidental clicks.
  - Focus management to ensure text goes where you want it.

## 🚀 Installation

### Prerequisites

- **Linux (X11)**: Currently supports X11 due to `xdotool` dependency. (Wayland support planned).
- **Python 3.10+**
- **System Dependencies**:
  ```bash
  sudo apt install -y xdotool libgirepository1.0-dev gir1.2-gtk-3.0 python3.12-venv libcairo2-dev
  ```

### Quick Start

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/angente-ai.git
    cd angente-ai
    ```

2.  **Run the setup script** (handles venv and GPU setup automatically):
    ```bash
    # For CPU usage (default)
    bash scripts/install_deps.sh

    # For NVIDIA GPU users (Recommended for speed!)
    bash scripts/setup_gpu.sh
    ```

3.  **Run the Agent**:
    ```bash
    # Activate venv if not already active
    source .venv/bin/activate
    
    # Start the overlay
    python3 -m src.main
    ```

## 🎮 Usage

1.  **Launch**: Run `python3 -m src.main`. You'll see a small microphone icon at the bottom right.
2.  **Move**: **Right-click and drag** the overlay to position it where you like.
3.  **Record**: 
    - Click the **Microphone** button (Left-click).
    - Speak your text clearly.
    - Click again to stop.
4.  **Transcription**: 
    - The button turns orange (Processing).
    - After a moment, the text is typed at your cursor's last position!

## ⚙️ Configuration

You can customize behavior by modifying `src/transcriber.py` or `src/overlay.py`:

- **Model Size**: Change `DEFAULT_MODEL` in `src/transcriber.py` (e.g., "medium", "large-v3").
- **Language**: Change `DEFAULT_LANGUAGE` (default: "it" for Italian).
- **Overlay Size**: Adjust `BUTTON_SIZE` in `src/overlay.py`.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1.  Fork the project.
2.  Create your feature branch (`git checkout -b feature/AmazingFeature`).
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4.  Push to the branch (`git push origin feature/AmazingFeature`).
5.  Open a Pull Request.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

**Note**: This project was built with ❤️ using `smolagents`, `faster-whisper`, and `GTK`.
