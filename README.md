# Small Wallet API

A small wallet service built with Python, FastAPI, and SQLite. Wallet amounts are represented as integer paise.

## Run locally

Python 3.10 or newer is required.

```bash
python -m pip install -e .
python -m uvicorn wallet_api.main:app --app-dir src --reload
```

The API is available at <http://127.0.0.1:8000>. FastAPI's interactive API documentation is at <http://127.0.0.1:8000/docs>.

SQLite data is stored in `wallet.db` in the current working directory by default. Set `WALLET_DATABASE_PATH` to use a different file path.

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

- `GET /health` - confirms the API process is responding.
- `POST /accounts` - creates an account with a zero balance. Returns `account_id` and `balance_paise`.
- `GET /accounts/{account_id}/balance` - returns the account ID and current balance in paise.
- `POST /accounts/{account_id}/deposits` - deposits a positive integer `amount_paise`.
- `POST /transfers` - transfers a positive integer `amount_paise` between two distinct accounts.

Unknown account IDs return HTTP `404`; insufficient funds return `409`. Invalid amounts and self-transfers return `422`. Errors use a JSON object with a stable `code` and readable `message`.

Example deposit body:

```json
{"amount_paise": 725}
```

Example transfer body:

```json
{
  "from_account_id": "source-account-id",
  "to_account_id": "destination-account-id",
  "amount_paise": 300
}
```

## Tests

Install the development dependencies with `python -m pip install -e ".[dev]"`, then run `python -m pytest`.
