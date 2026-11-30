-- Vittasynx test environment on Supabase (free plan). Paste into Supabase → SQL Editor → Run.
-- Before running: replace BOTH placeholder passwords with long random passwords (keep them for Render).
-- Supabase's "postgres" user is not a superuser, so database/schema ownership is left as is.

CREATE ROLE vittasynx_migrator LOGIN PASSWORD 'REPLACE_WITH_MIGRATOR_PASSWORD' NOSUPERUSER NOBYPASSRLS NOCREATEROLE;
CREATE ROLE vittasynx_app      LOGIN PASSWORD 'REPLACE_WITH_APP_PASSWORD'      NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB;

-- Migrations create the tables as vittasynx_migrator; the app role gets privileges afterwards
-- from `python -m app.cli grant-app-role` (run automatically by the Render start command).
GRANT USAGE, CREATE ON SCHEMA public TO vittasynx_migrator;
GRANT USAGE ON SCHEMA public TO vittasynx_app;

-- Supabase's public Data API must never see Vittasynx tables.
ALTER DEFAULT PRIVILEGES FOR ROLE vittasynx_migrator IN SCHEMA public REVOKE ALL ON TABLES FROM anon, authenticated;
ALTER DEFAULT PRIVILEGES FOR ROLE vittasynx_migrator IN SCHEMA public REVOKE ALL ON SEQUENCES FROM anon, authenticated;

-- Check: both rows must show rolsuper = false and rolbypassrls = false.
SELECT rolname, rolsuper, rolbypassrls FROM pg_roles WHERE rolname LIKE 'vittasynx_%';
