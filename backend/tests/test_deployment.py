"""Deployment support: registration allow-list and the runtime-role grant command."""
from sqlalchemy import text

from app.db import new_session
from tests.conftest import PASSWORD


def test_registration_allowlist(make_client, settings_override):
    settings_override(registration_allowlist="owner@example.com, @evezone.example")
    api = make_client()
    reg = lambda e: api.post("/api/v1/auth/register", json={"email": e, "full_name": "T", "password": PASSWORD})  # noqa: E731
    assert reg("Owner@Example.com").status_code == 201
    assert reg("staff@evezone.example").status_code == 201
    r = reg("stranger@example.com")
    assert r.status_code == 403 and r.json()["error"]["code"] == "registration_closed"
    assert reg("x@notevezone.example").status_code == 403  # domain match is exact


def test_registration_open_when_allowlist_empty(make_client):
    api = make_client()
    assert api.post("/api/v1/auth/register", json={"email": "anyone@example.com", "full_name": "A",
                                                   "password": PASSWORD}).status_code == 201


def _role_exists(name: str) -> bool:
    with new_session() as db:
        return bool(db.execute(text("SELECT 1 FROM pg_roles WHERE rolname = :r"), {"r": name}).scalar())


def test_grant_app_role_applies_least_privilege(settings_override):
    from app.cli import grant_app_role

    if not _role_exists("vittasynx_app"):
        import pytest

        pytest.skip("vittasynx_app role not present in this PostgreSQL cluster (created by deploy/sql/roles.sql)")
    settings_override(app_db_role="vittasynx_app")
    assert grant_app_role() == 0
    with new_session() as db:
        q = lambda t, p: db.execute(text("SELECT has_table_privilege('vittasynx_app', :t, :p)"), {"t": t, "p": p}).scalar()  # noqa: E731
        assert q("invoices", "INSERT") and q("invoices", "UPDATE") and q("invoices", "SELECT")
        assert not q("invoices", "DELETE") and not q("allocations", "DELETE") and not q("payments", "TRUNCATE")
        assert not q("audit_events", "UPDATE") and not q("invoice_versions", "UPDATE")
        assert q("memberships", "DELETE") and q("rate_limit_hits", "DELETE")


def test_grant_app_role_missing_role_is_noop(settings_override, capsys):
    from app.cli import grant_app_role

    settings_override(app_db_role="vx_role_that_does_not_exist")
    assert grant_app_role() == 0
    assert "does not exist" in capsys.readouterr().out


def test_grant_app_role_rejects_unsafe_role_name(settings_override):
    from app.cli import grant_app_role

    settings_override(app_db_role="x; DROP TABLE invoices")
    assert grant_app_role() == 2


def test_staging_refuses_missing_database_url():
    import pytest

    from app.config import Settings

    s = Settings(_env_file=None, environment="staging", cookie_secure=True, email_backend="smtp", smtp_host="smtp.x",
                 database_url="postgresql+psycopg://vittasynx:x@localhost:5432/vittasynx")
    with pytest.raises(RuntimeError, match="VX_DATABASE_URL is not set"):
        s.validate_for_runtime()
