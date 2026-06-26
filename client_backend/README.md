# FastAPI Project Management API

A robust FastAPI application for managing projects, tasks, users, and clients with role-based access control.

## Project Structure

```
project-management/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI app instance & global configuration
├── requirements.txt         # Python dependencies
└── README.md               # Project documentation
```

## Setup Instructions

1. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables (create a .env file in the root directory)

4. Run the application:
```bash
uvicorn src.main:app --reload
```

## Dependencies

Key dependencies include:
- FastAPI: Modern web framework for building APIs
- SQLAlchemy: SQL toolkit and ORM
- Pydantic: Data validation using Python type annotations
- Python-jose: JSON Web Token handling
- Passlib: Password hashing
- uvicorn: ASGI server implementation

See requirements.txt for a complete list of dependencies.

## RBAC and Permissions

- Permissions are read-only via the public API. The `/permissions` router exposes only list and get endpoints.
- The canonical permission set is managed via seed scripts and/or migrations (see `scripts/seed_rbac.py`).
- Roles and permission assignments are mutable through the API (e.g., role create/update and assign/unassign permissions).
- Rationale: permission identifiers act as stable contracts; mutability is restricted to avoid drift and security misconfiguration.

## Seeding Data

- RBAC (roles, permissions, optional admin):
  - `python scripts/seed_rbac.py --create-admin --reset-admin-password`
  - Env overrides: `ADMIN_USERNAME`, `ADMIN_PASSWORD`.
- Users:
  - `python scripts/seed_users.py --count 100 --password Password123! --role user`
- Developers (link to users without a profile):
  - `python scripts/seed_developers.py --count 30`
- Clients (data-only; optional owner `user_id`):
  - `python scripts/seed_clients.py --count 30 --with-owner-prob 0.7`
- Projects:
  - `python scripts/seed_projects.py --count 60`
- Assignments (developers to projects):
  - `python scripts/seed_assignments.py --per-project-min 0 --per-project-max 3`
- Seed everything in one go:
  - `python scripts/seed_all.py --users 80 --developers 40 --clients 40 --projects 80 --assign-min 0 --assign-max 3 --create-admin`

All seeders are idempotent-ish and avoid duplicates where possible. Ensure your `.env` has a valid `DATABASE_URL`.

## Default Ordering

- List endpoints for `developers`, `clients`, and `projects` return newest records first by default (ordered by `created_at` descending).
- The `projects` list also supports an optional `sort` query param (e.g., `?sort=-created_at`, `?sort=project_name`).
python scripts/seed_all.py --users 1 --developers 1 --clients 1 --projects 1 --assign-min 0 --assign-max 3 --create-admin
