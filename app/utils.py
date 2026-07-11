from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import request, jsonify, current_app


def generate_token(user_id: int) -> str:
    """
    Создаёт JWT-токен для пользователя.
    Токен содержит: id пользователя, время выдачи (iat) и время истечения (exp).
    """
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user_id,
        "iat": now,
        "exp": now + timedelta(seconds=current_app.config["JWT_EXPIRATION_SECONDS"]),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def decode_token(token: str):
    """
    Декодирует и проверяет JWT-токен.
    Возвращает payload или вызывает исключение, если токен невалиден/просрочен.
    """
    return jwt.decode(
        token, current_app.config["SECRET_KEY"], algorithms=["HS256"]
    )


def token_required(f):
    """
    Декоратор для защиты маршрутов (эндпоинтов).
    Ожидает заголовок: Authorization: Bearer <token>
    """

    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Токен отсутствует или неверного формата"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Срок действия токена истёк"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Невалидный токен"}), 401

        # Передаём id пользователя в саму функцию-обработчик
        return f(user_id=payload["user_id"], *args, **kwargs)

    return decorated
