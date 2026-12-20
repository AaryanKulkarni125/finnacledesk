# Module 5: Requirement Verification Questions

## Question 1: Token validation order

When checking a token, we need to verify its form, signature, and expiry. Which order catches problems fastest?

**Options:**
- A. Check form first (cheapest), then signature, then expiry
- B. Check expiry first (simplest), then form, then signature
- C. Check signature first (most secure), then form, then expiry
- D. Other (please describe)

**Recommended:** A
**Reason:** A malformed token (wrong number of parts, non-hex signature) can be rejected without expensive cryptographic work. After form is valid, check the signature before trusting the expiry value. Only if signature matches do we know the expiry wasn't tampered with.

[Answer]:

---

## Question 2: What claim ID pattern is valid?

The tests show `EXP-0035` as an example, and `check_token()` docstring says "claim IDs look like EXP-0035". Should the validation enforce this exact pattern?

**Options:**
- A. Accept any non-empty string as a claim ID (most flexible)
- B. Require the pattern `EXP-` followed by digits (matches the example and docstring)
- C. Query the database to check if the claim ID exists (most thorough)
- D. Other (please describe)

**Recommended:** B
**Reason:** The docstring explicitly says "claim IDs look like EXP-0035", which means EXP- followed by digits. This is a format check, not a database check; `approvals.py` checks the database separately.

[Answer]:

---

## Question 3: Expiry validation boundary

The docstring says a token is expired when "now is at or after the expiry". Should `now == expiry` be treated as expired or valid?

**Options:**
- A. Expired: `now >= expiry` (the link stops working exactly at the expiry timestamp)
- B. Valid: `now > expiry` (the link works for one more second, until the timestamp has passed)
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring says "at or after", which is `>=`. The test `test_an_expired_link_is_refused` confirms this: it checks that `check_token(make_token(..., NOW), KEY, NOW)[0] == "expired"`, meaning when now equals the expiry, it's expired.

[Answer]:

---

## Question 4: Empty or whitespace-only tokens

How should `check_token()` handle an empty string or whitespace-only input?

**Options:**
- A. Return `("invalid", "", "")` immediately without further processing
- B. Let the form check catch it (splitting by `.` will fail the parts count check)
- C. Other (please describe)

**Recommended:** A
**Reason:** Faster and clearer to reject empty/whitespace input immediately. The test passes `""` and expects `("invalid", "", "")`.

[Answer]:

---

## Question 5: Hex signature case sensitivity

HMAC output can be uppercase or lowercase hex. Should `check_token()` accept both?

**Options:**
- A. Accept only lowercase (the docstring says "64 lower-case hexadecimal characters")
- B. Accept both uppercase and lowercase (more lenient)
- C. Other (please describe)

**Recommended:** A
**Reason:** The token docstring explicitly says "64 lower-case hexadecimal characters", and `make_token()` must produce lowercase. For security, we enforce exactly what we promise.

[Answer]:

---

## Assumptions

1. **The key is always 32 bytes:** The tests use `KEY = b"k" * 32`, and `approvals.py` creates keys with `secrets.token_bytes(32)`. All cryptographic operations assume this length.

2. **Token components contain no dots:** The token format is `claim_id.decision.expiry.signature`, split by `.`. We assume claim IDs, decisions, and signatures don't contain literal dots (the pattern enforces this for claim IDs and decisions; expiry is digits; signature is hex).

3. **Decision is exactly "approve" or "reject":** The docstring specifies these two exact strings, and `approvals.py` only generates these.

4. **Expiry is a valid integer:** The token's expiry part must parse as an integer (seconds since 1970). A value like "abc" or "1.5" is invalid.

5. **Database error handling is not our concern:** `record_decision()` runs inside a transaction owned by `approvals.py`. If the database query fails (e.g., constraint violation, connection error), the exception propagates; we don't catch it.

6. **No logging or error messages:** These functions return structured data (tuples, booleans) for the caller to interpret. They don't log or print anything, including key material or outcomes.
