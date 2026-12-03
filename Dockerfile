FROM python:3.12.16-slim

# Run as a normal user, not root.
RUN useradd --create-home --uid 10001 app
WORKDIR /app

COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir . && rm -rf /root/.cache

COPY data/catalogue ./data/catalogue
ENV CATALOGUE_DIR=/app/data/catalogue

USER app
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "royalty.api:app", "--host", "0.0.0.0", "--port", "8000"]
