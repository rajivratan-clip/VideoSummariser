# Video Summarizer - Docker Setup

A FastAPI-based video summarization service that analyzes videos using AI models for transcription, visual captioning, OCR, and intelligent summarization.

## 🐳 Docker Setup

This Docker setup pre-installs all dependencies and pre-downloads models, ensuring fast startup times during runtime.

### Features

- **Pre-downloaded Models**: Whisper (base), BLIP image captioning, and OCR models
- **Multi-stage Build**: Optimized image size with efficient caching
- **GPU Support**: CUDA support for faster processing
- **Production Ready**: Nginx reverse proxy and health checks
- **Volume Mounts**: Persistent storage for downloads and frames

### Quick Start

1. **Clone and Setup Environment**
   ```bash
   git clone <your-repo>
   cd video-summarizer
   cp env.example .env
   # Edit .env and add your DEEPSEEK_API_KEY
   ```

2. **Build and Run with Docker Compose**
   ```bash
   # Build and start the service
   docker-compose up --build
   
   # Or run in background
   docker-compose up -d --build
   ```

3. **Access the API**
   - API Documentation: http://localhost:8000/docs
   - With Nginx (production): http://localhost (port 80)

### Docker Commands

#### Build Only
```bash
# Build the Docker image
docker build -t video-summarizer .

# Build with specific target (for development)
docker build --target model-download -t video-summarizer-dev .
```

#### Run Container
```bash
# Run with environment file
docker run -p 8000:8000 --env-file .env video-summarizer

# Run with GPU support
docker run --gpus all -p 8000:8000 --env-file .env video-summarizer

# Run with volume mounts
docker run -p 8000:8000 \
  -v $(pwd)/downloads:/app/downloads \
  -v $(pwd)/video_frames:/app/video_frames \
  --env-file .env video-summarizer
```

### Production Deployment

#### With Nginx (Recommended)
```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d
```

#### Kubernetes Example
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: video-summarizer
spec:
  replicas: 2
  selector:
    matchLabels:
      app: video-summarizer
  template:
    metadata:
      labels:
        app: video-summarizer
    spec:
      containers:
      - name: video-summarizer
        image: video-summarizer:latest
        ports:
        - containerPort: 8000
        env:
        - name: DEEPSEEK_API_KEY
          valueFrom:
            secretKeyRef:
              name: deepseek-secret
              key: api-key
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
```

### API Endpoints

#### Local Video Upload
```bash
curl -X POST "http://localhost:8000/summarize/local-video/" \
  -F "file=@your_video.mp4" \
  -F "user_description=Optional description"
```

#### YouTube Video
```bash
curl -X POST "http://localhost:8000/summarize/youtube/" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=VIDEO_ID"}'
```

### Model Information

The Docker image includes pre-downloaded models:

- **Whisper Base**: Audio transcription (≈140MB)
- **BLIP Large**: Image captioning (≈1.3GB)
- **Tesseract OCR**: Text extraction (system package)
- **PyTorch**: Deep learning framework

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DEEPSEEK_API_KEY` | DeepSeek API key for summarization | Required |
| `TRANSFORMERS_CACHE` | HuggingFace models cache | `/root/.cache/huggingface` |
| `TORCH_HOME` | PyTorch cache directory | `/root/.cache/torch` |
| `WHISPER_CACHE_DIR` | Whisper models cache | `/root/.cache/whisper` |

### Development

#### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
uvicorn app:app --reload
```

#### Docker Development
```bash
# Build development image with models
docker build --target model-download -t video-summarizer-dev .

# Run with volume mounts for development
docker run -p 8000:8000 \
  -v $(pwd):/app \
  --env-file .env \
  video-summarizer-dev
```

### Troubleshooting

#### Common Issues

1. **Out of Memory**
   ```bash
   # Increase memory limits in docker-compose.yml
   deploy:
     resources:
       limits:
         memory: 8G
   ```

2. **Model Download Failures**
   ```bash
   # Check model download logs
   docker build --target model-download --no-cache .
   ```

3. **GPU Not Available**
   ```bash
   # Install nvidia-docker2
   sudo apt install nvidia-docker2
   sudo systemctl restart docker
   
   # Run with GPU
   docker run --gpus all video-summarizer
   ```

#### Logs and Debugging
```bash
# View container logs
docker-compose logs -f video-summarizer

# Access container shell
docker exec -it video-summarizer-app bash

# Check model cache
docker exec -it video-summarizer-app ls -la /root/.cache/
```

### Performance Tips

1. **Use GPU**: Significantly faster processing
2. **Increase Memory**: More memory = better performance
3. **SSD Storage**: Faster model loading
4. **Model Caching**: Models are pre-downloaded for faster startup

### Security Considerations

- Never commit API keys to version control
- Use secrets management in production
- Consider network policies for container communication
- Regular security updates for base images

### Monitoring

The container includes health checks and can be monitored with:

```bash
# Health check
curl http://localhost:8000/docs

# Container health
docker ps
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test with Docker
4. Submit a pull request

### License

[Your License Here]
