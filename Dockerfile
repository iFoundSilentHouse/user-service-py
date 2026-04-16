FROM python:3.13-slim

# Установка зависимостей для сборки psycopg2 и других пакетов
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование проекта
COPY . .

# Смена прав для entrypoint если нужно
RUN chmod +x /app/manage.py

EXPOSE 8000