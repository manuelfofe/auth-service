import json


def register_user(client, username="ivan", email="ivan@test.com", password="secret123"):
    """Вспомогательная функция: регистрирует пользователя и возвращает ответ."""
    return client.post(
        "/register",
        data=json.dumps({"username": username, "email": email, "password": password}),
        content_type="application/json",
    )


def login_user(client, username="ivan", password="secret123"):
    """Вспомогательная функция: логинит пользователя и возвращает ответ."""
    return client.post(
        "/login",
        data=json.dumps({"username": username, "password": password}),
        content_type="application/json",
    )


class TestHealth:
    def test_health_check(self, client):
        """Проверяем, что сервис отвечает (нужно для CI/CD и мониторинга)."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.get_json()["status"] == "ok"


class TestRegister:
    def test_register_success(self, client):
        """Успешная регистрация нового пользователя."""
        response = register_user(client)
        data = response.get_json()

        assert response.status_code == 201
        assert data["user"]["username"] == "ivan"
        assert "password" not in data["user"]  # пароль не должен возвращаться

    def test_register_missing_fields(self, client):
        """Регистрация без обязательных полей должна вернуть ошибку 400."""
        response = client.post(
            "/register",
            data=json.dumps({"username": "ivan"}),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_register_short_password(self, client):
        """Слишком короткий пароль должен быть отклонён."""
        response = register_user(client, password="123")
        assert response.status_code == 400

    def test_register_duplicate_username(self, client):
        """Повторная регистрация с тем же username должна вернуть 409."""
        register_user(client)
        response = register_user(client, email="autre@test.com")
        assert response.status_code == 409

    def test_register_duplicate_email(self, client):
        """Повторная регистрация с тем же email должна вернуть 409."""
        register_user(client)
        response = register_user(client, username="autre_user")
        assert response.status_code == 409


class TestLogin:
    def test_login_success(self, client):
        """Успешный вход возвращает JWT-токен."""
        register_user(client)
        response = login_user(client)
        data = response.get_json()

        assert response.status_code == 200
        assert "token" in data
        assert isinstance(data["token"], str)

    def test_login_wrong_password(self, client):
        """Неверный пароль должен вернуть 401."""
        register_user(client)
        response = login_user(client, password="wrongpass")
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        """Вход несуществующего пользователя должен вернуть 401."""
        response = login_user(client, username="ghost")
        assert response.status_code == 401


class TestProfile:
    def test_profile_requires_token(self, client):
        """Доступ к /profile без токена должен быть запрещён."""
        response = client.get("/profile")
        assert response.status_code == 401

    def test_profile_with_valid_token(self, client):
        """Доступ к /profile с валидным токеном должен вернуть данные пользователя."""
        register_user(client)
        login_response = login_user(client)
        token = login_response.get_json()["token"]

        response = client.get(
            "/profile", headers={"Authorization": f"Bearer {token}"}
        )
        data = response.get_json()

        assert response.status_code == 200
        assert data["user"]["username"] == "ivan"

    def test_profile_with_invalid_token(self, client):
        """Невалидный токен должен вернуть 401."""
        response = client.get(
            "/profile", headers={"Authorization": "Bearer invalid.token.here"}
        )
        assert response.status_code == 401
