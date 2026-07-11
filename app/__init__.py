from flask import Flask
from app.config import Config
from app.models import db


def create_app(config_class=Config):
    """
    Фабрика приложения (application factory).
    Позволяет создавать разные экземпляры приложения — один для
    продакшена, другой для тестов (с отдельной конфигурацией).
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    # Регистрируем маршруты (blueprint) авторизации
    from app.routes import auth_bp
    app.register_blueprint(auth_bp)

    with app.app_context():
        try:
            db.create_all()
        except Exception:
            # Таблицы уже могли быть созданы другим worker'ом — это не критично
            pass

    return app
