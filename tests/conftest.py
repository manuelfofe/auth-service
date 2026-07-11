import pytest
from app import create_app
from app.config import TestConfig
from app.models import db


@pytest.fixture
def app():
    """Создаёт экземпляр приложения с тестовой (in-memory) базой данных."""
    app = create_app(config_class=TestConfig)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Тестовый HTTP-клиент Flask для отправки запросов без реального сервера."""
    return app.test_client()
