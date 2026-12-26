# closed box for testing code that ai wrote
FROM python:3.14-slim

RUN pip install --no-cache-dir "fastapi[standard]==0.168.4"

# saves no extra files, because box is read only
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app
USER nobody
