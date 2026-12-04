# Paise Pilot Wallet API (Small Wallet API)

A small wallet service built with Python, FastAPI, and SQLite. Wallet amounts are represented as integer paise.

## Live demo
<img width="1892" height="925" alt="image" src="https://github.com/user-attachments/assets/a521c91c-0c42-4fd2-bddd-685b7e3149c4" />

- **API:** [paise-pilot-wallet-api-v0-1-0.onrender.com](https://paise-pilot-wallet-api-v0-1-0.onrender.com/)
- **Interactive API docs:** [Swagger UI](https://paise-pilot-wallet-api-v0-1-0.onrender.com/docs)
- **Health check:** [`/health`](https://paise-pilot-wallet-api-v0-1-0.onrender.com/health)
- **Docker Hub image:** [madhavchandok/paise-pilot-wallet-api](https://hub.docker.com/r/madhavchandok/paise-pilot-wallet-api)

## Run locally

Python 3.10 or newer is required.

```bash
python run.py
```

This one command creates a local `.venv` if needed, installs the project and its dependencies there, and starts the API with reload enabled. The first run needs access to the Python package index. The API is available at <http://127.0.0.1:8000>; interactive API documentation is at <http://127.0.0.1:8000/docs>.

## Try the API with Swagger UI

Open the [live Swagger UI](https://paise-pilot-wallet-api-v0-1-0.onrender.com/docs) or, after starting locally, visit `http://127.0.0.1:8000/docs`. Expand an endpoint, select **Try it out**, enter the request JSON when needed, and select **Execute** to view the response.

<!-- Add the Swagger UI screenshot here when it is available in the repository. -->

SQLite data is stored in `wallet.db` in the current working directory by default. Set `WALLET_DATABASE_PATH` to use a different file path, or set `WALLET_DATABASE_URL` to a SQLite file URL (for example, `sqlite:////var/lib/wallet/wallet.db`). The URL takes precedence over the path; when no URL is provided, the local path is used. `DATABASE_URL` is also accepted as an alias for platforms that provide that standard variable.

## Run with Docker

Build the image and start the API with Docker Compose:

```bash
docker compose up --build
```

The API is available at <http://127.0.0.1:8000> and Swagger UI at <http://127.0.0.1:8000/docs>. Compose keeps SQLite data in the named `wallet-data` volume mounted at `/data` across container restarts. To select a different SQLite file in that persistent volume, set `WALLET_DATABASE_URL=sqlite:////data/your-wallet.db` before starting Compose. Stop the service with `docker compose down`; use `docker compose down --volumes` only when you also want to remove the stored wallet data.

### Run the published Docker Hub image

The container listens on port `8000`. Set `WALLET_DATABASE_URL` to a SQLite file in a mounted volume so the database persists if the container is replaced:

```bash
docker run --detach \
  --name paise-pilot-wallet-api \
  --restart unless-stopped \
  --publish 8000:8000 \
  --env APP_ENV=production \
  --env APP_LOG_LEVEL=INFO \
  --env WALLET_DATABASE_URL=sqlite:////data/wallet.db \
  --volume wallet-data:/data \
  madhavchandok/paise-pilot-wallet-api:latest
```

Replace `latest` with a tag that exists in the [Docker Hub repository](https://hub.docker.com/r/madhavchandok/paise-pilot-wallet-api), if needed. Open `http://127.0.0.1:8000/docs` to test the API.

## Project layout

```text
src/wallet_api/
  api/       HTTP routes and router composition
  core/      Runtime configuration
  db/        SQLite connection and schema initialization
  services/  Wallet business operations
  main.py    FastAPI application and lifespan
tests/       API tests
```

## Endpoints

- `GET /health` - reports service status, version, environment, uptime, and SQLite connectivity. Returns `503` if the database is unavailable.
- `POST /accounts` - creates an account from `first_name`, `last_name`, `address`, `email`, and `phone_number`.
- `GET /accounts/{account_number}` - reads profile and balance details using the public account number.
- `GET /accounts/{account_number}/balance` - reads the current balance.
- `POST /accounts/{account_number}/deposits` - deposits a positive integer `amount_paise`.
- `POST /transfers` - transfers a positive integer `amount_paise` between two distinct account numbers.

Public account numbers are eight characters, from `WALT0000` through `WALT9999`. The database continues to use a UUID primary key for each account row. Existing SQLite account tables are migrated on startup, preserving their UUIDs and balances while assigning public account numbers.

The health response reports service metadata and dependency status without exposing the machine hostname, database path, or other host-specific details. Set `APP_ENV` to label the deployment environment; it defaults to `development`.

## Logging

Application events are written as one JSON object per line to standard output using the shared `small_wallet_api` logger. `INFO` is the default level and records startup/shutdown and request outcomes. Set `APP_LOG_LEVEL=DEBUG` to include request-start events. Each HTTP response includes an `X-Request-ID` for matching client reports to server logs. Logs use route templates and do not include request bodies, account profile fields, account numbers, or phone/email values.

Example request log:

```json
{"timestamp":"2026-12-03T12:00:00.000Z","level":"INFO","logger":"small_wallet_api","message":"http_request_completed","request_id":"9c1e7a4b0d224d1d8bc4057f4b91c2e3","method":"GET","route":"/health","status_code":200,"duration_ms":1.25}
```

Example healthy response:

```json
{
  "status": "ok",
  "service": "small-wallet-api",
  "version": "0.1.0",
  "environment": "development",
  "uptime_seconds": 42,
  "database_status": "ok"
}
```

If SQLite cannot be reached or the account schema is incomplete, `/health` returns HTTP `503` with `status` set to `degraded` and `database_status` set to `unavailable`. The check opens the database read-only and does not create a missing database file.

Accounts created before profile fields were added receive empty legacy profile values during migration. New accounts require every profile field listed below.

Unknown account numbers return HTTP `404`; insufficient funds return `409`. Invalid details, amounts, and self-transfers return `422`. Errors use a JSON object with a stable `code` and readable `message`; validation errors also include a `details` array with the invalid field and reason.

Example account creation body:

```json
{
  "first_name": "Madhav",
  "last_name": "Chandok",
  "address": "42 Example Street, New Delhi",
  "email": "madhav@example.com",
  "phone_number": "+919876543210"
}
```

Account creation returns HTTP `201` with the generated account number, submitted profile, and zero balance:

```json
{
  "account_number": "WALT0000",
  "first_name": "Madhav",
  "last_name": "Chandok",
  "address": "42 Example Street, New Delhi",
  "email": "madhav@example.com",
  "phone_number": "+919876543210",
  "balance_paise": 0
}
```

Example successful deposit response:

```json
{
  "account_number": "WALT0000",
  "deposited_paise": 725,
  "balance_paise": 725
}
```

Example deposit body:

```json
{"amount_paise": 725}
```

Example transfer body:

```json
{
  "from_account_number": "WALT0000",
  "to_account_number": "WALT0001",
  "amount_paise": 300
}
```

Example successful transfer response:

```json
{
  "from_account_number": "WALT0000",
  "to_account_number": "WALT0001",
  "amount_paise": 300,
  "from_balance_paise": 425,
  "to_balance_paise": 300
}
```

Insufficient funds return HTTP `409` and leave both account balances unchanged:

```json
{
  "error": {
    "code": "insufficient_funds",
    "message": "The source account does not have enough funds."
  }
}
```

## Tests

Install the development dependencies with `python -m pip install -e ".[dev]"`, then run `python -m pytest`.

## Future enhancements

- Add an append-only transaction ledger so deposits and transfers can be audited and reconciled independently of the current balance.
- Support idempotency keys for deposits and transfers so safe retries cannot apply the same money movement twice.
- Add authentication and account ownership checks before exposing customer details or allowing money movements.
- Add concurrent transfer tests and expand operational metrics for request volume, latency, and database health.
- Add configurable account number allocation that safely handles number reuse or a larger account range.
