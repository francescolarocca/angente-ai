# Setup GPU acceleration for angente-ai on Windows (PowerShell)
# This script installs PyTorch with CUDA support for RTX 3060 Ti

Write-Host "🚀 Setting up GPU acceleration for Windows (RTX 3060 Ti)..." -ForegroundColor Cyan

# Check for virtual environment
if (-Not (Test-Path ".venv")) {
    Write-Host "📦 Creating virtual environment..."
    python -m venv .venv
}

# Activate venv
Write-Host "🔌 Activating virtual environment..."
& .\.venv\Scripts\Activate.ps1

# Install project
Write-Host "📦 Installing project dependencies..."
pip install -e .

# Install PyTorch with CUDA support
Write-Host "📦 Installing PyTorch with CUDA 12.1 support (~2GB)..."
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Verify installation
Write-Host "`n✅ Verifying GPU setup..." -ForegroundColor Green
python -c "
import torch
print(f'PyTorch version: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'CUDA version: {torch.version.cuda}')
    print(f'GPU device: {torch.cuda.get_device_name(0)}')
    print(f'GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB')
else:
    print('⚠️  CUDA not available!')
"

Write-Host "`n🎉 GPU setup complete! Restart the app to use GPU: python -m src.main" -ForegroundColor Green
