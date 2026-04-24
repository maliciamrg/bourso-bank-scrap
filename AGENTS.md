# AGENTS.md

## Project purpose
- Single-script scraper that logs into Boursobank, exports transactions CSV, saves files under `output/`, and optionally notifies Discord.
- Core logic lives in `BoursoBankScrap.py`; container/cron orchestration is in `Dockerfile` + `entrypoint.sh`; CI/CD image publish is in `Jenkinsfile`.

## Runtime architecture (read these together)
- `BoursoBankScrap.py` has one linear flow: cookie/token bootstrap -> virtual keypad mapping -> login POST -> CSV export -> pandas parse -> write file.
- Login depends on fragile HTML parsing (`extract_token_from_login`) and fixed `B64_SVG_LEN_MAP` lengths for keypad digits; site HTML changes will break auth.
- `retrieve_prev_date()` gates runs using `output/last_run.txt`; if last run is newer than `NB_DAYS`, script exits early (`sys.exit(0)`).
- Output naming pattern: `boursorama_transactions_{account}_{from}_{to}.csv` in `output/`.
- Discord notification is sent after save via `send_discord_message(webhook, content)`.

## Safe edit boundaries
- Most behavior changes happen in `BoursoBankScrap.py`; keep flow order intact unless intentionally redesigning auth/export.
- Preserve CLI/env argument order across files (`BoursoBankScrap.py` <-> `entrypoint.sh` <-> `Dockerfile`).
- `entrypoint.sh` is an env-to-cron adapter only; avoid adding app logic there.
- `Jenkinsfile` expects `__version__` import from `BoursoBankScrap.py` to build Docker tags.

## Argument and env contract
- Script expects exactly 6 runtime args after script name (7 `sys.argv` entries):
  - `dry_run client_number numeric_password account discord_hook nb_days`
- `entrypoint.sh` passes values in this same order from env vars: `DRY_RUN CLIENT_NUMBER NUMERIC_PASSWORD ACCOUNT DISCORDHOOK NB_DAYS`.
- `Dockerfile` default envs define a runnable baseline (`DRY_RUN=true`, fake credentials/account, `CRON_SCHEDULE="0 2 * * *"`, `NB_DAYS=30`).

## Developer workflows used in this repo
- Local run (no wrapper tooling present):
  - `python BoursoBankScrap.py true 11111111 12345678 fake_account "" 30`
- Containerized scheduled run:
  - Build image from `Dockerfile`; container starts `/entrypoint.sh`, writes `/etc/cron.d/my-cron`, then runs `cron -f`.
  - Cron logs go to `/var/log/cron.log` inside the container.
- CI (`Jenkinsfile` legacy + `.github/workflows/ci.yml`):
  - Installs `requirements.txt`, runs `pytest tests_smoke.py`, dry-run, and verifies `output/` artifacts.
- CD (`.github/workflows/docker-publish.yml`):
  - Runs after CI passes; reads `__version__` from `BoursoBankScrap.py` for Docker tag, builds and pushes `maliciamrg/bourso-bank-scrap`.
  - Tag strategy: `stable` + semver on `main`/`master`; `latest` + `{version}-develop` on `develop`; `{version}-pr.N` on PRs.
  - Requires `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` secrets set in the GitHub repo.

## Quick validation commands
- Syntax check: `python -m py_compile BoursoBankScrap.py`
- Dry-run smoke test: `python BoursoBankScrap.py true 11111111 12345678 fake_account "" 0`
- After run, verify output artifacts in `output/` (`last_run.txt` + generated CSV).

## Break indicators and quick checks
- `Could not find form[_token]` or unknown keypad lengths means login page structure changed; inspect `extract_token_from_login` and `B64_SVG_LEN_MAP`.
- `Only found mapping for X digits; expected 10` usually means virtual keypad HTML/SVG format changed.
- `CSV exporter returned HTML` indicates failed auth, invalid params/date range, or endpoint changes.
- For container runs, check `/var/log/cron.log`; for schedule gating, inspect `output/last_run.txt`.

## Project-specific conventions and pitfalls
- No test suite or package layout; changes are usually direct edits to `BoursoBankScrap.py`.
- `output/` is intentionally ignored in `.gitignore`; persistence marker is expected there.
- CSV parsing assumes FR-style `;` delimiter first, then falls back to comma.
- `REQUEST_TIMEOUT` is centralized in `BoursoBankScrap.py`; keep timeout usage consistent across `session.get/post` calls.
- Output filenames are sanitized with `safe_filename_part()` before CSV write; preserve this if naming logic changes.

## External integrations and trust boundaries
- Boursobank endpoints: `/connexion/`, `/connexion/clavier-virtuel`, `/connexion/saisie-mot-de-passe`, `/budget/exporter-mouvements`, `/mon-budget/generate`.
- Discord webhooks are used in two places: runtime script notifications and Jenkins post-build notifications.
- Jenkins uses Docker Hub credential id `hub.docker.com` and runs `docker login`/`docker push` directly in pipeline shell steps.

## Secrets handling notes
- Treat client id/password, Docker Hub credentials, and Discord webhooks as secrets; never hardcode new ones in commits.
- If sharing logs/snippets, redact cookie values and webhook URLs.
- Prefer passing secrets via env vars/CI credentials, matching existing `entrypoint.sh` and Jenkins credential usage.

## AI-instruction sources discovered
- One required glob scan found no existing `README.md`, `AGENTS.md`, `.github/copilot-instructions.md`, Cursor/Windsurf/Claude rule files.
- This file is the first in-repo agent guidance document.
