# reservation-api

API REST de réservation de terrains de sport (tennis, padel, badminton), construite avec FastAPI et PostgreSQL.

Un utilisateur crée un compte, se connecte, consulte les terrains disponibles, demande un devis et réserve un créneau. L'API refuse les créneaux qui se chevauchent et envoie un email de confirmation en arrière-plan.

## Fonctionnalités

- **Authentification JWT** : inscription, connexion (OAuth2 password flow), route `/auth/me`. Mots de passe hachés avec Argon2 (pwdlib).
- **Terrains** : liste filtrable par sport, intérieur/extérieur et prix maximum, avec pagination (`limit`, `offset`).
- **Devis** : prix total d'un terrain pour 1 à 4 heures.
- **Réservations** : réservées aux utilisateurs connectés. Contrôle des chevauchements en SQL, prix calculé côté serveur, date dans le passé refusée.
- **Email de confirmation** envoyé en tâche de fond (`BackgroundTasks`), testé en local avec Mailpit.
- **Migrations** de schéma avec Alembic, prix stockés en `Numeric` pour éviter les erreurs d'arrondi.
- **Middleware** qui ajoute le temps de traitement de chaque requête dans l'en-tête `X-process-time`.

## Stack

| | |
|---|---|
| API | FastAPI, Pydantic v2, pydantic-settings |
| Base de données | PostgreSQL 17, SQLAlchemy 2 (typage `Mapped`), Alembic |
| Sécurité | PyJWT, pwdlib (Argon2), CORS configurable |
| Tests | pytest, TestClient, base de test dédiée |
| Outillage | uv, Docker, Docker Compose, Mailpit |

## Endpoints

| Méthode | Route | Accès | Rôle |
|---|---|---|---|
| `POST` | `/auth/register` | public | Créer un compte |
| `POST` | `/auth/login` | public | Obtenir un token JWT |
| `GET` | `/auth/me` | connecté | Profil de l'utilisateur courant |
| `GET` | `/courts` | public | Lister les terrains (filtres `sport`, `indoor`, `max_price`) |
| `GET` | `/courts/{id}` | public | Détail d'un terrain |
| `GET` | `/courts/{id}/quote?hours=2` | public | Devis pour une durée donnée |
| `POST` | `/bookings` | connecté | Réserver un créneau |
| `GET` | `/bookings` | public | Lister les réservations |
| `GET` | `/health` | public | Vérifier que l'API répond |

La documentation interactive (Swagger) est disponible sur `/docs` une fois l'API lancée.

## Modèle de données

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : "réserve"
    COURTS ||--o{ BOOKINGS : "est réservé"
    USERS {
        int id
        string email
        string hashed_password
    }
    COURTS {
        int id
        string name
        string sport
        string surface
        numeric price_per_hour
        bool indoor
    }
    BOOKINGS {
        int id
        int court_id
        int user_id
        date day
        int start_hour
        int duration
        numeric total_price
    }
```

Un créneau commence entre 8 h et 21 h et dure de 1 à 4 heures. Deux réservations sur le même terrain et le même jour sont en conflit si leurs plages horaires se chevauchent.

## Lancer le projet

### Avec Docker Compose

```bash
cp .env.example .env    # puis renseigner JWT_SECRET_KEY
docker compose up --build
```

Compose démarre l'API (http://localhost:8000), PostgreSQL et Mailpit (boîte mail de test sur http://localhost:8025). Les migrations s'appliquent au démarrage du conteneur.

Pour ajouter les terrains de démonstration :

```bash
docker compose exec api /app/.venv/bin/python seed_courts.py
```

### En local avec uv

```bash
uv sync
cp .env.example .env    # renseigner DATABASE_URL et JWT_SECRET_KEY
uv run alembic upgrade head
uv run python seed_courts.py
uv run fastapi dev main.py
```

Pour générer une clé JWT : `python -c "import secrets; print(secrets.token_hex(32))"`.

## Tests

Les tests tournent sur une base PostgreSQL séparée, `reservation_test`, vidée avant chaque test. L'envoi d'email est remplacé par une fausse fonction.

```bash
docker compose up -d db
docker compose exec db createdb -U reservation reservation_test
DATABASE_URL=postgresql+psycopg://reservation:reservation@localhost:5432/reservation_test uv run alembic upgrade head
uv run pytest
```

Les 8 tests couvrent l'inscription, la connexion (y compris avec un mauvais mot de passe), la création d'une réservation, le refus d'un créneau déjà pris, le refus sans token, le filtre des terrains et la route `/health`.

## Structure

```
main.py          application FastAPI, CORS, middleware, gestion des erreurs
config.py        configuration lue dans .env (pydantic-settings)
database.py      moteur SQLAlchemy et session injectée par dépendance
models.py        tables users, courts, bookings
schemas.py       schémas Pydantic d'entrée et de sortie
security.py      hachage, création et vérification des tokens JWT
data.py          accès aux données partagé (terrain ou 404, créneau pris)
emails.py        email de confirmation via SMTP
routers/         auth, courts, bookings
migrations/      historique Alembic
tests/           tests pytest
```
