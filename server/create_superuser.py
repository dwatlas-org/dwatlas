"""Command-line script to create first superuser
Also creates the superuser role if required
"""

import argparse

from sqlmodel import select

from api.user.database import Session, sqlite_engine
from api.user.models import Role, UserCreate
from api.user.service import DuplicateUserEmailError, create_user

parser = argparse.ArgumentParser(
    description="Create a superuser for DeliveryWorkerAtlas"
)
parser.add_argument("email", type=str, help="E-mail address used to login")
parser.add_argument("password", type=str, help="password used to login")
parser.add_argument("--username", type=str, help="username")
parser.add_argument("--full_name", type=str, help="full name of the user")
parser.add_argument("--disabled", type=bool, help="false makes the account inactive")


def create_role(session: Session) -> Role:
    statement = select(Role).where(Role.name == "superuser")
    role = session.exec(statement).first()
    if not role:
        role = Role(name="superuser")
        session.add(role)
        session.commit()
    else:
        print("[INFO] superuser role already exists")
    return role


def create_superuser(data: UserCreate, superuser_role: Role, session: Session):
    try:
        user = create_user(data, session)
        user.roles.append(superuser_role)
        session.add(user)
        session.commit()
    except DuplicateUserEmailError:
        print("[ERROR] user with that email already exists")


def main():
    args = vars(parser.parse_args())
    email = args["email"]
    password = args["password"]
    user = UserCreate(email=email, password=password)
    with Session(sqlite_engine) as session:
        superuser_role = create_role(session)
        create_superuser(user, superuser_role, session)


if __name__ == "__main__":
    main()
