import argparse
import os
import sys
from pathlib import Path
from typing import Set

from faker import Faker
from sqlalchemy.orm import Session
from sqlalchemy import select

# Make 'src' importable when running as a script
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Optionally load .env for DATABASE_URL
try:
    from dotenv import load_dotenv  # type: ignore

    load_dotenv()
except Exception:
    pass

from src.database.core import create_db, SessionLocal
from src.auth.service import get_password_hash
from src.entities.user import User
from src.entities.role import Role


def unique_username(faker: Faker, existing: Set[str]) -> str:
    # Generate a username and ensure uniqueness within this run
    for _ in range(10):
        candidate = faker.user_name()[:50]
        if candidate not in existing:
            return candidate
    # Fallback to deterministic pattern if faker collides
    suffix = 1
    base = faker.user_name()[:45]
    while True:
        candidate = f"{base}{suffix:05d}"[:50]
        if candidate not in existing:
            return candidate
        suffix += 1


def seed_users(count: int = 100, default_password: str = "Password123!", role_name: str = "user") -> None:
    create_db()  # ensure tables exist (safe if already created)
    faker = Faker()

    with SessionLocal() as session:
        # Ensure role exists by name
        role = session.execute(select(Role).where(Role.name == role_name)).scalar_one_or_none()
        if not role:
            role = Role(name=role_name)
            session.add(role)
            session.commit()
            session.refresh(role)
        role_id = role.id  # type: ignore

        # Fetch existing usernames; handle both Result and ScalarResult APIs
        _res = session.execute(select(User.user_name))
        existing_names = set(_res.scalars().all())

        created = 0
        batch = []
        for _ in range(count):
            uname = unique_username(faker, existing_names)
            existing_names.add(uname)
            user = User(
                user_name=uname,
                password_hash=get_password_hash(default_password),
                role_id=role_id,
                status="active",
            )
            batch.append(user)

        session.add_all(batch)
        session.commit()
        created = len(batch)

    print(f"Seeded {created} users with role='{role_name}' (role_id={role_id}).")


def main():
    parser = argparse.ArgumentParser(description="Seed users into the database")
    parser.add_argument("--count", type=int, default=100, help="Number of users to create (default: 100)")
    parser.add_argument(
        "--password", type=str, default="Password123!", help="Default password for all users"
    )
    parser.add_argument(
        "--role", type=str, default="user", help="Role name to ensure/use (default: user)"
    )
    args = parser.parse_args()

    seed_users(count=args.count, default_password=args.password, role_name=args.role)


if __name__ == "__main__":
    main()
