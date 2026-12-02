from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import jwt
from fastapi import Cookie, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from api.config import settings
from api.user.database import get_session
from api.user.models import Role, User
from api.user.service import get_user_email

from .models import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


class UnauthorizedError(HTTPException):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        status_code: int = status.HTTP_401_UNAUTHORIZED
        detail: str = "Could not validate credentials"
        headers: dict[str, str] = {"WWW-Authenticate": "Bearer"}
        super().__init__(status_code=status_code, detail=detail, headers=headers)


async def get_current_user(
    session: Annotated[Session, Depends(get_session)],
    access_token: Annotated[str | None, Cookie()] = None,
):
    try:
        payload = jwt.decode(
            access_token, settings.AUTH_SECRET_KEY, algorithms=[settings.AUTH_ALGORITHM]
        )
        email = payload.get("sub")
        if email is None:
            raise UnauthorizedError
        token_data = TokenData(email=email)
    except jwt.InvalidTokenError:
        raise UnauthorizedError
    user = get_user_email(email=token_data.email, session=session)
    if user is None:
        raise UnauthorizedError
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )
    return current_user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.AUTH_SECRET_KEY, algorithm=settings.AUTH_ALGORITHM
    )
    return encoded_jwt


def has_role(required_roles: list[Role]):
    async def role_checker(current_user: User = Depends(get_current_active_user)):
        for role in required_roles:
            if role not in [role.name for role in current_user.roles]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role {role} required",
                )
        return current_user

    return role_checker


async def is_superuser_or_self(
    current_active_user: Annotated[User, Depends(get_current_active_user)],
    session: Annotated[Session, Depends(get_session)],
    user_id: int,
):
    is_superuser: bool = False
    user = session.get(User, user_id)
    for role in [role.name for role in current_active_user.roles]:
        if role == "superuser":
            is_superuser = True
    if is_superuser or user is current_active_user:
        return current_active_user
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role superuser required",
        )


is_superuser = has_role(["superuser"])
