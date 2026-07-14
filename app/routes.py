from flask import Blueprint, request, jsonify, render_template
from app.models import db, User
from app.utils import generate_token, token_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/", methods=["GET"])
def index():
    """Сервирует веб-интерфейс для тестирования API (регистрация/вход/профиль)."""
    return render_template("index.html")


@auth_bp.route("/health", methods=["GET"])
def health():
    """Простой эндпоинт для проверки, что сервис работает (нужен для CI/CD и мониторинга)."""
    return jsonify({"status": "ok"}), 200


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Регистрация нового пользователя.
    Ожидает JSON: { "username": ..., "email": ..., "password": ... }
    """
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    # Валидация входных данных
    if not username or not email or not password:
        return jsonify({"error": "username, email и password обязательны"}), 400

    if len(password) < 6:
        return jsonify({"error": "Пароль должен содержать минимум 6 символов"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Это имя пользователя уже занято"}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Этот email уже зарегистрирован"}), 409

    user = User(username=username, email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Пользователь успешно создан", "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Авторизация пользователя.
    Ожидает JSON: { "username": ..., "password": ... }
    Возвращает JWT-токен при успехе.
    """
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Неверное имя пользователя или пароль"}), 401

    token = generate_token(user.id)

    return jsonify({"message": "Успешный вход", "token": token, "user": user.to_dict()}), 200


@auth_bp.route("/profile", methods=["GET"])
@token_required
def profile(user_id):
    """
    Защищённый маршрут: требует валидный JWT-токен.
    Возвращает данные текущего пользователя.
    """
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "Пользователь не найден"}), 404

    return jsonify({"user": user.to_dict()}), 200
