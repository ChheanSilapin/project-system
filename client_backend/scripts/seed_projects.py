import argparse
import os
import sys
from pathlib import Path
import random
from datetime import timedelta, datetime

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
from src.entities.project import Project
from src.entities.client import Client
from src.entities.user import User


def seed_projects(count: int = 50) -> int:
    create_db()
    faker = Faker()
    created = 0
    with SessionLocal() as session:
        client_ids = [int(r[0]) for r in session.execute(select(Client.id)).all()]
        user_ids = [int(r[0]) for r in session.execute(select(User.id)).all()]

        # Build client assignment list to satisfy: some clients have 1 project, some have 2
        assignments: list[Optional[int]] = []
        if client_ids:
            base = min(count, len(client_ids))
            base_clients = random.sample(client_ids, k=base)
            assignments.extend(base_clients)
            remaining = count - base
            if remaining > 0:
                # allow at most 2 per client; choose from those with only 1 so far
                available = base_clients.copy()
                extra = min(remaining, len(available))
                assignments.extend(random.sample(available, k=extra))
                remaining -= extra
                # If still remaining beyond 2 per client bound, leave unassigned (client_id None)
                if remaining > 0:
                    assignments.extend([None] * remaining)
        else:
            assignments = [None] * count

        statuses = ["planned", "active", "paused", "completed"]
        
        for i in range(count):
            client_id = assignments[i] if i < len(assignments) else None
            project_name = faker.catch_phrase()[:200]
            description = faker.paragraph(nb_sentences=3)
            # Dates
            start_delta = random.randint(0, 360)
            start_at = (datetime.utcnow() - timedelta(days=start_delta)).date()
            if random.random() < 0.7:
                completed_delta = random.randint(0, max(0, 360 - start_delta))
                completed_at = (datetime.utcnow() - timedelta(days=completed_delta)).date()
                if completed_at < start_at:
                    completed_at = start_at
            else:
                completed_at = None

            # Random status
            status = random.choice(statuses)

            p = Project(
                client_id=client_id,
                project_name=project_name,
                description=description,
                start_at=start_at,
                completed_at=completed_at,  # Renamed from done_at
                status=status,
                user_id=(random.choice(user_ids) if user_ids else None),
            )
            session.add(p)
            created += 1
        if created:
            session.commit()
    return created


def main():
    parser = argparse.ArgumentParser(description="Seed projects")
    parser.add_argument("--count", type=int, default=50)
    args = parser.parse_args()
    n = seed_projects(count=args.count)
    print(f"Seeded {n} projects.")


if __name__ == "__main__":
    main()

