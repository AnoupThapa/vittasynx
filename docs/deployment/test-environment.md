# Free test environment: Render + Supabase + Brevo

- **Purpose:** a shared test site with **synthetic data only**, until the build is complete and tested (owner decision, 2026-11-27). Paid hosting is chosen afterwards.
- **Cost:** USD 0 on free plans (checked 2026-11-30; limits below).
- **No coding needed.** Steps A–C are done by the owner in web dashboards. Claude never sees or types the passwords.

## Free-plan limits to expect
| Service | Limit |
|---|---|
| Render (website + API, Singapore region) | Sleeps after 15 minutes idle; the first visit afterwards takes about a minute. Disk is wiped on restart (Vittasynx stores files in the database, so nothing is lost). 750 free hours per month across both services. |
| Supabase (database) | 500 MB; paused after 1 week without activity (open the dashboard to wake it); **no automatic backups**. |
| Brevo (email) | Free plan daily sending limit; enough for testing. |

## Before you start
Make two long random passwords, **letters and numbers only** (symbols break connection links), for example from a password manager:
- `MIGRATOR_PW`: for the account that builds the database tables
- `APP_PW`: for the restricted account the app runs as

## A. Supabase: the database (about 10 minutes)
1. Sign up at supabase.com (free) and click **New project**.
   - Name: `vittasynx-test`. Region: **Sydney** (or Singapore). Set a database password and keep it safe; Vittasynx doesn't use it.
2. Part 1 of `deploy/sql/supabase-setup.sql` (roles, Data API lockdown) contains no secrets and can be run by Claude through the Supabase connector. Then open **SQL Editor** and run Part 2 yourself: the two `ALTER ROLE … PASSWORD` lines with `MIGRATOR_PW` and `APP_PW` in place of the placeholders. The final check must show two rows with `false | false | true`.
3. Click **Connect** (top of the project page) and choose **Session pooler**. Note the **host** (looks like `aws-0-ap-southeast-2.pooler.supabase.com`) and your **project ref** (the code in the username after `postgres.`).
4. Write out two connection links (replace the `<…>` parts):
   - Migration link: `postgresql+psycopg://vittasynx_migrator.<project-ref>:<MIGRATOR_PW>@<host>:5432/postgres`
   - App link: `postgresql+psycopg://vittasynx_app.<project-ref>:<APP_PW>@<host>:5432/postgres`
5. Optional but recommended: **Project Settings → Data API → turn off** (Vittasynx doesn't use it; the setup script already blocks it from Vittasynx tables).

## B. Brevo: email (about 10 minutes)
1. Sign up at brevo.com (free).
2. **Senders, domains & dedicated IPs → Senders → Add a sender** with an email address you own (for example `no-reply@` on your domain, or your own address) and verify it.
3. **SMTP & API → SMTP** tab: note the **SMTP login** and click **Generate a new SMTP key**. Copy the key; it is shown once.

## C. Render: website and API (about 15 minutes, plus build time)
1. Sign up at render.com **with your GitHub account**.
2. **New → Blueprint**, choose the repository `AnoupThapa/vittasynx`, branch `main`. Render reads `render.yaml` and shows two services: `vittasynx-api` and `vittasynx-web`.
3. Fill in the secret fields it asks for:
   | Field | Value |
   |---|---|
   | `VX_DATABASE_URL` | App link from A4 |
   | `VX_MIGRATION_DATABASE_URL` | Migration link from A4 |
   | `VX_SMTP_USERNAME` | Brevo SMTP login |
   | `VX_SMTP_PASSWORD` | Brevo SMTP key |
   | `VX_EMAIL_FROM` | `Vittasynx Test <the-sender-you-verified>` |
   | `VX_REGISTRATION_ALLOWLIST` | Who may sign up, e.g. `you@example.com,@evezone.com.au` |
4. Click **Apply** and wait for both services to show **Live** (first build about 5–10 minutes).
5. If Render gave the services different web addresses than `vittasynx-api-gai6.onrender.com` / `vittasynx-web-gai6.onrender.com`, update `VX_APP_BASE_URL` (API service) and `VX_API_URL` (web service) to the real addresses, then **Manual Deploy → Deploy latest commit** on the web service.

## D. Hand over
Send Claude the website address. Claude then checks that it loads, that sign-up, email verification, two-factor setup, the demo organisation and an import all work, and records the result in `docs/reviews/`.

## Rules for the test site
- **Synthetic data only.** The red banner on every page says so. Real customer data waits for paid hosting, backups, an external security review and the legal privacy review.
- Only addresses in `VX_REGISTRATION_ALLOWLIST` can register. To invite a tester, add their email there first.
- Owners and Administrators must turn on two-factor authentication (except inside the demo organisation).

## Troubleshooting
| Symptom | Likely cause |
|---|---|
| Site takes about a minute to open | Normal after 15 minutes idle (free plan) |
| API log shows "password authentication failed" | The password in a link differs from the SQL script, or contains a symbol |
| API log shows "Tenant or user not found" | Missing `.<project-ref>` after the role name in a link |
| No verification email | Sender not verified in Brevo, or wrong SMTP key |
| "Registration is limited to invited testers" | Add the email to `VX_REGISTRATION_ALLOWLIST` |
