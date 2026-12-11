from collections.abc import Iterator

import bcrypt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session, sessionmaker

from database import get_db
from main import app
from users_table import Base, User


@pytest.fixture
def client(tmp_path) -> Iterator[TestClient]:
    engine = create_engine(
        URL.create("sqlite", database=str(tmp_path / "test.sqlite")),
        connect_args={"check_same_thread": False},
    )
    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Iterator[Session]:
        with testing_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    password_hash = bcrypt.hashpw(b"test-password", bcrypt.gensalt()).decode("utf-8")
    with testing_session() as session:
        session.add_all(
            [
                User(username="admin", password=password_hash, role="admin"),
                User(username="user", password=password_hash, role="user"),
            ]
        )
        session.commit()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def login(client: TestClient, username: str = "admin", password: str = "test-password") -> str:
    response = client.post(
        "/login",
        json={"username": username, "password": password},
    )

    return response


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("admin", "test-password"),
        ("user", "test-password"),
    ],
)
def test_login_returns_access_token_for_valid_credentials(client: TestClient, username, password) -> None:
    response = login(client, username, password)

    data = response.json()

    assert response.status_code == 200
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("admin", "wrong-password"),
        ("unknown-user", "test-password"),
    ],
)
def test_login_rejects_invalid_credentials(
    client: TestClient,
    username: str,
    password: str,
) -> None:
    response = login(client, username, password)
    assert response.json() == {'detail': 'Invalid credentials'}
    assert response.status_code == 401


@pytest.mark.parametrize(
    ("username", "password", "role"),
    [
        ("new-user", "new-password1", "user"),
        ("new-admin", "new-password2", "admin"),
    ],
)
def test_admin_can_create_user(client: TestClient, username, password, role) -> None:
    response = login(client)
    token = response.json()["access_token"]

    response = client.post(
        "/users",
        headers={"Authorization": f"Bearer {token}"},
        json={"username": username, "password": password, "role": role},
    )

    assert response.status_code == 201
    assert type(response.json()["id"]) is int
    assert response.json()["username"] == username
    assert response.json()["role"] == role

    login_response = client.post(
        "/login",
        json={"username": username, "password": password},
    )
    assert login_response.status_code == 200


def test_non_admin_cannot_create_user(client: TestClient) -> None:
    response = login(client, username="user")
    token = response.json()["access_token"]

    response = client.post(
        "/users",
        headers={"Authorization": f"Bearer {token}"},
        json={"username": "unauthorized-user", "password": "new-password"},
    )

    assert response.status_code == 403
    assert response.json() == {'detail': 'Admin role required'}


@pytest.mark.parametrize(
    ("username", "password", "role"),
    [
        ("user", "test-password", "user"),
        ("admin", "test-password", "admin"),
    ],
)
def test_user_details_returns_payload_for_valid_token(client: TestClient, username, password, role) -> None:
    response = login(client, username, password)
    token = response.json()["access_token"]

    response = client.get(
        "/user_details",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["sub"] == username
    assert response.json()["role"] == role
    assert "iat" in response.json()
    assert "exp" in response.json()


def test_user_details_rejects_missing_token(client: TestClient) -> None:
    response = client.get("/user_details")
    assert response.status_code == 401
