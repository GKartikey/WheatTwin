FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests
COPY config ./config

ENV PYTHONPATH=/app
ENV CONFIG_DIR=/app/config

CMD ["uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]