"""Operational commands. Usage: python -m app.cli grant-app-role

grant-app-role: after `alembic upgrade head` (run as the migration role), grant the restricted runtime
role exactly the privileges in deploy/sql/roles.sql. Safe to run repeatedly; does nothing if the role
does not exist (e.g. local development with a single role).
"""
import os
import re
import sys

from sqlalchemy import create_engine, text

from app.config import get_settings

DELETE_ALLOWED = ("memberships", "mfa_recovery_codes", "rate_limit_hits")
NO_UPDATE = ("audit_events", "invoice_versions")


def grant_app_role() -> int:
    role = get_settings().app_db_role
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", role):
        print(f"invalid role name {role!r}", file=sys.stderr)
        return 2
    url = os.environ.get("VX_MIGRATION_DATABASE_URL") or get_settings().database_url
    engine = create_engine(url)
    with engine.begin() as conn:
        if not conn.execute(text("SELECT 1 FROM pg_roles WHERE rolname = :r"), {"r": role}).scalar():
            print(f"role {role} does not exist; nothing to grant")
            return 0
        flags = conn.execute(text("SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = :r"), {"r": role}).one()
        if any(flags):
            print(f"refusing: role {role} is a superuser or bypasses RLS", file=sys.stderr)
            return 3
        conn.execute(text(f"GRANT USAGE ON SCHEMA public TO {role}"))
        conn.execute(text(f"GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO {role}"))
        conn.execute(text(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {role}"))
        conn.execute(text(f"REVOKE DELETE, TRUNCATE ON ALL TABLES IN SCHEMA public FROM {role}"))
        conn.execute(text(f"GRANT DELETE ON {', '.join(DELETE_ALLOWED)} TO {role}"))
        conn.execute(text(f"REVOKE UPDATE ON {', '.join(NO_UPDATE)} FROM {role}"))
        # Supabase exposes the public schema through its Data API roles; Vittasynx tables must not be reachable.
        for api_role in ("anon", "authenticated"):
            if conn.execute(text("SELECT 1 FROM pg_roles WHERE rolname = :r"), {"r": api_role}).scalar():
                conn.execute(text(f"REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {api_role}"))
                conn.execute(text(f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM {api_role}"))
    print(f"privileges granted to {role}")
    return 0


if __name__ == "__main__":
    commands = {"grant-app-role": grant_app_role}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print(f"usage: python -m app.cli [{'|'.join(commands)}]", file=sys.stderr)
        sys.exit(2)
    sys.exit(commands[sys.argv[1]]())
