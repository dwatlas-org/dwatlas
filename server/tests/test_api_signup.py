from typing import Any

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from api.user.models import User


@pytest.mark.parametrize(
    "json, status_code, keys",
    (
        (
            {"email": "test@example.com", "password": "supersecurepassword"},
            status.HTTP_201_CREATED,
            [
                "username",
                "email",
                "full_name",
                "disabled",
                "id",
                "created",
                "updated",
                "last_login",
            ],
        ),
        (
            {"password": "supersecurepassword"},
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            [],
        ),
        ({"email": "test@example.com"}, status.HTTP_422_UNPROCESSABLE_CONTENT, []),
    ),
)
def test_api_signup(
    json: dict[str, Any],
    status_code: int,
    keys: list[str],
    client: TestClient,
    basepath: str,
    valid_token_superuser: str,
):
    client.cookies = {"access_token": valid_token_superuser}
    response = client.post(
        f"{basepath}/user/signup",
        json=json,
    )
    assert response.status_code == status_code
    data = response.json()
    for key in keys:
        assert key in data


def test_api_signup_random_userdata_unauthenticated(
    user_data: dict[str, str],
    client: TestClient,
    basepath: str,
    valid_token_superuser: str,
):
    response = client.post(
        f"{basepath}/user/signup",
        json={"email": user_data["email"], "password": user_data["password"]},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_signup_random_userdata_nosuperuser(
    user_data: dict[str, str], client: TestClient, basepath: str, valid_token: str
):
    client.cookies = {"access_token": valid_token}
    response = client.post(
        f"{basepath}/user/signup",
        json={"email": user_data["email"], "password": user_data["password"]},
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_api_signup_random_userdata(
    user_data: dict[str, str],
    client: TestClient,
    basepath: str,
    valid_token_superuser: str,
):
    client.cookies = {"access_token": valid_token_superuser}
    response = client.post(
        f"{basepath}/user/signup",
        json={"email": user_data["email"], "password": user_data["password"]},
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == user_data["email"]


def test_api_signup_duplicate_email(
    user: User, client: TestClient, basepath: str, valid_token_superuser: str
):
    client.cookies = {"access_token": valid_token_superuser}
    response = client.post(
        f"{basepath}/user/signup",
        json={"email": user.email, "password": "somepassword"},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
