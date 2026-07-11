# Образ на основе облегчённого Python (меньше размер, быстрее сборка)
FROM python:3.11-slim

# Рабочая директория внутри контейнера
WORKDIR /app

# Сначала копируем только requirements.txt — это позволяет Docker
# кешировать слой с зависимостями и не переустанавливать их
# при каждом изменении кода
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем остальной код приложения
COPY . .

# Порт, на котором работает Flask
EXPOSE 5000

# (Utilisateur non-root désactivé temporairement pour débloquer le déploiement)
# RUN useradd -m appuser && chown -R appuser:appuser /app
# USER appuser

# Запуск через gunicorn (production-ready сервер, не встроенный Flask dev server)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "run:app"]