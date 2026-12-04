# Small Wallet API — Take-Home Plan

## Goal
Build a structured wallet service in Python with FastAPI and SQLite. Keep money in integer paise, make transfers safe, and deliver the work in small, reviewable commits and phase-by-phase pull requests.

## Agreed technology and workflow
- Language/framework: Python and FastAPI.
- Persistence: SQLite from the start, so account profiles and balances survive restarts.
- Testing: focused automated tests for the required successful and refused transfers, plus account, deposit, and validation behavior.
- Git workflow: establish `main` with this approved plan as the initial commit. Build each implementation phase on a separate feature branch from the latest `main`; open a PR for review and merge it before starting the next phase.
- GitHub remote: `origin` points to `madhavchandok1/paise-pilot-wallet-api`.

## Proposed API contract
- `POST /accounts` - create an account from the customer's name, address, email, and phone; return its public account number and zero balance.
- `GET /accounts/{account_number}` - return account details by public account number.
- `POST /accounts/{account_number}/deposits` - deposit a positive integer amount in paise.
- `POST /transfers` - transfer a positive integer amount in paise between two distinct public account numbers.
- `GET /accounts/{account_number}/balance` - return the account number and balance in paise.
- Use consistent JSON error responses for invalid input, missing accounts, and insufficient funds; document status codes and example bodies in the README.
- Treat all amounts as integer paise; never use floating-point arithmetic for money.
- Use database transactions for balance-changing operations so a refused or interrupted transfer cannot partially update balances.

## Phased implementation and branch/PR plan

### Phase 0 — Approved plan and repository baseline
- Commit this reviewed plan to `main` as the initial repository commit.
- Confirm the repository identity and remote before any publishing step.
- Commit: `docs: add wallet API implementation plan`.

### Phase 1 — Minimal runnable service structure
- Create feature branch `codex/phase-1-service-scaffold` from `main`.
- Add a small FastAPI application, a clear separation between API, wallet logic, and SQLite storage, dependency configuration, and a single-command local run path.
- Add a brief README with setup and run instructions, plus a basic health response if useful.
- Check that the service starts and that the documented run command is correct.
- PR/merge to `main`; suggested commit: `chore: scaffold FastAPI wallet service`.

### Phase 2 — Account creation and balance reads
- Create feature branch `codex/phase-2-accounts` from the updated `main`.
- Implement account creation and balance lookup using integer paise and SQLite persistence.
- Return consistent, documented JSON success and not-found responses.
- Add focused tests for account creation and balance reads.
- PR/merge to `main`; suggested commit: `feat: add account creation and balance lookup`.

### Phase 3 — Deposits and safe transfers
- Create feature branch `codex/phase-3-transfers` from the updated `main`.
- Implement positive-amount deposits and transfers between distinct existing accounts.
- Make each balance change atomic in SQLite; ensure a refused transfer leaves both balances unchanged and no balance goes below zero.
- Validate malformed amounts and missing accounts with consistent errors.
- Add the required successful-transfer and insufficient-funds tests, plus focused validation tests.
- PR/merge to `main`; suggested commit: `feat: add deposits and safe wallet transfers`.

### Phase 4 — Review and submission documentation
- Create a feature branch from the latest reviewed feature branch.
- Add health diagnostics for service/version/environment/uptime and SQLite availability without exposing host paths or identifying machine details.
- Provide one cross-platform startup command that creates a virtual environment, installs dependencies, and runs the API.
- Run the tests and the documented one-command startup; inspect the final diff and Git history.
- Document endpoint examples, health behavior, errors, test/run commands, and one candid improvement for a future iteration.
- Fix issues found in narrowly scoped commits.
- Suggested commit: `docs: document wallet API usage and tradeoffs`.

### Phase 5 - Logging
- Create feature branch `codex/phase-5-logging` from the latest reviewed feature branch.
- Use one shared `small_wallet_api` logger with JSON lines written to standard output.
- Use `INFO` for startup, shutdown, and completed requests; use `DEBUG` for request starts. Configure the threshold with `APP_LOG_LEVEL`.
- Add request IDs and route templates to request logs and return the ID in `X-Request-ID`.
- Avoid logging account profile data, account numbers, amounts, phone numbers, email addresses, or full request bodies.
- Add focused tests for JSON formatting and request IDs without coupling them to exact timestamps or formatting.
- Review the output locally before committing.

### Phase 6 - Docstrings and code documentation
- Create feature branch `codex/phase-6-docstrings` from the latest reviewed feature branch.
- Add concise docstrings to public modules, API operations, wallet services, and database migration/transaction helpers.
- Explain non-obvious constraints such as paise integer handling, account-number allocation, transaction atomicity, and legacy migration behavior.
- Keep the README as the user-facing run/API guide; use docstrings for maintainers.
- Run tests and inspect the docs-only diff.

### Phase 7 - Final PR readiness
- Confirm the working tree is clean and the phase branches have readable commit histories and merged PRs.
- Prepare a final submission summary with behavior, verification performed, and one thing that could be improved.
- Open PRs after each reviewed phase and merge them in sequence; do not merge without your review.

## Optional stretch work — reassess after the core
- Idempotency keys for deposits/transfers, with documented replay behavior.
- A concurrent-transfer test demonstrating balances remain correct.
- SQLite persistence is included in the agreed baseline, rather than deferred as a stretch.
- Add further stretches only if the core is stable and there is time; each should have focused tests and a separate reviewable increment.

## Review checkpoints
- At each phase boundary, summarize files changed, checks run, branch name, and proposed PR/commit.
- Leave each phase uncommitted until you review it, unless you explicitly ask me to commit or push.
- Keep each increment small and reviewable.
