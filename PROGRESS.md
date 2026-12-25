# servIQ (SmartLogi SDMS) — Project Progress

**Sprint:** 2026-12-14 to 2026-12-18  
**Status checked:** 2026-12-23

## Current status

The project has a FastAPI foundation, SQLAlchemy models and Alembic migrations, CRUD API modules, parcel lifecycle/history endpoints, a Serviq chatbot integration, JWT authentication and RBAC. Auth dependencies are centralized, non-public API routes require authentication and role checks, and parcel operations are scoped to sender or assigned driver as appropriate. PostgreSQL migration/schema checks, live API smoke checks, and the 21-test suite pass.

## Repository snapshot

- Application code is under `app/`; `app/main.py` creates the FastAPI application and exposes a manager-protected `GET /health`.
- Core modules are present for settings, database engine/session setup, common ORM base, exception handling, and logging.
- ORM models are present for `Zone`, `ClientExpediteur`, `Destinataire`, `Livreur`, `Colis`, and `HistoriqueLivraison`, with relationships and foreign keys represented in the initial migration.
- Parcel status and priority enums are defined in `app/modules/colis/enums.py`.
- Reference modules contain schemas, repositories, services, mappers, and routers for zones, sender clients, recipients, and drivers; CRUD endpoints are implemented.
- The parcel module contains CRUD endpoints, list filters/pagination/sorting, driver assignment validation, status-transition validation, and delivery-history operations. Creation and status changes use repository methods that record history transactionally. Sender/driver list constraints are applied in repository queries before pagination.
- The chatbot module contains request/response schemas, mapper, Serviq HTTP client, service, and `POST /chatbot/message`; optional parcel context is looked up and forwarded.
- `app/main.py` registers feature routers plus a separate public tracking router. `/health` is restricted to managers; the OpenAPI documentation endpoints remain framework-provided.
- `alembic.ini`, `alembic/env.py`, and versioned migrations are present. The migration history includes the initial schema, auth role alignment, `Colis.updated_at`, and a merge revision joining the auth and parcel migration branches.
- The Serviq client maps timeout, network, upstream HTTP, and invalid JSON responses to `ServiqUnavailableException` (502); logs omit upstream response bodies, request URLs and exception text. Mocked unit tests cover timeout, network, and HTTP errors.
- Authentication uses bearer JWTs. `get_current_user` and `require_roles` live in `app/core/dependencies.py`; auth routes depend on this module without a circular import.
- Password hashing and verification use `pwdlib`'s recommended password hasher in `app/modules/auth/security.py`; JWTs are signed and verified using configured secret, algorithm, and expiry settings. Unit tests cover password verification, valid/invalid/expired tokens, active-user lookup, and role allow/deny behavior.
- RBAC: manager-only zones, client and driver administration; authenticated chatbot; parcel creation for managers/sender clients; parcel read/list/history for manager, sender client and driver; assignment/deletion manager-only; status changes manager/driver; metadata changes manager or owning sender. Sender and assigned-driver parcel ownership is checked in the service.
- `GET /public/colis/{id}/statut` is unauthenticated and returns only `id`, `statut`, `ville_destination`, and `updated_at`; missing parcels return 404. `Colis.updated_at` is included in the model and a follow-up Alembic migration.
- `requirements.txt` now declares application and migration dependencies; install and verify the pinned set in a clean environment.
- `README.md` documents project overview, prerequisites, environment setup, Docker Compose, Alembic, pytest, and API groups/roles.
- `.env.example` contains placeholder values only. `.gitignore` excludes `.env` files (while retaining `.env.example`), Python bytecode/cache, virtual environments, pytest and coverage artifacts, IDE files, and local DB/log files.
- `tests/test_auth_security.py` covers password hashes, JWT creation/decoding, malformed and expired tokens, missing/non-Bearer credentials, missing/inactive/active users, and role checks.
- `tests/test_smoke.py` covers registration/login/current-user auth, role denial (403), protected anonymous requests (401), sender/driver ownership denials (403), parcel lifecycle/history and public tracking payload/404 behavior.
- The Docker PostgreSQL service `smartlogi-postgres` and API service `smartlogi-api` were started/rebuilt. Migration reached `47a90d2cf311`; `alembic check` reported no new upgrade operations. The live PostgreSQL smoke check verified anonymous/manager health (`401`/`200`), login and `/auth/me` (`200`), parcel creation (`201`), status transition (`200`), persisted history (`cree`, `collecte`), and tracking (`200`/`404`). Temporary smoke-test records were removed afterward.
- The smoke verification used temporary manager credentials and did not require any real external Serviq credentials. Compose built successfully with a warning that the optional Buildx plugin is unavailable; the standard Docker builder completed the image build.

## Sprint backlog

| Epic | Status | Notes |
|---|---|---|
| 1. Foundation and data model | **Implemented — PostgreSQL verified** | API and PostgreSQL Compose services run; Alembic migration reaches the merged head; `alembic check` reports no model/schema drift. |
| 2. Reference modules | **Implemented — live smoke verified** | CRUD modules are present; PostgreSQL-backed zone, sender, recipient and parcel creation were exercised in live smoke verification. |
| 3. Core logistics | **Implemented — live smoke verified** | Parcel creation and status transition wrote initial and transition history rows; public tracking returned the restricted payload and a 404 for an unknown parcel. |
| 4. Chatbot integration | **Implemented — error mapping unit tested** | Timeout/network/HTTP failures are converted to controlled 502 application errors; tests verify upstream response body and credentials are not logged. |
| 5. Authentication and RBAC | **Implemented — test suite passing** | `get_current_user` and `require_roles` are centralized in `app/core/dependencies.py`; auth router imports do not form a dependency cycle. Role rules cover zones, client/driver administration, chatbot, parcel operations and public tracking. Sender/assigned-driver access is checked by `ColisService`; manager/driver account provisioning remains a product workflow concern. |
| 6. QA and delivery preparation | **Implemented — verification passed** | `pytest --collect-only -q`: 21 tests collected; `pytest -q`: 21 passed with no warnings. README and ignore rules are in place. |

## Foundation checklist

- [x] Pydantic Settings class and application settings are present in `app/core/config.py`.
- [x] SQLAlchemy engine, session factory, declarative `Base`, and `get_db` dependency are present in `app/core/database.py`.
- [x] Shared application exceptions and FastAPI handlers are present in `app/core/exceptions.py`.
- [x] Basic Python logging setup is present in `app/core/logging.py`.
- [x] FastAPI application, health endpoint, and startup log are present in `app/main.py`.
- [x] Principal delivery ORM models, relationships, and parcel enums are present.
- [x] Alembic configuration/environment and an initial schema migration are present.
- [x] Add a project dependency manifest (`requirements.txt`); clean-environment installation remains unverified.
- [x] Verify Docker API startup and manager-protected `GET /health` against PostgreSQL.
- [x] Import all ORM models together and verify SQLAlchemy metadata/relationships through app startup and `alembic check`.
- [x] Apply Alembic migrations against Docker PostgreSQL and confirm `Colis.updated_at`, tables and indexes.
- [x] Register feature routers in the application.
- [x] Centralize JWT user resolution and role checking in `app/core/dependencies.py` and confirm test modules collect.
- [x] Apply role restrictions to protected routes; public application endpoints are registration, login and parcel tracking.
- [x] Scope parcel creation, listing, reading, history, metadata updates and driver status changes to the authenticated user's applicable ownership.
- [x] Add the public tracking route with a non-sensitive response and 404 behavior.
- [x] Add unit coverage for password hashing, JWT validity/expiry, current-user resolution, and `require_roles`.
- [x] Mock and verify Serviq timeout/network/HTTP exception mapping and non-sensitive logging.
- [x] Populate `.gitignore`, provide placeholder-only `.env.example`, and document setup/run/API workflows in `README.md`.
- [x] Replace deprecated Starlette 422 constants.
- [x] Verify `pytest --collect-only -q` and `pytest -q` (21 collected; 21 passed, no warnings).

## Next step

Remaining product/release work: define a manager/driver account-provisioning workflow, verify against a production-like PostgreSQL deployment if required, and install Docker Buildx to remove the optional Compose builder warning.

## Business-rule acceptance checks

- Creating a parcel in `cree` creates its matching `HistoriqueLivraison` row within the same transaction and logs the event.
- A valid parcel status transition creates a history row and logs the event atomically; invalid transitions are rejected.
- Driver assignment validates that the driver's zone matches the parcel's zone.
- List endpoints support pagination, sorting, keyword search, and the available module filters; confirm required filter coverage during QA.
- Routers contain no business logic; repositories contain persistence operations only; ORM-to-schema conversion is explicit in each module's `_mapper.py`.
- `.env` is ignored by Git and `.env.example` contains placeholder values only.
