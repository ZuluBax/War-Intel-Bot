# Security review

Last full pass: 2026-12-07. The bot is a Discord bot running in Docker on the Pi, with its database in a second container on the Pi (moved from Supabase on 2026-12-19; no database port published, password only in the Pi's `.env`, nightly backup with one tested restore). Supabase notes below describe the old database, which is kept for now as a spare copy. It has no website, no logins of its own, no payments and no open ports, so several web-app checks don't apply (marked N/A).

| # | Check | Status | Notes |
|---|---|---|---|
| 1 | Authentication | OK | Discord authenticates users. All 8 `/setup` commands need Manage Server or Administrator and refuse DMs; all 11 intel and spy commands need the per-server role (`app/discord/permissions.py`). |
| 2 | Hide API keys | OK | Factions' Torn and FFScouter keys are Fernet-encrypted in `guild_configs`; `/setup show` displays them as "•••• (set)"; setup replies are ephemeral; keys are checked with Torn before saving. |
| 3 | Lock the database | **Fixed** | All 17 tables had RLS off and the `anon` / `authenticated` roles could read, insert, update and delete. Not exploitable at the time because the Data API exposed no schemas, but one settings change would have opened everything. Migration `lock_public_schema_from_data_api` (applied 2026-12-07) turned RLS on, revoked those roles' rights and their default rights on future tables. `create_all` now also enables RLS on every table at startup (`_enable_row_level_security`). The bot connects as `postgres` (BYPASSRLS), so it is unaffected. |
| 4 | Enforce HTTPS | OK | All outbound calls (Discord, Torn, FFScouter, Supabase) use TLS. No inbound traffic. |
| 5 | Hash passwords | N/A | No passwords; Discord handles sign-in. |
| 6 | Server-side validation | OK | Discord types the command options; keys are validated against Torn; faction IDs are checked. |
| 7 | Block XSS | N/A | No web pages. Discord renders embeds as text. |
| 8 | Log suspicious activity | OK | Structured JSON logs (`docker compose logs`); permission-check failures are refused by discord.py. A secret redactor masks keys, and httpx URL logging is kept off because FFScouter puts the key in the URL. |
| 9 | Lock admin routes | OK | Admin commands are the `/setup` group (see 1). |
| 10 | Parameterized queries | OK | SQLAlchemy ORM throughout; the only raw SQL uses names from our own models, never user input. |
| 11 | Env variables | OK | Production `.env` on the Pi is mode 600; `CONFIG_ENCRYPTION_KEY` is set; `.env` and `.env.pi` are git-ignored. |
| 12 | Rate limiting | OK | Shared Torn limiter at 90/min per key (Torn allows 100); FFScouter has its own per-IP limiter. Commands are limited to admins and the intel role. |
| 13 | Restrict CORS | N/A | No HTTP server. |
| 14 | Security headers | N/A | No HTTP server. |
| 15 | Secure cookies | N/A | No cookies. |
| 16 | CSRF protection | N/A | No forms or cookies. |
| 17 | Expiring reset links | N/A | No accounts of its own. |
| 18 | Upload limits | N/A | No uploads. |
| 19 | Verify prices | N/A | No payments. |
| 20 | Debug mode off | OK | Production runs at the default INFO level with JSON logs. |
| 21 | Update dependencies | **Fixed** | pip-audit found 8 known flaws (aiohttp ×6, multidict, certifi). Updated to aiohttp 3.14.5, multidict 7.2.1, certifi 2026.11.20, yarl 1.25.1. Re-scan: none. |
| 22 | Remove unused packages | OK | Dependency list is small and every package is imported. |
| 23 | Exposed files | OK | No ports are published (docker-compose.pi.yml). |
| 24 | Scan Git history | OK | gitleaks over all commits: only fake test keys (`0123…`). The Supabase project ref was in PROJECT_STATE.md and the public snapshot; it is now a placeholder (`<SUPABASE_REF>`, real value in PRIVATE_NOTES.md). The ref alone gives no access. |
| 25 | Revoke leaked keys | Not needed | No real key has leaked. |
| 26 | Full security review | Done | This table. |
| 27 | Test + report | Done | See below. |

## Verification (2026-12-07)

- Database: 17 of 17 tables have RLS on; `anon` and `authenticated` have no table rights (checked with `has_table_privilege`).
- Bot after the database change: container up, the 15-second and 1-minute jobs kept finishing successfully, no errors in the logs.
- Tests: 570 passed (567 existing plus 3 new in `tests/test_database_rls.py`); ruff and mypy clean.
- pip-audit after the update: no known vulnerabilities.
- Deployed to the Pi 2026-12-07 (commit 9bf0786): startup logged `database.rls_enabled`, `database.schema_ready`, `discord.ready` and `discord.global_commands_synced`, no errors, aiohttp 3.14.5 in the container.
