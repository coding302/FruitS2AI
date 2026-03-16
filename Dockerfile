# ============================================================
# FruitMaster - Dockerfile
# Build: docker build -t fruitmaster .
# Run:   docker run -p 8501:8501 --env-file .env fruitmaster
# Or:    docker-compose up
# ============================================================

FROM python:3.11-slim

LABEL maintainer="FruitMaster"
LABEL description="FruitMaster | Azure AI Demo - Streamlit dashboard for fruit quality vision"

# System deps: FFmpeg for video read/write (H.264)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements first (Docker caches this layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code (changes don't re-download dependencies)
COPY . .

# Output dirs (writable at runtime)
RUN mkdir -p hybrid_output/files_analyz/reports \
    hybrid_output/files_analyz/shelf_status \
    hybrid_output/files_analyz/crops \
    hybrid_output/files_analyz/history \
    hybrid_output/files_analyz/results \
    hybrid_output/files_analyz/videos \
    uploads

# Streamlit: headless, no browser, bind all interfaces
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

EXPOSE 8501

CMD ["streamlit", "run", "dashboard.py"]
