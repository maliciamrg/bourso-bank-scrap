# bourso-bank-scrap

Single-script scraper for Boursobank transaction export, with optional Discord notification and cron-friendly container runtime.

## What is in this repo
- `BoursoBankScrap.py`: login flow, CSV export, parsing, save, and Discord notify.
- `Dockerfile` + `entrypoint.sh`: schedule execution with cron in container.
- `Jenkinsfile`: build/push Docker image tag from `__version__`.

## Runtime arguments
The script expects 6 arguments after script name:

`dry_run client_number numeric_password account discord_hook nb_days`

Example:

```bash
python BoursoBankScrap.py true 11111111 12345678 fake_account "" 30
```

## Local quick run
```bash
python -m py_compile BoursoBankScrap.py
python BoursoBankScrap.py true 11111111 12345678 fake_account "" 0
```

Expected output:
- `output/last_run.txt`
- `output/boursorama_transactions_<account>_<from>_<to>.csv`

## Docker run (cron)
```bash
docker build -t bourso-bank-scrap .
docker run --rm \
  -e DRY_RUN=true \
  -e CLIENT_NUMBER=11111111 \
  -e NUMERIC_PASSWORD=12345678 \
  -e ACCOUNT=fake_account \
  -e DISCORDHOOK= \
  -e NB_DAYS=30 \
  -e CRON_SCHEDULE="0 2 * * *" \
  bourso-bank-scrap
```

Inside container, cron logs are written to `/var/log/cron.log`.

## Common failure signals
- `Could not find form[_token]`: login page changed.
- `Only found mapping for X digits; expected 10`: virtual keypad format changed.
- `CSV exporter returned HTML`: login failed, date/account invalid, or endpoint changed.

## Security notes
Treat client id/password and webhook URLs as secrets. Do not commit real credentials or webhook values.

