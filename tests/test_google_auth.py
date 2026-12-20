
import pytest
from bson import ObjectId
from fastapi.testclient import TestClient
from pymongo.errors import DuplicateKeyError
from unittest.mock import MagicMock

from backend.app.api import auth
from backend.app.main import app


GOOGLE_AUTH_URL = "/api/v1/auth/google"


@pytest.fixture
def google_auth_client(monkeypatch):
    repository = MagicMock()

    google_payload = {
        "sub": "google-user-123",
        "email": "sayali@example.com",
        "email_verified": True,
    }

    monkeypatch.setattr(
        auth.settings,
        "google_client_id",
        "test-google-client-id",
    )

    monkeypatch.setattr(
        auth,
        "UserRepository",
        lambda: repository,
    )

    monkeypatch.setattr(
        auth,
        "create_access_token",
        lambda user_id: "test-access-token",
    )

    def set_google_payload(payload):
        monkeypatch.setattr(
            auth.id_token,
            "verify_oauth2_token",
            lambda *args, **kwargs: payload,
        )

    set_google_payload(google_payload)

    with TestClient(app) as client:
        yield client, repository, set_google_payload


def make_google_user(
    email="sayali@example.com",
    google_id="google-user-123",
    is_active=True,
):
    return {
        "_id": ObjectId(),
        "email": email,
        "google_id": google_id,
        "password_hash": None,
        "is_active": is_active,
        "role": "user",
    }


def test_google_registration_creates_new_user(google_auth_client):
    client, repository, _ = google_auth_client

    user = make_google_user()

    repository.find_by_google_id.side_effect = [None, user]
    repository.find_by_email.return_value = None

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["access_token"] == "test-access-token"
    assert data["token_type"] == "bearer"
    assert data["is_new_user"] is True
    assert data["email"] == "sayali@example.com"

    repository.create_google_user.assert_called_once_with(
        email="sayali@example.com",
        google_id="google-user-123",
    )


def test_google_login_returns_existing_user(google_auth_client):
    client, repository, _ = google_auth_client

    user = make_google_user()

    repository.find_by_google_id.return_value = user

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["access_token"] == "test-access-token"
    assert data["is_new_user"] is False
    assert data["email"] == "sayali@example.com"

    repository.create_google_user.assert_not_called()
    repository.find_by_email.assert_not_called()


def test_google_login_rejects_invalid_token(
    google_auth_client,
    monkeypatch,
):
    client, repository, _ = google_auth_client

    monkeypatch.setattr(
        auth.id_token,
        "verify_oauth2_token",
        MagicMock(side_effect=ValueError("Invalid token")),
    )

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "invalid-token"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid Google authentication token."
    )

    repository.find_by_google_id.assert_not_called()


def test_google_login_rejects_unverified_email(google_auth_client):
    client, repository, set_google_payload = google_auth_client

    set_google_payload({
        "sub": "google-user-123",
        "email": "sayali@example.com",
        "email_verified": False,
    })

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Google account email is not verified."
    )

    repository.find_by_google_id.assert_not_called()


def test_google_login_rejects_missing_google_identity(
    google_auth_client,
):
    client, repository, set_google_payload = google_auth_client

    set_google_payload({
        "email": "sayali@example.com",
        "email_verified": True,
    })

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 401
    repository.find_by_google_id.assert_not_called()


def test_google_login_rejects_existing_password_account(
    google_auth_client,
):
    client, repository, _ = google_auth_client

    repository.find_by_google_id.return_value = None
    repository.find_by_email.return_value = {
        "_id": ObjectId(),
        "email": "sayali@example.com",
        "password_hash": "existing-password-hash",
        "is_active": True,
    }

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 409

    repository.create_google_user.assert_not_called()


def test_google_login_rejects_inactive_google_account(
    google_auth_client,
):
    client, repository, _ = google_auth_client

    user = make_google_user(is_active=False)
    repository.find_by_google_id.return_value = user

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "This account is inactive."

    repository.create_google_user.assert_not_called()


def test_google_login_requires_client_id(
    google_auth_client,
    monkeypatch,
):
    client, repository, _ = google_auth_client

    monkeypatch.setattr(
        auth.settings,
        "google_client_id",
        "",
    )

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Google authentication is not configured."
    )

    repository.find_by_google_id.assert_not_called()


def test_google_registration_handles_duplicate_key_race(
    google_auth_client,
):
    client, repository, _ = google_auth_client

    repository.find_by_google_id.side_effect = [None, None]
    repository.find_by_email.return_value = None
    repository.create_google_user.side_effect = DuplicateKeyError(
        "Duplicate Google account"
    )

    response = client.post(
        GOOGLE_AUTH_URL,
        json={"id_token": "valid-google-token"},
    )

    assert response.status_code == 409

    repository.create_google_user.assert_called_once()

