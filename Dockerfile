# Multi-stage build for optimal image size
FROM python:3.11-slim as base

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    tesseract-ocr \
    tesseract-ocr-eng \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Model download stage
FROM base as model-download

# Copy the model download script
COPY download_models.py .

# Pre-download all models
RUN python download_models.py

# Stage 3: Final production stage
FROM base as production

# Copy pre-downloaded models from model-download stage
COPY --from=model-download /root/.cache/huggingface /root/.cache/huggingface
COPY --from=model-download /root/.cache/torch /root/.cache/torch
COPY --from=model-download /root/.cache/whisper /root/.cache/whisper

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p downloads video_frames

# Set environment variables
ENV PYTHONPATH=/app
ENV TRANSFORMERS_CACHE=/root/.cache/huggingface
ENV TORCH_HOME=/root/.cache/torch
ENV WHISPER_CACHE_DIR=/root/.cache/whisper

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/docs || exit 1

# Run the application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
