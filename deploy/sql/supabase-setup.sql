-- Vittasynx test environment on Supabase (free plan).
-- Part 1 (no secrets) can be run by anyone with SQL access, including an AI agent via the Supabase connector.
-- Part 2 sets the passwords and must be run by the owner in Supabase → SQL Editor.
-- Supabase's "postgres" user is not a superuser, so database/schema ownership is left as is.

-- ===== Part 1: roles, schema access, Data API lockdown =====
CREATE ROLE vittasynx_migrator NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE;
CREATE ROLE vittasynx_app      NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB;
-- postgres must be a member of the migrator role to change that role's default privileges.
GRANT vittasynx_migrator TO postgres;
GRANT USAGE, CREATE ON SCHEMA public TO vittasynx_migrator;
GRANT USAGE ON SCHEMA public TO vittasynx_app;
-- Supabase's public Data API must never see Vittasynx tables.
ALTER DEFAULT PRIVILEGES FOR ROLE vittasynx_migrator IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE vittasynx_migrator IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;
-- Tables are created later by `alembic upgrade head` (as vittasynx_migrator); the app role gets its
-- privileges from `python -m app.cli grant-app-role` (both run automatically by the Render start command).

-- ===== Part 2: owner only. Replace the placeholders with two long random passwords
-- (letters and numbers only) and keep them for the Render connection links. =====
-- ALTER ROLE vittasynx_migrator WITH LOGIN PASSWORD 'REPLACE_WITH_MIGRATOR_PASSWORD';
-- ALTER ROLE vittasynx_app      WITH LOGIN PASSWORD 'REPLACE_WITH_APP_PASSWORD';

-- Check: both rows must show rolsuper = false and rolbypassrls = false (rolcanlogin = true after Part 2).
SELECT rolname, rolsuper, rolbypassrls, rolcanlogin FROM pg_roles WHERE rolname LIKE 'vittasynx_%';
