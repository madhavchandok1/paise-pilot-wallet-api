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
- `POST /accounts` - creates an account from `first_name`, `last_name`, `address`, `email`, and `phone_number`.
- `GET /accounts/{account_number}` - reads profile and balance details using the public account number.
- `GET /accounts/{account_number}/balance` - reads the current balance.
- `POST /accounts/{account_number}/deposits` - deposits a positive integer `amount_paise`.
- `POST /transfers` - transfers a positive integer `amount_paise` between two distinct account numbers.

Public account numbers are eight characters, from `WALT0000` through `WALT9999`. The database continues to use a UUID primary key for each account row. Existing SQLite account tables are migrated on startup, preserving their UUIDs and balances while assigning public account numbers.

Unknown account numbers return HTTP `404`; insufficient funds return `409`. Invalid details, amounts, and self-transfers return `422`. Errors use a JSON object with a stable `code` and readable `message`.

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

## Tests

Install the development dependencies with `python -m pip install -e ".[dev]"`, then run `python -m pytest`.
