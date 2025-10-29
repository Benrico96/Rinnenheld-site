
# Rinnenheld all-in-one (static site + FastAPI)
FROM python:3.11-slim

WORKDIR /app
# System deps
RUN apt-get update && apt-get install -y --no-install-recommends     build-essential libjpeg-dev zlib1g-dev && rm -rf /var/lib/apt/lists/*

# Python deps
COPY api/requirements.txt /app/api/requirements.txt
RUN pip install --no-cache-dir -r /app/api/requirements.txt

# App code
COPY api /app/api
COPY public /app/public

ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
