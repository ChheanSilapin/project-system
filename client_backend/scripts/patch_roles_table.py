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
        cols = {c['name'] for c in insp.get_columns('roles')}

        if 'description' not in cols:
            conn.execute(text("ALTER TABLE roles ADD COLUMN description TEXT NULL"))
            print("Added roles.description")
        if 'type' not in cols:
            conn.execute(text("ALTER TABLE roles ADD COLUMN type VARCHAR(50) NULL"))
            print("Added roles.type")
        if 'created_at' not in cols:
            conn.execute(text("ALTER TABLE roles ADD COLUMN created_at DATETIME NULL DEFAULT CURRENT_TIMESTAMP"))
            print("Added roles.created_at")
        if 'updated_at' not in cols:
            # Ensure automatic update on row change
            conn.execute(text("ALTER TABLE roles ADD COLUMN updated_at DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
            print("Added roles.updated_at")


if __name__ == '__main__':
    main()

