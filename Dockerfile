FROM python:3.13-slim@sha256:7249d5587b78209a006dc4a3b5340678f84ea729239193aa559962cd8c1fce50

ENV SEED=42
ARG GIT_COMMIT=desconhecido
ENV GIT_COMMIT=${GIT_COMMIT}
WORKDIR /app

# libexpat1 é necessária para importar o rasterio.
RUN apt-get update && apt-get install -y --no-install-recommends make libexpat1 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY Makefile ./
COPY configs/ ./configs/
COPY src/ ./src/

CMD ["python", "-m", "src.executar_baseline"]
