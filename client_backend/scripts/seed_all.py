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

from scripts.seed_rbac import main as seed_rbac_main  # type: ignore
from scripts.seed_users import seed_users  # type: ignore
from scripts.seed_developers import seed_developers  # type: ignore
from scripts.seed_clients import seed_clients  # type: ignore
from scripts.seed_projects import seed_projects  # type: ignore
from scripts.seed_assignments import seed_assignments  # type: ignore


def main():
    parser = argparse.ArgumentParser(description="Seed: RBAC, users, developers, clients, projects, assignments")
    parser.add_argument("--users", type=int, default=3, help="Number of users to create (default: 3)")
    parser.add_argument("--developers", type=int, default=5, help="Number of developers to create (default: 5)")
    parser.add_argument("--clients", type=int, default=10, help="Number of clients to create (default: 10)")
    parser.add_argument("--projects", type=int, default=15, help="Number of projects to create (default: 15)")
    parser.add_argument("--assign-min", type=int, default=0, help="Min assignments per project")
    parser.add_argument("--assign-max", type=int, default=2, help="Max assignments per project")
    parser.add_argument("--create-admin", action="store_true", help="Ensure admin user exists/reset (uses seed_rbac)")
    args = parser.parse_args()

    # RBAC (optional admin)
    rbac_args = []
    if args.create_admin:
        rbac_args = ["--create-admin", "--reset-admin-password"]
    # Call seed_rbac via import (it parses sys.argv inside, so we avoid that by simulating)
    # Simpler: just invoke its main by constructing sys.argv temporarily
    saved = sys.argv[:]
    try:
        sys.argv = ["seed_rbac.py"] + rbac_args
        seed_rbac_main()
    finally:
        sys.argv = saved

    # Users
    seed_users(count=args.users)
    print("Users: seeded")

    # Developers (created by random existing users)
    d = seed_developers(count=args.developers)
    print(f"Developers: created {d}")

    # Clients
    c = seed_clients(count=args.clients)
    print(f"Clients: created {c}")

    # Projects
    p = seed_projects(count=args.projects)
    print(f"Projects: created {p}")

    # Assignments
    a = seed_assignments(per_project_min=args.assign_min, per_project_max=args.assign_max)
    print(f"Assignments: created {a}")


if __name__ == "__main__":
    main()

