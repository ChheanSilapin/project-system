import argparse
import os
import sys
from pathlib import Path
import random

from sqlalchemy import select, text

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

from src.database.core import create_db, SessionLocal
from src.entities.user import User
from src.entities.developer import Developer


POSITIONS = [
    "Backend Developer",
    "Frontend Developer",
    "Full Stack Developer",
    "Mobile Developer",
    "DevOps Engineer",
    "Data Engineer",
]


def seed_developers(count: int = 20) -> int:
    create_db()
    faker = Faker()
    created = 0
    with SessionLocal() as session:
        # Fetch available users to assign as creators
        rows = session.execute(text("SELECT id FROM users")).all()
        user_ids = [int(r[0]) for r in rows]
        if not user_ids:
            return 0
        for _ in range(count):
            uid = random.choice(user_ids)
            dev = Developer(
                owner_id=uid,  # Renamed from user_id
                name=faker.name(),  # Renamed from full_name
                position=random.choice(POSITIONS),
                description=faker.sentence(nb_words=10),
            )
            session.add(dev)
            created += 1
        if created:
            session.commit()
    return created


def main():
    parser = argparse.ArgumentParser(description="Seed developer profiles (creator is a random existing user)")
    parser.add_argument("--count", type=int, default=20, help="Max number of developers to create")
    args = parser.parse_args()
    n = seed_developers(count=args.count)
    print(f"Seeded {n} developers.")


if __name__ == "__main__":
    main()

