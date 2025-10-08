# Use a slim Python base for CI builds
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

# System deps for building wheels/tools used by pikepdf/hachoir/etc
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    bash \
    ca-certificates \
    git \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default: run tests
CMD ["bash", "-lc", "pytest -q"]
