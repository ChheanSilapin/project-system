import argparse
import os
import sys
from pathlib import Path
import random

# Make 'src' importable
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

from sqlalchemy import select

from src.database.core import create_db, SessionLocal
from src.entities.project_assignment import ProjectAssignment
from src.entities.project import Project
from src.entities.developer import Developer


def seed_assignments(per_project_min: int = 0, per_project_max: int = 3) -> int:
    create_db()
    created = 0
    with SessionLocal() as session:
        project_ids = [int(r[0]) for r in session.execute(select(Project.id)).all()]
        developer_ids = [int(r[0]) for r in session.execute(select(Developer.id)).all()]
        if not project_ids or not developer_ids:
            return 0
        for pid in project_ids:
            k = random.randint(max(0, per_project_min), max(per_project_min, per_project_max))
            if k == 0:
                continue
            chosen = set(random.sample(developer_ids, k=min(k, len(developer_ids))))
            # Existing
            existing = set(
                int(r[0])
                for r in session.execute(
                    select(ProjectAssignment.developer_id).where(ProjectAssignment.project_id == pid)
                ).all()
            )
            to_add = chosen - existing
            for did in to_add:
                session.add(ProjectAssignment(project_id=pid, developer_id=int(did)))
                created += 1
        if created:
            session.commit()
    return created


def main():
    parser = argparse.ArgumentParser(description="Seed project assignments")
    parser.add_argument("--per-project-min", type=int, default=0)
    parser.add_argument("--per-project-max", type=int, default=3)
    args = parser.parse_args()
    n = seed_assignments(per_project_min=args.per_project_min, per_project_max=args.per_project_max)
    print(f"Seeded {n} assignments.")


if __name__ == "__main__":
    main()

