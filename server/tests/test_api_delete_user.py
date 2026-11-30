from fastapi import status
from fastapi.testclient import TestClient

from api.user.models import User


def test_api_delete_user_unauthenticated(client: TestClient, user: User, basepath: str):
    # Make sure there's a user
    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_api_delete_user(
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


def test_api_delete_user_notfound(client: TestClient, basepath: str):
    response = client.delete(f"{basepath}/user/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
