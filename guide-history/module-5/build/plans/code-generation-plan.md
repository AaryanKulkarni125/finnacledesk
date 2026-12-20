# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` (for pattern matching in `check_token`)

## Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Create HMAC object: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `.hexdigest()` to get lowercase hexadecimal string

## Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Build payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement `check_token()` function
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Strip whitespace from token and check if empty; if so, return `("invalid", "", "")`
- [x] Split token by `.` and verify exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Assign parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id format with regex: must match `^EXP-\d+$`
- [x] Validate decision: must be exactly `"approve"` or `"reject"`
- [x] Validate expiry_str: must match `^\d{1,12}$` (1-12 digits)
- [x] Validate signature: must match `^[0-9a-f]{64}$` (exactly 64 lowercase hex chars)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Reconstruct payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected)`; if not equal, return `("invalid", "", "")`
- [x] Parse expiry: `expiry = int(expiry_str)`
- [x] Check if expired: `if now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Execute UPDATE query: `conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the cursor result and check `cursor.rowcount`
- [x] Return `True` if `rowcount == 1` (first click), `False` otherwise (already decided)

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run `uv run check.py` and verify all checks pass
- [x] Run `uv run approvals.py list` to see a waiting claim (or file RC-10 first if needed)
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"
