FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/Jiaming-aYan/nba-etl-pipeline"

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY tests ./tests
COPY data ./data
COPY expected ./expected

CMD ["python", "-m", "src.pipeline"]
