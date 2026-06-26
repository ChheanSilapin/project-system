from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import inspect, text
from src.database.core import engine


def main() -> None:
    with engine.begin() as conn:
        insp = inspect(conn)
        cols = {c['name'] for c in insp.get_columns('users')}
        if 'token_version' not in cols:
            conn.execute(text("ALTER TABLE users ADD COLUMN token_version INT NOT NULL DEFAULT 0"))
            print("Added users.token_version")


if __name__ == '__main__':
    main()

