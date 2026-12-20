# Module 5 Requirements: Signed Approval Links and First-Click-Wins

## Goal

Fill in four functions in `links.py` to let the manager approve or reject claims through signed links that cannot be forged, and ensure only the first decision is recorded even if the manager clicks twice.

## Functional Requirements

### FR1: Cryptographic signatures protect links from tampering

Each approval link contains a token with four parts separated by dots: `claim_id.decision.expiry.signature`. The signature is HMAC-SHA256 (a keyed hash) over the first three parts, written as 64 lowercase hexadecimal characters. HMAC uses a secret key that only FinnacleDesk holds.

**Why this matters:** If someone changes even one character in the claim ID, decision, or expiry, the signature won't match anymore, and the link is rejected. Without the secret key, an attacker cannot create a valid signature for a modified link.

**Functions involved:**
- `sign(payload, key)`: Returns the HMAC-SHA256 signature of the payload as 64 hex characters
- `make_token(claim_id, decision, expires_at, key)`: Builds the token by joining the three parts with dots, then appending the signature

### FR2: Token validation rejects forged, malformed, or expired links

Before acting on a link, we check three things in order: form (does it have exactly four dot-separated parts matching the expected pattern?), signature (does it match the first three parts?), and expiry (is the current time before the expiry timestamp?).

**Token form rules:**
- Claim ID: starts with `EXP-` followed by digits (e.g., `EXP-0035`)
- Decision: exactly `approve` or `reject`
- Expiry: one to twelve digits representing seconds since 1970 (Unix timestamp)
- Signature: exactly 64 lowercase hexadecimal characters

A token is **invalid** if any part breaks these rules or the signature doesn't match. A token is **expired** if the current time is at or after the expiry timestamp (using `>=`). A valid, unexpired token returns **ok**.

**Function involved:**
- `check_token(token, key, now)`: Returns `(outcome, claim_id, decision)` where outcome is `"invalid"`, `"expired"`, or `"ok"`

### FR3: Only the first decision is recorded

When the manager clicks Approve or Reject, the system updates the claim's status in the database, but only if the claim is still in `manager_review` status. A second click on the same claim, or a click on the opposite link, finds the status already changed and does nothing.

**How it works:** One SQL UPDATE with a WHERE clause that includes both the claim ID and `status = 'manager_review'`. The UPDATE either changes one row (this was the first click) or zero rows (someone already decided). The row count tells us which happened.

**Why this matters:** Even if two clicks arrive at exactly the same moment (concurrent requests), the database's row lock ensures only one UPDATE succeeds. No race condition.

**Function involved:**
- `record_decision(conn, claim_id, new_status)`: Returns `True` if the row was updated (first click), `False` if not (already decided)

## Guardrails

### G1: Signature comparison must be constant-time

**What must never happen:** An attacker learns the secret signature by measuring how long validation takes.

**How code enforces it:** Use `hmac.compare_digest(a, b)` to compare signatures, never `a == b`. Python's `==` stops at the first different character, so a signature that matches 50 characters takes longer to reject than one that matches 10 characters. `hmac.compare_digest` always takes the same time regardless of where the difference is.

### G2: Transaction safety is the caller's responsibility

**What must never happen:** `record_decision()` commits its own transaction, breaking the caller's transaction boundary.

**How code enforces it:** `record_decision()` does not call `conn.commit()` or `conn.rollback()`. The caller (`approvals.py`) manages the transaction: it calls `BEGIN IMMEDIATE`, then `record_decision()`, then `COMMIT` or `ROLLBACK`. This keeps the approval request update and the claim status update in one atomic transaction.

### G3: The secret key never leaves `approvals.py`

**What must never happen:** The signing key is logged, printed, or stored in version control.

**How code enforces it:** Only `approvals.py` loads the key from `data/approval.key` and passes it to the `links.py` functions. The functions in `links.py` receive the key as a parameter, use it, and return; they don't log or print it. `data/approval.key` is already in `.gitignore`.

## Testing

| Requirement | Test Method | Expected Result |
|---|---|---|
| FR1: Sign and make token | `test_the_signature_is_hmac_sha256_in_hex`, `test_a_good_link_works` | Signature is 64 hex chars; token has four parts; `check_token` returns `("ok", ...)` |
| FR2: Reject tampered tokens | `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused` | Any change to claim, decision, expiry, or signature returns `("invalid", "", "")` |
| FR2: Reject malformed tokens | `test_a_badly_formed_token_is_refused` | Empty string, wrong number of parts, or bad pattern returns `("invalid", "", "")` |
| FR2: Reject expired tokens | `test_an_expired_link_is_refused` | When `now >= expiry`, returns `("expired", claim_id, decision)` |
| FR3: First click wins | `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing` | First call returns `True` and updates the row; second call returns `False` and changes nothing |
| FR3: Don't change decided claims | `test_a_claim_that_is_not_waiting_is_never_changed` | If status is not `manager_review`, return `False` and change nothing |

All tests run with `uv run pytest tests/test_module5.py`. Integration testing uses `uv run approvals.py decide "<link>"` to confirm the full flow works.
