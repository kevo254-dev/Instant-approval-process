# AI microservice (inference + training helpers)
# NOTE: For GPU-enabled training/inference, use nvidia/cuda images and install CUDA-enabled PyTorch.
FROM python:3.10-slim

WORKDIR /app

# system deps for OCR and image libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libglib2.0-0 libsm6 libxext6 libxrender-dev libssl-dev tesseract-ocr poppler-utils \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy code
COPY . .

# expose
EXPOSE 8000

CMD ["uvicorn", "ai_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
