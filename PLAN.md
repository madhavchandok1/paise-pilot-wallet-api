# Small Wallet API — Take-Home Plan

## Goal
Build a structured wallet service in Python with FastAPI and SQLite. Keep money in integer paise, make transfers safe, and deliver the work in small, reviewable commits and phase-by-phase pull requests.

## Agreed technology and workflow
- Language/framework: Python and FastAPI.
- Persistence: SQLite from the start, so account and transaction data survive restarts.
- Testing: focused automated tests for the required successful and refused transfers, plus account, deposit, and validation behavior.
- Git workflow: establish `main` with this approved plan as the initial commit. Build each implementation phase on a separate feature branch from the latest `main`; open a PR for review and merge it before starting the next phase.
- The current repository has no remote configured. Publishing branches or opening remote PRs will require a repository remote and appropriate access.

## Proposed API contract
- `POST /accounts` — create an account; return its ID and zero balance in paise.
- `POST /accounts/{account_id}/deposits` — deposit a positive integer amount in paise.
- `POST /transfers` — transfer a positive integer amount in paise between two distinct accounts.
- `GET /accounts/{account_id}/balance` — return the account ID and balance in paise.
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
- Create feature branch `codex/phase-4-documentation` from the updated `main`.
- Run the focused tests and documented run command; inspect the final diff and Git history.
- Document endpoint examples, error behavior, test/run commands, and one candid improvement for a future iteration.
- Fix issues found in narrowly scoped commits.
- PR/merge to `main`; suggested commit: `docs: document wallet API usage and tradeoffs`.

### Phase 5 — Final PR readiness
- Confirm the working tree is clean and the phase branches have readable commit histories and merged PRs.
- Prepare a final submission summary with behavior, verification performed, and one thing that could be improved.
- Do not push or create remote PRs until a remote repository is configured and access is available.

## Optional stretch work — reassess after the core
- Idempotency keys for deposits/transfers, with documented replay behavior.
- A concurrent-transfer test demonstrating balances remain correct.
- SQLite persistence is included in the agreed baseline, rather than deferred as a stretch.
- Add further stretches only if the core is stable and there is time; each should have focused tests and a separate reviewable increment.

## Review checkpoints
- Stop after committing this approved plan to `main`.
- Before Phase 1, show the repository baseline and confirm how phase PRs can be opened once a remote is configured.
- At each phase boundary, summarize files changed, checks run, branch name, and proposed PR/commit. Keep each increment small and reviewable.
