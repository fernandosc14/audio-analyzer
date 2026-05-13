# Backend Dockerfile for Audio Analyzer
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Install system deps required for audio processing
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential \
       curl \
       ffmpeg \
       libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
# When building with context `backend/`, requirements.txt is at the repo root of the build context.
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy application code (use current build context)
COPY . /app

# Ensure tmp uploads directory exists
RUN mkdir -p /app/tmp_uploads

ENV AUDIO_TMP_DIR=/app/tmp_uploads

EXPOSE 8000

# Run the ASGI app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
