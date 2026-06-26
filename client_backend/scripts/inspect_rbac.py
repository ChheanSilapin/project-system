from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select
from src.database.core import SessionLocal
from src.entities.user import User
import sqlalchemy as sa


def main(username: str = "admin") -> None:
    with SessionLocal() as session:
        user = session.execute(select(User).where(User.user_name == username)).scalar_one_or_none()
        if not user:
            print("user not found")
            return
        print("user:", user.id, user.user_name, "role_id=", user.role_id)
        role_id = user.role_id
        if not role_id:
            print("no role_id")
            return
        role_row = session.execute(sa.text("SELECT id, name FROM roles WHERE id = :rid"), {"rid": role_id}).first()
        if not role_row:
            print("role not found")
            return
        print("role:", role_row[0], role_row[1])
        rows = session.execute(
            sa.text(
                "SELECT p.name FROM permissions p JOIN role_permissions rp ON rp.permission_id = p.id WHERE rp.role_id = :rid"
            ),
            {"rid": int(role_id)},
        ).scalars().all()
        print("perm count:", len(rows))
        print(sorted([r for r in rows if r]))


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "admin"
    main(arg)
