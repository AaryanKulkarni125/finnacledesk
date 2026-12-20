# Execution Plan: Module 4 — Claim Decision Logic

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub in `decide_claim()` with the full implementation:
- Parse the expense_date string to `datetime.date`
- Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: amount against meal limit for grade
- Check FIN-003: expense age against 30-day deadline
- Check FIN-008: (vendor, date) pair against the duplicate set
- Determine decision and decided_by based on which rules pass/fail
- Return dict with decision, decided_by, and checks list

**Why only this file:** The contract is already defined in the docstring. `claim_decision.py` gathers inputs and calls this function. The tests are locked. The module scope is to fill in one function.

---

## Tests to Write

**No new test files.** The locked tests in `tests/test_module4.py` cover all requirements:
- All three rules pass → approved (AUTO-001)
- Amount at limit, one rupee over, different grades
- Unknown grade → manager review
- 30 days old passes, 31 days old refused (FIN-003)
- Duplicate detection with case-insensitive and space-normalized vendor matching
- Same vendor on different date is not a duplicate
- Duplicate wins over deadline (priority order)
- Each check describes what was compared

**Tests to run:**
1. `uv run pytest tests/test_module4.py` — the 11 locked tests for this module
2. `uv run pytest` — all tests including earlier modules (ensure no regression)
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test through the chat page
4. `uv run check.py` — Ruff linting and formatting

---

## What I Will Not Do

- **Not changing** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` — these are given and already work
- **Not modifying** `tests/test_module4.py` — the tests are locked
- **Not adding** AI calls, file reads, database queries, or clock access inside `decide_claim()` — it must stay pure
- **Not creating** extra test files unless needed during development (scope is to pass the locked tests)
- **Not adding** features beyond the three rules — suggestions at the end only

---

## Work Breakdown

This is one unit of work: implement `decide_claim()` with three business rules, test it, and verify integration.

**Estimate:** One function, approximately 60-80 lines including comments and the checks list construction. The logic is straightforward: three rule checks, decision priority, and formatting the return value.

**Risk:** None. The contract is explicit, the tests show exact behavior, and the function has no external dependencies.
