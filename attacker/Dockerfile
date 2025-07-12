FROM python:3.10-slim

WORKDIR /app
COPY . .

# Instalação otimizada
RUN pip install --no-cache-dir -r requirements.txt && \
    apt-get update && \
    apt-get install -y --no-install-recommends net-tools && \
    rm -rf /var/lib/apt/lists/*

CMD ["python", "attacker.py"]