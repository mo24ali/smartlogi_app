# SmartLogi SDMS Backend (`serviq_app`)

Backend API for parcel and delivery logistics management built with **FastAPI**, **SQLAlchemy 2.0**, **Pydantic 2**, **PostgreSQL 16**, **Alembic**, **httpx**, and **Docker Compose**.

## Architecture

Each domain module (`zones`, `clients`, `livreurs`, `colis`, `chatbot`) follows a strict layered architecture:

* `router.py` — HTTP routing and dependency injection
* `service.py` — business rules, orchestration, logging, and domain exceptions
* `repository.py` — SQLAlchemy persistence and queries
* `_mapper.py` — explicit ORM / external-payload to Pydantic schema mapping
* `schemas.py` — Pydantic 2 request and response models

### Key Business Rules
* Creating a parcel (`colis`) in status `cree` atomically creates its initial `historiques_livraison` record.
* Parcel status transitions are strictly sequential (`cree -> collecte -> en_stock -> en_transit -> livre`) with atomic history logging.
* Assigning a driver (`livreur`) verifies that `livreur.id_zone == colis.idzone`.
* The `chatbot` module integrates with the external **Serviq** API via `httpx` and returns controlled errors (`502`) when unavailable.

## Environment Setup

Copy `.env.example` to `.env` and configure your values (never commit `.env`):

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/smartlogi_db
SERVIQ_API_URL=http://localhost:9000/api/v1/chat
SERVIQ_API_KEY=your_api_key_here
SERVIQ_TIMEOUT_SECONDS=10.0