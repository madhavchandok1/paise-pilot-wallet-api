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
  main.py    FastAPI application and lifespan
```

## Current endpoint

- `GET /health` - confirms the API process is responding.

Wallet endpoints will be added in the next implementation phase.
