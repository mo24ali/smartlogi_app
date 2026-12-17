# servIQ (SmartLogi SDMS) — Project Progress

**Sprint:** 2026-12-14 to 2026-12-18  
**Status checked:** 2026-12-17

## Current status

The project has a working-in-progress FastAPI foundation, SQLAlchemy models for the principal delivery entities, and an initial Alembic migration. The API feature layer and runtime/database verification remain incomplete. Status below reflects repository contents; it does not imply that the application or migration has been run successfully.

## Repository snapshot

- Application code is under `app/`; `app/main.py` creates the FastAPI application and exposes `GET /health`.
- Core modules are present for settings, database engine/session setup, common ORM base, exception handling, and logging.
- ORM models are present for `Zone`, `ClientExpediteur`, `Destinataire`, `Livreur`, `Colis`, and `HistoriqueLivraison`, with relationships and foreign keys represented in the initial migration.
- Parcel status and priority enums are defined in `app/modules/colis/enums.py`.
- Pydantic schemas are present for zones. The modules also contain repository, service, router, and mapper files, but most of those files are still empty or have only partial implementations.
- `alembic.ini`, `alembic/env.py`, and migration `d9a520f42a45_create_sdms_tables.py` are present. The migration creates tables and indexes for the principal entities.
- Chatbot module files exist, but integration is not implemented yet.
- Root-level `main.py` also exists; confirm the intended launch command/entry point and consolidate if needed.
- `.env.example`, `.env`, and `.gitignore` exist. Confirm `.env` is ignored and that `.env.example` contains placeholders only before sharing or committing.
- A `tests/` package exists, but no substantive test coverage was found in the current project snapshot.
- No dependency manifest (`pyproject.toml`, `requirements.txt`, etc.) was found in the project root.
- This workspace is not a Git repository, so tracked/uncommitted changes and commit history could not be inspected.

## Sprint backlog

| Epic | Status | Notes |
|---|---|---|
| 1. Foundation and data model | **In progress — partial** | FastAPI shell, settings, SQLAlchemy base/session, exceptions, logging, entity models, Alembic configuration, and an initial migration exist. Verify startup, database connectivity, metadata consistency, and migration execution. Dependency manifest and router registration remain. |
| 2. Reference modules | **In progress — partial** | ORM models exist for zones, sender clients, recipients, and drivers; zone schemas exist. Implement and verify the CRUD repositories, services, mappers, and API routes for `zones`, `clients`, and `livreurs`. |
| 3. Core logistics | **In progress — model foundation present** | Parcel and delivery-history models, enums, and migration tables exist. Implement parcel APIs, lifecycle/transition validation, driver-zone assignment checks, atomic history recording, and event logging. |
| 4. Chatbot integration | **Not started** | Implement the isolated Serviq HTTP client, schemas/routes, configuration, and upstream timeout/error translation (including 502/504 responses). |
| 5. QA and delivery preparation | **Not started** | Add meaningful automated tests, verify end-to-end workflows and migration on PostgreSQL, add seed data and README/run instructions, and prepare the project defense. |

## Foundation checklist

- [x] Pydantic Settings class and application settings are present in `app/core/config.py`.
- [x] SQLAlchemy engine, session factory, declarative `Base`, and `get_db` dependency are present in `app/core/database.py`.
- [x] Shared application exceptions and FastAPI handlers are present in `app/core/exceptions.py`.
- [x] Basic Python logging setup is present in `app/core/logging.py`.
- [x] FastAPI application, health endpoint, and startup log are present in `app/main.py`.
- [x] Principal delivery ORM models, relationships, and parcel enums are present.
- [x] Alembic configuration/environment and an initial schema migration are present.
- [ ] Install dependencies from a project dependency manifest (manifest not found at status check).
- [ ] Verify app startup and `GET /health`.
- [ ] Import all ORM models together and verify SQLAlchemy metadata/relationships.
- [ ] Apply the initial migration against PostgreSQL and confirm the resulting schema.
- [ ] Register feature routers in the application.

## Next step

Verify the data-model foundation before expanding API work: establish/document dependencies, import all models together, check model-to-migration consistency, and apply the initial migration against the configured PostgreSQL database. Then implement the reference module endpoints, starting with zones.

## Business-rule acceptance checks

- Creating a parcel in `cree` creates its matching `HistoriqueLivraison` row within the same transaction and logs the event.
- A valid parcel status transition creates a history row and logs the event atomically; invalid transitions are rejected.
- Driver assignment validates that the driver's zone matches the parcel's zone.
- List endpoints support pagination, sorting, keyword search, and the required filters.
- Routers contain no business logic; repositories contain persistence operations only; ORM-to-schema conversion is explicit in each module's `_mapper.py`.
- `.env` is ignored by Git and `.env.example` contains placeholders only.
