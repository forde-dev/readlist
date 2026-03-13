# readlist

A minimal REST API for managing a personal reading list, built with FastAPI and SQLite.

Schema management is handled by Alembic migrations.

## Quick Start

```bash
# Set your secret token
export API_TOKEN=your-secret-token

# Install dependencies
pip install -r requirements.txt

# Apply database migrations
alembic upgrade head

# Run API
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Run with Docker Compose
docker compose up -d --build
```

The API is available at `http://localhost:8000`. Docs at `/docs`.

Docker startup runs `alembic upgrade head` before starting the API.

## Database Migrations

```bash
# Apply latest schema changes
alembic upgrade head

# Roll back one revision
alembic downgrade -1

# Create a new migration file
alembic revision -m "describe change"
```

## API Endpoints

| Method | Path                | Auth | Description                          |
|--------|---------------------|------|--------------------------------------|
| GET    | `/links`            | No   | All links grouped by category        |
| POST   | `/links`            | Yes  | Add a link                           |
| DELETE | `/links`            | Yes  | Delete a link (URL in body)          |
| GET    | `/categories`       | No   | List all categories                  |
| POST   | `/categories`       | Yes  | Create a category                    |
| DELETE | `/categories/{id}`  | Yes  | Delete a category                    |
| GET    | `/health`           | No   | Health check                         |

Protected endpoints require `Authorization: Bearer <API_TOKEN>` header.

## Environment Variables

| Variable    | Description                | Default                |
|-------------|----------------------------|------------------------|
| `API_TOKEN` | Bearer token for auth      | *(required)*           |
