FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app /app/app
COPY config /config
COPY mqtt-ingestion/main.py /app/main.py
ENV PYTHONPATH=/app
CMD ["python","main.py"]
