# SmartLogi SDMS API

SmartLogi SDMS (`serviq_app`) is a FastAPI backend for parcel logistics: sender and recipient records, delivery zones, driver assignments, parcel status/history, JWT authentication, and an optional Serviq chatbot integration.

## Prerequisites

- Docker Engine and Docker Compose plugin
- Python 3.12+ and `pip` for local development/tests

## Configure the environment

```bash
cp .env.example .env
```

Set `DATABASE_URL` to your local PostgreSQL URL when running Alembic or the API directly on the host. Compose configures the API container to use its `db` service. Set a strong, private `JWT_SECRET_KEY`; configure `SERVIQ_API_URL`, `SERVIQ_API_KEY`, and `SERVIQ_TIMEOUT_SECONDS` for your Serviq deployment. Do not commit `.env` or real credentials.

## Start with Docker Compose

```bash
docker compose up --build -d
docker compose ps
```

The API container runs `alembic upgrade head` before starting Uvicorn and is available at `http://localhost:8000`. View logs with `docker compose logs -f api`. To stop the stack, run `docker compose down` (add `-v` only if you intend to remove the PostgreSQL data volume).

To apply migrations manually from the host environment:

```bash
alembic upgrade head
```

Ensure the active `.env` `DATABASE_URL` points at the intended PostgreSQL database before running this command.

## Run tests

```bash
python -m pip install -r requirements.txt
pytest -q
```

The automated tests use an isolated in-memory SQLite database for API tests and mocked Serviq requests; they do not require a running PostgreSQL or Serviq service.

## API groups and access

- `/auth/register`, `/auth/login`: public sender registration and login. `/auth/me` requires a valid bearer token.
- `/public/colis/{id}/statut`: public tracking with only parcel ID, status, destination city, and update timestamp.
- `/colis`: parcel operations. Managers can administer all parcels; sender clients are scoped to their own parcels; drivers are scoped to assigned parcels. Parcel creation is available to managers and sender clients, assignment/deletion to managers, and status changes to managers and assigned drivers.
- `/zones`, `/clients/expediteurs`, `/clients/destinataires`, `/livreurs`: manager-only reference data administration.
- `/chatbot/message`: authenticated users; requires a configured Serviq upstream to return a real response.
- `/health`: manager-protected health endpoint.

Protected requests use `Authorization: Bearer <access_token>`. Interactive API docs are available at `/docs`.
