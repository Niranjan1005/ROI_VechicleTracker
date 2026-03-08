FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY configs/ ./configs/
COPY main.py ./
COPY input/ ./input/
RUN mkdir -p output/

ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "-m", "main"]

# create a non-root user for code security
RUN useradd -m appuser && chown -R appuser /app
USER appuser