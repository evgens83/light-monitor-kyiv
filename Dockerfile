FROM python:3.11-slim

ARG VERSION=1.1.1
LABEL org.opencontainers.image.version=$VERSION

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Додаємо значення за замовчуванням для SLEEP_TIME (3600 секунд)
ENV SLEEP_TIME=3600

# Використовуємо змінну в циклі
CMD ["sh", "-c", "while true; do python main.py; echo \"Sleeping for ${SLEEP_TIME} seconds...\"; sleep ${SLEEP_TIME}; done"]
