from pathlib import Path
import sys

# Ensure src available
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select
from src.database.core import SessionLocal
from src.entities.user import User
from src.auth.service import get_password_hash


def main(new_password: str = "Password123!") -> None:
    with SessionLocal() as session:
        user = session.execute(select(User).where(User.user_name == 'admin')).scalar_one_or_none()
        if not user:
            print('admin not found')
            return
        user.password_hash = get_password_hash(new_password)
        session.add(user)
        session.commit()
        print('admin password updated')


if __name__ == '__main__':
    pw = sys.argv[1] if len(sys.argv) > 1 else "Password123!"
    main(pw)

