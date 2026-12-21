import os
import sys
import httpx

BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


def post(client: httpx.Client, path: str, payload: dict) -> dict:
    resp = client.post(f"{BASE_URL}{path}", json=payload)
    if resp.status_code >= 400:
        raise RuntimeError(f"POST {path} -> {resp.status_code}: {resp.text}")
    return resp.json()


def patch(client: httpx.Client, path: str, payload: dict) -> dict:
    resp = client.patch(f"{BASE_URL}{path}", json=payload)
    if resp.status_code >= 400:
        raise RuntimeError(f"PATCH {path} -> {resp.status_code}: {resp.text}")
    return resp.json()


def main() -> None:
    with httpx.Client(timeout=30.0) as client:
        health = client.get(f"{BASE_URL}/health")
        health.raise_for_status()

        zones_data = [
            {"nom": "Safi Centre", "code_postal": "46000"},
            {"nom": "Marrakech Gueliz", "code_postal": "40000"},
            {"nom": "Rabat Agdal", "code_postal": "10090"},
            {"nom": "Casablanca Maarif", "code_postal": "20330"},
        ]
        zones = [post(client, "/zones", z) for z in zones_data]

        expediteurs_data = [
            {
                "nom": "El Amrani",
                "prenom": "Youssef",
                "email": "youssef.amrani@example.com",
                "telephone": "+212600110001",
                "adresse": "Av. Zerktouni, Safi",
            },
            {
                "nom": "Bennani",
                "prenom": "Omar",
                "email": "omar.bennani@example.com",
                "telephone": "+212600110002",
                "adresse": "Bd Mohammed V, Marrakech",
            },
            {
                "nom": "Mansouri",
                "prenom": "Nadia",
                "email": "nadia.mansouri@example.com",
                "telephone": "+212600110003",
                "adresse": "Av. Fal Ould Oumeir, Rabat",
            },
        ]
        expediteurs = [post(client, "/clients/expediteurs", e) for e in expediteurs_data]

        destinataires_data = [
            {
                "nom": "Alami",
                "prenom": "Salma",
                "email": "salma.alami@example.com",
                "telephone": "+212600220001",
                "adresse": "Rue Ibn Khaldoun, Safi",
            },
            {
                "nom": "Fassi",
                "prenom": "Karim",
                "email": "karim.fassi@example.com",
                "telephone": "+212600220002",
                "adresse": "Av. Hassan II, Gueliz, Marrakech",
            },
            {
                "nom": "Idrissi",
                "prenom": "Imane",
                "email": "imane.idrissi@example.com",
                "telephone": "+212600220003",
                "adresse": "Rue Jean Jaures, Casablanca",
            },
        ]
        destinataires = [post(client, "/clients/destinataires", d) for d in destinataires_data]

        livreurs_data = [
            {"nom": "Chraibi", "prenom": "Mehdi", "telephone": "+212600330001", "vehicule": "Moto 125cc", "id_zone": zones[0]["id"]},
            {"nom": "Tazi", "prenom": "Rachid", "telephone": "+212600330002", "vehicule": "Fourgon", "id_zone": zones[1]["id"]},
            {"nom": "Ouali", "prenom": "Tariq", "telephone": "+212600330003", "vehicule": "Utilitaire", "id_zone": zones[2]["id"]},
            {"nom": "Zouhair", "prenom": "Amine", "telephone": "+212600330004", "vehicule": "Moto 250cc", "id_zone": zones[3]["id"]},
        ]
        livreurs = [post(client, "/livreurs", l) for l in livreurs_data]

        colis_specs = [
            ("Commande montre KRONO", 0.8, "express", "Safi", 0, 0, 0, 0, ["collecte", "en_stock"]),
            ("Pieces electroniques", 3.4, "normale", "Marrakech", 1, 1, 1, 1, ["collecte"]),
            ("Documents contractuels", 0.5, "urgente", "Rabat", 2, 2, 2, 2, []),
            ("Lot emballage cafe", 6.2, "normale", "Casablanca", 0, 2, 3, 3, ["collecte", "en_stock", "en_transit"]),
            ("Accessoires studio", 2.1, "normale", "Safi", 1, 0, 0, 0, []),
            ("Colis e-commerce #106", 1.2, "express", "Marrakech", 2, 1, 1, 1, ["collecte"]),
        ]

        created_colis = []
        for desc, poids, prio, ville, e_i, d_i, z_i, l_i, transitions in colis_specs:
            c = post(
                client,
                "/colis",
                {
                    "description": desc,
                    "poids": poids,
                    "priorite": prio,
                    "villedestination": ville,
                    "idclientexpediteur": expediteurs[e_i]["id"],
                    "iddestinataire": destinataires[d_i]["id"],
                    "idzone": zones[z_i]["id"],
                    "commentaire_initial": "Seed initial",
                },
            )
            patch(client, f"/colis/{c['id']}/livreur", {"idlivreur": livreurs[l_i]["id"]})
            for statut in transitions:
                c = patch(client, f"/colis/{c['id']}/statut", {"statut": statut, "commentaire": f"Seed -> {statut}"})
            created_colis.append(c)

        chat = post(
            client,
            "/chatbot/message",
            {
                "message": "Where is my order?",
                "session_id": "seed-check-1",
                "colis_id": created_colis[0]["id"],
                "context": {},
            },
        )

        print(
            f"Seeded: {len(zones)} zones, {len(expediteurs)} expediteurs, "
            f"{len(destinataires)} destinataires, {len(livreurs)} livreurs, {len(created_colis)} colis."
        )
        print(f"Chatbot check (colis_id={created_colis[0]['id']}): {chat.get('reply', '')[:120]}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        sys.exit(1)