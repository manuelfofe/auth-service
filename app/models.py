from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# Единый объект базы данных, используется во всём приложении
db = SQLAlchemy()


class User(db.Model):
    """
    Модель пользователя.
    Пароль НИКОГДА не хранится в открытом виде — только его хеш.
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def set_password(self, password: str) -> None:
        """Хеширует и сохраняет пароль."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Проверяет пароль, сравнивая его хеш с сохранённым."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        """Безопасное представление пользователя (без пароля) для JSON-ответов."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }
