from fastapi import status
from fastapi.testclient import TestClient

from api.auth.service import create_access_token
from api.user.models import User


def test_is_superuser(client: TestClient, superuser: User, basepath: str):
    token = create_access_token({"sub": superuser.email})
    client.cookies = {"access_token": token}

    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_200_OK


def test_is_not_superuser(client: TestClient, user: User, basepath: str):
    token = create_access_token({"sub": user.email})
    client.cookies = {"access_token": token}

    response = client.get(f"{basepath}/user/all/")
    assert response.status_code == status.HTTP_403_FORBIDDEN
