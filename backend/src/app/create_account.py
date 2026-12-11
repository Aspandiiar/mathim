"""Provision a presenter when public registration is closed."""
from getpass import getpass

from app.db.database import SessionLocal
from app.schemas.user import UserCreate
from app.services.auth_service import create_user, get_user_by_email


def main():
    data = UserCreate(email=input("Presenter email: ").strip(), password=getpass("Password: "))
    with SessionLocal() as db:
        if get_user_by_email(db, str(data.email)):
            raise SystemExit("This email already has an account")
        create_user(db, data)
    print("Presenter account created")


if __name__ == "__main__":
    main()
