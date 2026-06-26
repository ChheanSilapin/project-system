from pathlib import Path
import sys

# Ensure src is importable
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.database.core import SessionLocal
from src.entities.user import User
from src.auth.service import verify_password
from sqlalchemy import select


def main():
    with SessionLocal() as session:
        user = session.execute(select(User).where(User.user_name == 'admin')).scalar_one_or_none()
        if not user:
            print('admin not found')
            return
        print('admin id:', user.id)
        print('hash prefix:', user.password_hash[:20])
        for candidate in ['Admin123!', 'Password123!', 'Password123']:
            print(candidate, '->', verify_password(candidate, user.password_hash))


if __name__ == '__main__':
    main()

