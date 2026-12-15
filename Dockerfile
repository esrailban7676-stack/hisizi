# Render & Hugging Face Spaces uyumlu Hisİzi Backend Dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860

WORKDIR /app

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r backend/requirements.txt

COPY ml ./ml
COPY backend ./backend

# Model artifact'ları imaj içinde hazır değilse derleme sırasında üret
RUN python ml/generate_dataset.py && python ml/train_model.py

EXPOSE 7860

CMD ["sh", "-c", "uvicorn main:app --app-dir backend --host 0.0.0.0 --port ${PORT:-7860}"]
