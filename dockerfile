# Użyj obrazu z już zainstalowanym UV
FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /app

# Skopiuj pliki konfiguracyjne
COPY pyproject.toml .
COPY uv.lock* ./
COPY README.md .

# Skopiuj kod źródłowy
COPY src ./src

# Stwórz folder data (zostanie użyty przez aplikację)
RUN mkdir -p data

# Zainstaluj zależności
RUN uv sync --frozen --no-cache

# Expose port
EXPOSE 8080

# Ustaw zmienne środowiskowe
ENV PYTHONUNBUFFERED=1

# Uruchom serwer
CMD ["uv", "run", "src/my_mcp/server.py"]

