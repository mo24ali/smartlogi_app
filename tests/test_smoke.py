## it uses the TestClient, an isolated SQLite test DB via get_db
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.modules.chatbot.client import ServiqClient, ServiqUnavailableException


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
    for prefix in ("/zones", "/clients/expediteurs", "/clients/destinataires", "/livreurs", "/colis", "/chatbot/message", "/auth"):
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
