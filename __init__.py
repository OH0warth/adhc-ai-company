FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

ENV PYTHONUNBUFFERED=1
CMD ["bash", "-lc", "uvicorn orchestrator.main:app --host ${ORCH_HOST:-0.0.0.0} --port ${ORCH_PORT:-8000}"]
