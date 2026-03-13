# CyberShield AI - Multi-purpose image
# Use for pipeline, API, or agent (override CMD)

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default: run pipeline
CMD ["python", "-m", "cybershield.cli", "run"]
