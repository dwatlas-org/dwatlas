import datetime

from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from api.auth.service import create_access_token
from api.user.models import User
from api.user.service import verify_password


def test_api_update_user_uauthenticated(
    client: TestClient, user: User, username: str, basepath: str
):
    # Update User
    new_username = username
    response = client.patch(
        f"{basepath}/user/update/1", json={"username": new_username}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_update_user_self(
    client: TestClient, user: User, username: str, basepath: str
):
    datetime_format = "%Y-%m-%dT%H:%M:%S.%f"
    updated_old = user.updated.replace(tzinfo=datetime.UTC)

    token = create_access_token({"sub": user.email})

    # Update User
    new_username = username
    client.cookies = {"access_token": token}
    response = client.patch(
        f"{basepath}/user/update/1", json={"username": new_username}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"]
    assert data["username"] == new_username
    assert data["email"] == user.email
    assert data["full_name"] == user.full_name
    assert (
        datetime.datetime.strptime(data["updated"], datetime_format).replace(
            tzinfo=datetime.UTC
        )
        > updated_old
    )

    # Check user
    response = client.get(f"{basepath}/auth/me")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"]
    assert data["username"] == new_username
    assert data["email"] == user.email
    assert data["full_name"] == user.full_name
    assert (
        datetime.datetime.strptime(data["updated"], datetime_format).replace(
            tzinfo=datetime.UTC
        )
        > updated_old
    )


def test_api_update_user_notsuperuserorself(
    client: TestClient, user: User, second_user: User, username: str, basepath: str
):
    # Scenario: User tries to update second user

    token = create_access_token({"sub": user.email})

    # Update User
    new_username = username
    client.cookies = {"access_token": token}
    response = client.patch(
        f"{basepath}/user/update/{second_user.id}", json={"username": new_username}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_api_update_user_superuser(
    client: TestClient,
    user: User,
    username: str,
    basepath: str,
    valid_token_superuser: str,
):
    datetime_format = "%Y-%m-%dT%H:%M:%S.%f"
    updated_old = user.updated.replace(tzinfo=datetime.UTC)

    # Update User
    new_username = username
    client.cookies = {"access_token": valid_token_superuser}
    response = client.patch(
        f"{basepath}/user/update/1", json={"username": new_username}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"]
    assert data["username"] == new_username
    assert data["email"] == user.email
    assert data["full_name"] == user.full_name
    assert (
        datetime.datetime.strptime(data["updated"], datetime_format).replace(
            tzinfo=datetime.UTC
        )
        > updated_old
    )

    # Check user
    response = client.get(f"{basepath}/user/1")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"]
    assert data["username"] == new_username
    assert data["email"] == user.email
    assert data["full_name"] == user.full_name
    assert (
        datetime.datetime.strptime(data["updated"], datetime_format).replace(
            tzinfo=datetime.UTC
        )
        > updated_old
    )


def test_api_update_user_password_hash_unauthenticated(
    client: TestClient,
    session: Session,
    user: User,
    password: str,
    basepath: str,
    valid_token_superuser: str,
):
    # Update User
    new_password = password
    response = client.patch(
        f"{basepath}/user/update/1", json={"password": new_password}
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_update_user_password_hash_self(
    client: TestClient, session: Session, user: User, password: str, basepath: str
):

    token = create_access_token({"sub": user.email})

    # Update User
    new_password = password
    client.cookies = {"access_token": token}
    response = client.patch(
        f"{basepath}/user/update/{user.id}", json={"password": new_password}
    )
    assert response.status_code == status.HTTP_200_OK

    user = session.get(User, user.id)
    assert verify_password(new_password, user.hashed_password)


def test_api_update_user_password_hash_notsuperuserorself(
    client: TestClient,
    session: Session,
    user: User,
    second_user: User,
    password: str,
    basepath: str,
):

    # Scenario: User tries to update second user
    token = create_access_token({"sub": user.email})

    # Update User
    new_password = password
    client.cookies = {"access_token": token}
    response = client.patch(
        f"{basepath}/user/update/{second_user.id}", json={"password": new_password}
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_api_update_user_password_hash_superuser(
    client: TestClient,
    session: Session,
    user: User,
    password: str,
    basepath: str,
    valid_token_superuser: str,
):
    # Update User
    new_password = password
    client.cookies = {"access_token": valid_token_superuser}
    response = client.patch(
        f"{basepath}/user/update/1", json={"password": new_password}
    )
    assert response.status_code == status.HTTP_200_OK

    user = session.get(User, 1)
    assert verify_password(new_password, user.hashed_password)


def test_api_update_user_duplicate_email_superuser(
    client: TestClient,
    user: User,
    second_user: User,
    basepath: str,
    valid_token_superuser: str,
):
    client.cookies = {"access_token": valid_token_superuser}
    response = client.patch(
        f"{basepath}/user/update/1", json={"email": second_user.email}
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
