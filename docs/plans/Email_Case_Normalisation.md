# Email Case Normalisation

Fixes issue #42.

## Goal
Normalise emails to lowercase at the API boundary so `User@Example.com` and `user@example.com` are always treated as the same identity.

## Scope
- Add `field_validator("email", mode="before")` to `RegisterRequest` and `LoginRequest` in `backend/app/schemas/auth.py`.
- Add Alembic migration `0003_lowercase_existing_emails` that backfills existing rows and adds a `CHECK (email = lower(email))` constraint.
- Add 4 covering tests in `backend/tests/test_auth.py`.

Out of scope:
- Functional unique index `CREATE UNIQUE INDEX ON users (lower(email))` — belt-and-suspenders for a concurrent-registration TOCTOU race that pre-exists this bug; deferred to a separate PR.
- TOCTOU race itself (check-then-insert) — pre-existing, unrelated to case sensitivity.

## Approach

### Schema (`backend/app/schemas/auth.py`)
```python
from pydantic import field_validator

@field_validator("email", mode="before")
@classmethod
def normalise_email(cls, v: str) -> str:
    return v.lower() if isinstance(v, str) else v
```
`mode="before"` fires before `EmailStr` validation, so the lowercase value flows into the type check and onward to the DB. No router changes needed.

### Migration (`backend/alembic/versions/0003_lowercase_existing_emails.py`)
```python
op.execute("UPDATE users SET email = lower(email)")
op.execute("ALTER TABLE users ADD CONSTRAINT ck_users_email_lower CHECK (email = lower(email))")
```
The CHECK constraint closes the door on out-of-band mixed-case inserts. The existing `UNIQUE` index on `users.email` already enforces uniqueness correctly once all stored values are lowercase.

## Steps
1. Edit `backend/app/schemas/auth.py`.
2. Add migration.
3. Add 4 tests.
4. Run full test suite.
5. Update `.claude/progress.md`.
6. Commit, push, open PR.

## Acceptance Criteria
- Register `User@Example.com` → login `user@example.com` → 200.
- Register `user@example.com` → login `USER@EXAMPLE.COM` → 200.
- Register `User@Example.com` → register `user@example.com` → 409.
- `GET /auth/me` after mixed-case register returns `user@example.com` in the email field.
- Full test suite passes clean.
