from fastapi import status
from fastapi.testclient import TestClient

from api.auth.service import create_access_token
from api.user.models import User


def test_api_delete_user_unauthenticated(client: TestClient, user: User, basepath: str):
    # Make sure there's a user
    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_delete_user_notsuperuserorself(
    client: TestClient, user: User, second_user: User, basepath: str
):

    # Scenario: User tries to delete second user
    token = create_access_token({"sub": user.email})
    client.cookies = {"access_token": token}

    # Delete second user
    response = client.delete(f"{basepath}/user/{second_user.id}")
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_api_delete_user_self(
    client: TestClient, user: User, basepath: str, valid_token_superuser: str
):
    # Make sure there are 2 users
    client.cookies = {"access_token": valid_token_superuser}
    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2  # don't forget the superuser

    token = create_access_token({"sub": user.email})
    client.cookies = {"access_token": token}

    # Delete user
    response = client.delete(f"{basepath}/user/{user.id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"ok": True}

    # Make sure there is only 1 user left
    client.cookies = {"access_token": valid_token_superuser}
    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1  # it's the superuser!

    # Make sure user gets rejected for not being authenticated when sending requests
    client.cookies = {"access_token": token}
    response = client.delete(f"{basepath}/user/{user.id}")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_delete_user_superuser(
    client: TestClient, user: User, basepath: str, valid_token_superuser: str
):
    # Make sure there's a user
    client.cookies = {"access_token": valid_token_superuser}
    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 2  # don't forget the superuser

    # Delete user
    response = client.delete(f"{basepath}/user/1")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == {"ok": True}

    # Make sure there's no user
    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1


def test_api_delete_user_notfound_superuser(
    client: TestClient, basepath: str, valid_token_superuser: str
):
    client.cookies = {"access_token": valid_token_superuser}
    response = client.delete(f"{basepath}/user/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
