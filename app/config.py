import os


class Config:
    """
    Конфигурация приложения.
    В реальном проекте секретный ключ и параметры БД
    должны храниться в переменных окружения, а не в коде.
    """

    # Секретный ключ для подписи JWT-токенов
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")

    # Настройки базы данных (SQLite для простоты)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///auth.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Время жизни JWT-токена (в секундах) — 1 час
    JWT_EXPIRATION_SECONDS = int(os.environ.get("JWT_EXPIRATION_SECONDS", 3600))


class TestConfig(Config):
    """Конфигурация для тестов — отдельная БД в памяти."""

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    TESTING = True
