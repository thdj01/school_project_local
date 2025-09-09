# src/Dockerfile
FROM python:3.13

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt .

RUN apt-get update && apt-get install -y
RUN pip install --upgrade pip
RUN pip install uv
RUN uv pip install --system --no-cache-dir -r requirements.txt

COPY . .