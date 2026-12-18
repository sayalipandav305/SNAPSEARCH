import uuid

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.db.mongo import get_database


def test_authentication_flow():
    email = f"smoke-{uuid.uuid4().hex}@example.invalid"
    password = "SnapSearch-Test-Password-2026!"

    with TestClient(app) as client:
        try:
            registration = client.post(
                "/api/v1/auth/register",
                json={"email": email, "password": password}
            )

            assert registration.status_code == 201, registration.text
            assert "password" not in registration.json()

            login = client.post(
                "/api/v1/auth/login",
                json={"email": email, "password": password}
            )

            assert login.status_code == 200, login.text
            token = login.json()["access_token"]

            profile = client.get(
                "/api/v1/auth/me",
                headers={"Authorization": f"Bearer {token}"}
            )

            assert profile.status_code == 200, profile.text
            assert profile.json()["email"] == email

            print("Registration: PASSED")
            print("Login: PASSED")
            print("JWT authentication: PASSED")
            print("Protected profile: PASSED")

        finally:
            get_database()["users"].delete_one({"email": email})
            print("Temporary test account cleaned up.")
