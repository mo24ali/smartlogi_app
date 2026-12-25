## it uses the TestClient, an isolated SQLite test DB via get_db
from collections.abc import Generator
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.modules.chatbot.client import ServiqClient, ServiqUnavailableException
from app.modules.auth.models import UserRole, Utilisateur
from app.modules.auth.security import create_access_token
from app.modules.colis.service import ColisService
from app.core.dependencies import ForbiddenException


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    db = TestingSessionLocal()
    manager = Utilisateur(
        email="rbac.manager@example.com",
        password_hash="test-only",
        role=UserRole.GESTIONAIRE,
        is_active=True,
    )
    db.add(manager)
    db.commit()
    db.refresh(manager)
    manager_token = create_access_token(manager.id, manager.role.value)
    db.close()

    # Default mock for Serviq HTTP client (override per test as needed)
    monkeypatch.setattr(
        ServiqClient,
        "send_message",
        lambda self, payload: {
            "reply": "Votre colis est en cours de traitement.",
            "session_id": payload.get("session_id") or "smoke-session",
        },
    )

    with TestClient(app) as test_client:
        test_client.headers["Authorization"] = f"Bearer {manager_token}"
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_health_and_openapi(client: TestClient) -> None:
    health = client.get("/health")
    assert health.status_code == 200

    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    paths = openapi.json()["paths"]
    for prefix in ("/zones", "/clients/expediteurs", "/clients/destinataires", "/livreurs", "/colis", "/public/colis", "/chatbot/message", "/auth"):
        assert any(path.startswith(prefix) for path in paths), f"Missing route prefix: {prefix}"


def test_auth_register_login_and_me(client: TestClient) -> None:
    registered = client.post(
        "/auth/register",
        json={
            "email": "auth.smoke@example.com",
            "password": "correct-horse-battery-staple",
            "nom": "El Amrani",
            "prenom": "Youssef",
            "telephone": "+212600000010",
            "adresse": "Safi",
        },
    )
    assert registered.status_code == 201, registered.text
    user = registered.json()
    assert user["is_active"] is True
    assert user["role"] == "CLIENT_EXPEDITEUR"
    assert "password_hash" not in user

    logged_in = client.post(
        "/auth/login",
        json={"email": "auth.smoke@example.com", "password": "correct-horse-battery-staple"},
    )
    assert logged_in.status_code == 200, logged_in.text
    token = logged_in.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200, me.text
    assert me.json()["id"] == user["id"]


def test_rbac_rejects_anonymous_and_client_admin_access(client: TestClient) -> None:
    client.headers.pop("Authorization", None)
    anonymous = client.get("/zones")
    assert anonymous.status_code == 401

    registered = client.post(
        "/auth/register",
        json={
            "email": "rbac.client@example.com",
            "password": "correct-horse-battery-staple",
            "nom": "Test",
            "prenom": "Client",
            "telephone": "+212600000011",
            "adresse": "Safi",
        },
    )
    assert registered.status_code == 201, registered.text
    login = client.post(
        "/auth/login",
        json={"email": "rbac.client@example.com", "password": "correct-horse-battery-staple"},
    )
    assert login.status_code == 200, login.text
    client_token = login.json()["access_token"]

    forbidden = client.get("/zones", headers={"Authorization": f"Bearer {client_token}"})
    assert forbidden.status_code == 403

    anonymous_colis = client.get("/colis")
    assert anonymous_colis.status_code == 401
    anonymous_chat = client.post("/chatbot/message", json={"message": "hello"})
    assert anonymous_chat.status_code == 401


def test_parcel_owner_check_rejects_other_sender_and_driver() -> None:
    service = ColisService(db=None)  # ownership check does not access persistence
    parcel = SimpleNamespace(idclientexpediteur=10, idlivreur=20)
    other_sender = SimpleNamespace(role=UserRole.CLIENT_EXPEDITEUR, client_expediteur_id=11, livreur_id=None)
    other_driver = SimpleNamespace(role=UserRole.LIVREUR, client_expediteur_id=None, livreur_id=21)
    with pytest.raises(ForbiddenException):
        service._check_owner(parcel, other_sender)
    with pytest.raises(ForbiddenException):
        service._check_owner(parcel, other_driver)


def test_end_to_end_parcel_rules_and_atomic_history(client: TestClient) -> None:
    zone_a = client.post("/zones", json={"nom": "Safi Centre", "code_postal": "46000"})
    assert zone_a.status_code == 201
    zone_a_id = zone_a.json()["id"]

    zone_b = client.post("/zones", json={"nom": "Marrakech Gueliz", "code_postal": "40000"})
    assert zone_b.status_code == 201
    zone_b_id = zone_b.json()["id"]

    exp = client.post(
        "/clients/expediteurs",
        json={
            "nom": "El Amrani",
            "prenom": "Youssef",
            "email": "youssef.smoke@example.com",
            "telephone": "+212600000001",
            "adresse": "Av. Zerktouni, Safi",
        },
    )
    assert exp.status_code == 201

    dest = client.post(
        "/clients/destinataires",
        json={
            "nom": "Bennani",
            "prenom": "Salma",
            "email": "salma.smoke@example.com",
            "telephone": "+212600000002",
            "adresse": "Rue Ibn Khaldoun, Safi",
        },
    )
    assert dest.status_code == 201

    livreur_a = client.post(
        "/livreurs",
        json={
            "nom": "Chraibi",
            "prenom": "Mehdi",
            "telephone": "+212600000003",
            "vehicule": "Moto 125cc",
            "id_zone": zone_a_id,
        },
    )
    assert livreur_a.status_code == 201

    livreur_b = client.post(
        "/livreurs",
        json={
            "nom": "Tazi",
            "prenom": "Karim",
            "telephone": "+212600000004",
            "vehicule": "Fourgon",
            "id_zone": zone_b_id,
        },
    )
    assert livreur_b.status_code == 201

    # 1. Create parcel -> initial 'cree' history row created atomically
    colis_resp = client.post(
        "/colis",
        json={
            "description": "Colis test smoke",
            "poids": 1.8,
            "priorite": "normale",
            "villedestination": "Safi",
            "idclientexpediteur": exp.json()["id"],
            "iddestinataire": dest.json()["id"],
            "idzone": zone_a_id,
            "commentaire_initial": "Creation smoke",
        },
    )
    assert colis_resp.status_code == 201
    colis = colis_resp.json()
    colis_id = colis["id"]
    assert colis["statut"] == "cree"
    assert len(colis["historiques"]) == 1
    assert colis["historiques"][0]["statut"] == "cree"

    public_status = client.get(f"/public/colis/{colis_id}/statut")
    assert public_status.status_code == 200, public_status.text
    assert public_status.json()["ville_destination"] == "Safi"
    assert set(public_status.json()) == {"id", "statut", "ville_destination", "updated_at"}
    assert client.get("/public/colis/99999/statut").status_code == 404

    # 2. Driver zone mismatch must be rejected
    bad_assign = client.patch(f"/colis/{colis_id}/livreur", json={"idlivreur": livreur_b.json()["id"]})
    assert bad_assign.status_code in (400, 422)

    # 3. Matching zone driver succeeds
    ok_assign = client.patch(f"/colis/{colis_id}/livreur", json={"idlivreur": livreur_a.json()["id"]})
    assert ok_assign.status_code == 200
    assert ok_assign.json()["idlivreur"] == livreur_a.json()["id"]

    # 4. Invalid transition (cree -> livre) rejected
    bad_status = client.patch(f"/colis/{colis_id}/statut", json={"statut": "livre"})
    assert bad_status.status_code in (400, 422)

    # 5. Valid transition (cree -> collecte) appends history
    ok_status = client.patch(
        f"/colis/{colis_id}/statut",
        json={"statut": "collecte", "commentaire": "Collecte OK"},
    )
    assert ok_status.status_code == 200
    assert ok_status.json()["statut"] == "collecte"

    hist = client.get(f"/colis/{colis_id}/historique")
    assert hist.status_code == 200
    assert [row["statut"] for row in hist.json()] == ["cree", "collecte"]

    # 6. List filters, pagination, search, sorting
    listed = client.get(f"/colis?page=1&size=10&statut=collecte&idzone={zone_a_id}&search=smoke&sort_by=id&sort_dir=desc")
    assert listed.status_code == 200
    assert listed.json()["total"] == 1


def test_chatbot_success_and_controlled_failure(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    ok = client.post("/chatbot/message", json={"message": "Ou en est mon colis ?", "session_id": "s-1"})
    assert ok.status_code == 200
    assert ok.json()["provider"] == "serviq"

    def fail_send(self: ServiqClient, payload: dict) -> dict:
        raise ServiqUnavailableException("Service Serviq indisponible")

    monkeypatch.setattr(ServiqClient, "send_message", fail_send)
    down = client.post("/chatbot/message", json={"message": "Ping"})
    assert down.status_code in (400, 422, 502, 504)
