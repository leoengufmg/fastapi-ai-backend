import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_auth_flow():
    email = f"user-{uuid.uuid4().hex}@example.com"
    password = "pass12345"

    with TestClient(app) as client:
        reg = client.post("/v1/auth/register", json={"email": email, "password": password})
        assert reg.status_code == 201

        login = client.post("/v1/auth/login", json={"email": email, "password": password})
        assert login.status_code == 200
        tokens = login.json()
        assert "access_token" in tokens
        assert "refresh_token" in tokens

        me = client.get(
            "/v1/auth/me", headers={"Authorization": f"Bearer {tokens['access_token']}"}
        )
        assert me.status_code == 200
        assert me.json()["email"] == email

        refresh = client.post("/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
        assert refresh.status_code == 200
        assert "access_token" in refresh.json()
