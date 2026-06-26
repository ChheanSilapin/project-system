from pathlib import Path
import sys
import sqlalchemy as sa

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.database.core import SessionLocal


def main(role_name: str = "user") -> None:
    with SessionLocal() as session:
        row = session.execute(sa.text("SELECT id, name FROM roles WHERE name = :n"), {"n": role_name}).first()
        if not row:
            print("role not found")
            return
        rid, name = row[0], row[1]
        print("role:", rid, name)
        rows = session.execute(sa.text(
            "SELECT p.name FROM permissions p JOIN role_permissions rp ON rp.permission_id = p.id WHERE rp.role_id = :rid"
        ), {"rid": rid}).scalars().all()
        print("perm count:", len(rows))
        print(sorted([r for r in rows if r]))


if __name__ == "__main__":
    rn = sys.argv[1] if len(sys.argv) > 1 else "user"
    main(rn)

