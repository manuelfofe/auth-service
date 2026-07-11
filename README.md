# Auth Service — CI/CD Pipeline

**FR** — Service REST de régistration et d'authentification (Flask + JWT), avec pipeline CI/CD complet via GitHub Actions (tests → lint → build Docker → publication sur GHCR).

**RU** — REST-сервис регистрации и авторизации пользователей (Flask + JWT) с полным CI/CD-пайплайном на GitHub Actions (тесты → линтер → сборка Docker-образа → публикация в GHCR).

## Stack technique / Технологии

- Python 3.11 + Flask (application factory pattern)
- Flask-SQLAlchemy + SQLite
- PyJWT (authentification par token)
- Werkzeug (hachage des mots de passe)
- Docker + Docker Compose
- GitHub Actions (CI/CD)
- GitHub Container Registry (GHCR)

## Endpoints

| Méthode | Route      | Description                          | Auth requise |
|---------|-----------|---------------------------------------|--------------|
| GET     | /health   | Vérification que le service tourne    | Non          |
| POST    | /register | Inscription d'un nouvel utilisateur   | Non          |
| POST    | /login    | Connexion, retourne un JWT            | Non          |
| GET     | /profile  | Profil de l'utilisateur connecté      | Oui (Bearer) |

## Lancement local sans Docker

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
python run.py
```

## Lancement avec Docker

```bash
docker compose up --build
```

Le service est alors disponible sur `http://localhost:5000`.

## Exécuter les tests

```bash
pytest tests/ -v
```

## Exemple d'utilisation (curl)

```bash
# Inscription
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"ivan","email":"ivan@test.com","password":"secret123"}'

# Connexion
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"ivan","password":"secret123"}'

# Profil (remplacer <TOKEN> par le token reçu au login)
curl http://localhost:5000/profile -H "Authorization: Bearer <TOKEN>"
```

## Pipeline CI/CD

Le fichier `.github/workflows/ci-cd.yml` définit deux jobs :

1. **test** : installation des dépendances, analyse statique (`flake8`), tests unitaires (`pytest`)
2. **build-and-push** : construction de l'image Docker et publication sur `ghcr.io/<owner>/<repo>` (uniquement si les tests passent et sur la branche `main`)

L'image publiée peut ensuite être récupérée avec :

```bash
docker pull ghcr.io/<votre-username>/<nom-du-repo>:latest
```
