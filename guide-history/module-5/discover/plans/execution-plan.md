# Module 5 Execution Plan

## Files to change

### `links.py` (the only file that changes)

Fill in four functions that are currently `raise NotImplementedError(...)`:

1. **`sign(payload, key)`** — Generate HMAC-SHA256 signature
   - Import `hmac` and `hashlib` at the top of the file
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
   - Return `.hexdigest()` (lowercase hex)

2. **`make_token(claim_id, decision, expires_at, key)`** — Build the token
   - Join the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on this payload
   - Return `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`** — Validate the token
   - Strip whitespace and check for empty input → return `("invalid", "", "")`
   - Split by `.` and check for exactly 4 parts
   - Validate each part's format using regex or string checks:
     - Claim ID: `EXP-` followed by digits
     - Decision: `approve` or `reject`
     - Expiry: 1-12 digits
     - Signature: exactly 64 lowercase hex characters
   - If form is invalid → return `("invalid", "", "")`
   - Recompute the signature of the first three parts using `sign()`
   - Compare signatures with `hmac.compare_digest()` (not `==`)
   - If signatures don't match → return `("invalid", "", "")`
   - Parse expiry as an integer and check `now >= expiry`
   - If expired → return `("expired", claim_id, decision)`
   - Otherwise → return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** — Update the database atomically
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use parameters `(new_status, claim_id)`
   - Check the cursor's `rowcount`: 1 means first click (return `True`), 0 means already decided (return `False`)
   - Don't commit; the caller manages the transaction

## Tests to run

1. **`uv run pytest tests/test_module5.py`** — The locked tests for this module (10 tests)
2. **`uv run pytest`** — All tests, including earlier modules
3. **`uv run approvals.py list`** — Show waiting claims with their links
4. **`uv run approvals.py decide "<approve link>"`** — Record a decision and confirm it only happens once
5. **`uv run check.py`** — Linting and style checks

## What we will not do

- We will not change any file other than `links.py`
- We will not modify the locked test file `tests/test_module5.py`
- We will not modify `approvals.py`, `approval_pages.py`, or any other given files
- We will not add logging, printing, or error messages in the four functions (they return structured data only)
- We will not commit the secret key or stage `data/approval.key`
- We will not add new features beyond the four functions (any suggestions go in one line at Finish)

## Implementation order

1. Import `hmac` and `hashlib` at the top of `links.py`
2. Implement `sign()` first (simplest, needed by others)
3. Implement `make_token()` (uses `sign()`)
4. Implement `check_token()` (the most complex, uses `sign()`)
5. Implement `record_decision()` (database logic, independent of crypto)
6. Run all tests and verify the success criteria
