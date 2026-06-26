import argparse
from pathlib import Path
import sys
import os

from sqlalchemy import select

# Make 'src' importable when running as a script
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv  # type: ignore

    load_dotenv()
except Exception:
    pass

from src.database.core import SessionLocal, create_db
from src.entities.permission import Permission
from src.entities.user import User
from src.auth.service import get_password_hash
import sqlalchemy as sa


ALL_PERMISSIONS = [
    # Users
    "users:read",
    "users:write",
    # Roles
    "roles:read",
    "roles:write",
    # Permissions
    "permissions:read",
    # Developers
    "developers:read",
    "developers:write",
    # Clients
    "clients:read",
    "clients:write",
    # Projects
    "projects:read",
    "projects:write",
    "projects:assign",
    # Reports
    "reports:read",
]

DEFAULT_USER_PERMS = [
    # Regular users should not access global users list or management
    # "users:read" is intentionally excluded
    "developers:read",
    "clients:read",
    "projects:read",
    "reports:read",
]


def ensure_role(session, name: str) -> int:
    # Use Core SQL to avoid ORM column mismatches on existing DBs
    res = session.execute(sa.text("SELECT id FROM roles WHERE name = :name"), {"name": name}).first()
    if res:
        return int(res[0])
    session.execute(sa.text("INSERT INTO roles (name) VALUES (:name)"), {"name": name})
    session.commit()
    res = session.execute(sa.text("SELECT id FROM roles WHERE name = :name"), {"name": name}).first()
    assert res, "Failed to create role"
    return int(res[0])


def ensure_permissions(session) -> list[Permission]:
    existing = {
        p.name: p
        for p in session.execute(select(Permission)).scalars().all()
    }
    created = []
    for name in ALL_PERMISSIONS:
        if name not in existing:
            p = Permission(name=name)
            session.add(p)
            created.append(p)
    if created:
        session.commit()
        for p in created:
            session.refresh(p)
        existing.update({p.name: p for p in created})
    return list(existing.values())


def assign_permissions(session, role_id: int, perm_names: list[str], name_to_perm: dict[str, Permission]) -> None:
    # Fetch existing permission_ids for role
    existing = session.execute(
        sa.text("SELECT permission_id FROM role_permissions WHERE role_id = :rid"), {"rid": role_id}
    ).scalars().all()
    existing_set = set(int(x) for x in existing)
    to_add_ids = [int(name_to_perm[n].id) for n in perm_names if n in name_to_perm and int(name_to_perm[n].id) not in existing_set]  # type: ignore
    for pid in to_add_ids:
        session.execute(
            sa.text("INSERT IGNORE INTO role_permissions (role_id, permission_id) VALUES (:rid, :pid)"),
            {"rid": role_id, "pid": pid},
        )
    if to_add_ids:
        session.commit()


def sync_role_permissions_exact(session, role_id: int, desired_perm_names: list[str], name_to_perm: dict[str, Permission]) -> None:
    """Ensure role has exactly the desired permissions (add missing, remove extras)."""
    desired_ids = {int(name_to_perm[n].id) for n in desired_perm_names if n in name_to_perm}  # type: ignore
    existing_ids = set(
        int(x)
        for x in session.execute(
            sa.text("SELECT permission_id FROM role_permissions WHERE role_id = :rid"), {"rid": role_id}
        ).scalars().all()
    )
    to_add = sorted(desired_ids - existing_ids)
    to_remove = sorted(existing_ids - desired_ids)
    for pid in to_add:
        session.execute(
            sa.text("INSERT IGNORE INTO role_permissions (role_id, permission_id) VALUES (:rid, :pid)"),
            {"rid": role_id, "pid": pid},
        )
    if to_remove:
        session.execute(
            sa.text(
                "DELETE FROM role_permissions WHERE role_id = :rid AND permission_id IN (" + ",".join(str(p) for p in to_remove) + ")"
            ),
            {"rid": role_id},
        )
    if to_add or to_remove:
        session.commit()


def ensure_admin_user(session, username: str, password: str, admin_role_id: int, reset_password: bool = False) -> User:
    user = session.execute(select(User).where(User.user_name == username)).scalar_one_or_none()
    if not user:
        user = User(
            user_name=username,
            password_hash=get_password_hash(password),
            role_id=admin_role_id,  # type: ignore
            status="active",
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    else:
        if reset_password:
            user.password_hash = get_password_hash(password)
            if user.role_id != admin_role_id:  # type: ignore
                user.role_id = admin_role_id  # ensure admin role
            session.add(user)
            session.commit()
            session.refresh(user)
    return user


def main():
    parser = argparse.ArgumentParser(description="Seed RBAC roles, permissions, and optional admin user")
    parser.add_argument("--admin-username", default=os.getenv("ADMIN_USERNAME", "admin"))
    parser.add_argument("--admin-password", default=os.getenv("ADMIN_PASSWORD", "Admin123!"))
    parser.add_argument("--create-admin", action="store_true", help="Create admin user if not exists")
    parser.add_argument("--reset-admin-password", action="store_true", help="If admin exists, reset its password to provided value")
    parser.add_argument("--strict-sync", action="store_true", help="Ensure admin/user roles match the exact seeded permission sets")
    args = parser.parse_args()

    create_db()
    with SessionLocal() as session:
        # Ensure roles
        admin_role_id = ensure_role(session, "admin")
        user_role_id = ensure_role(session, "user")

        # Ensure permissions
        perms = ensure_permissions(session)
        name_to_perm = {p.name: p for p in perms}

        # Assign permissions (additive)
        assign_permissions(session, admin_role_id, ALL_PERMISSIONS, name_to_perm)
        assign_permissions(session, user_role_id, DEFAULT_USER_PERMS, name_to_perm)

        # Optional strict sync (add missing and remove extras)
        if args.strict_sync:
            sync_role_permissions_exact(session, admin_role_id, ALL_PERMISSIONS, name_to_perm)
            sync_role_permissions_exact(session, user_role_id, DEFAULT_USER_PERMS, name_to_perm)

        # Optional admin user
        if args.create_admin:
            ensure_admin_user(
                session,
                args.admin_username,
                args.admin_password,
                admin_role_id,
                reset_password=args.reset_admin_password,
            )

    print("RBAC seed complete.")


if __name__ == "__main__":
    main()
