import argparse
import os
import sys
from pathlib import Path

# Make 'src' importable
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

from faker import Faker
from sqlalchemy import select

from src.database.core import create_db, SessionLocal
from src.entities.client import Client


def email_unique(session, faker: Faker) -> str:
    # Try Faker unique then fallback to incremental suffix if collision in DB
    for _ in range(10):
        email = faker.unique.email()
        exists = session.execute(select(Client).where(Client.email == email)).scalar_one_or_none()
        if not exists:
            return email
    base = faker.user_name() + "@example.com"
    i = 1
    while True:
        email = f"{base.split('@')[0]}+{i}@example.com"
        exists = session.execute(select(Client).where(Client.email == email)).scalar_one_or_none()
        if not exists:
            return email
        i += 1


def seed_clients(count: int = 30) -> int:
    create_db()
    faker = Faker()
    created = 0
    with SessionLocal() as session:
        for _ in range(count):
            email = email_unique(session, faker)
            c = Client(
                name=faker.company(),  # Renamed from full_name
                description=faker.sentence(nb_words=12),
                email=email,
                phone=faker.phone_number()[:30],
            )
            session.add(c)
            created += 1
        if created:
            session.commit()
    return created


def main():
    parser = argparse.ArgumentParser(description="Seed clients")
    parser.add_argument("--count", type=int, default=30)
    args = parser.parse_args()
    n = seed_clients(count=args.count)
    print(f"Seeded {n} clients.")


if __name__ == "__main__":
    main()

