# Email Case Normalization

## Goal
Fix case-sensitive email handling in register/login so emails are normalized to lowercase at
the input boundary, preventing duplicate accounts and ensuring logins work regardless of case.
Closes #34.

## Scope
- **In scope:** Normalize emails in `RegisterRequest` and `LoginRequest` Pydantic schemas. Add tests.
- **Out of scope:** DB migration (no existing data), changes to other endpoints.

## Approach
Add a Pydantic v2 `@field_validator('email', mode='before')` on both `RegisterRequest` and
`LoginRequest` in `backend/app/schemas/auth.py`. The validator calls `.lower()` on the email
string before `EmailStr` validation runs, ensuring the stored value and all lookups use the
normalized form.

**Why schema-layer, not endpoint-layer:** normalizing at the Pydantic boundary means every code
path that touches these schemas automatically gets consistent values. The endpoints require no
changes.

**Known gap:** pre-existing rows with uppercase emails (from before this fix) would not match
the normalized input after the fix. Acceptable for this project (no real users yet); document
if real data is ever migrated in.

## Steps
1. In `backend/app/schemas/auth.py`: add `@field_validator('email', mode='before')` with
   `@classmethod` to both `RegisterRequest` and `LoginRequest`. Guard with `isinstance(v, str)`
   so non-string values pass through to `EmailStr` validation.
2. In `backend/tests/test_auth.py`: add two tests:
   - Register mixed-case → login lowercase → `200`.
   - Register mixed-case → register same email different case → `409`.

## Acceptance Criteria
- Login with email in a different case from registration succeeds.
- Registering a duplicate email in a different case returns 409.
- Full existing test suite still passes.
