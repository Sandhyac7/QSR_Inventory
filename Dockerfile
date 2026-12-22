

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV APP_ENV=production


COPY . .

RUN mkdir -p /data

CMD ["python", "main.py"]

