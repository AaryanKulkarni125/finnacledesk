# Code Generation Plan: Module 4 — Claim Decision Logic

## Implementation Steps

### Step 1: Parse the expense date to datetime.date
- [x] Import `datetime` at the top if not already present (only `from datetime import date` is in the file)
- [x] Parse `claim["expense_date"]` string (format "YYYY-MM-DD") to a `date` object using `date.fromisoformat()`
- [x] This allows date arithmetic for the deadline check

### Step 2: Build the duplicate detection set
- [x] Create an empty set for (normalized_vendor, date) pairs
- [x] Loop through `earlier_claims` list
- [x] For each earlier claim: normalize the vendor (lowercase, collapse multiple spaces with `" ".join(vendor.split())`), parse the date
- [x] Add tuple `(normalized_vendor, date_obj)` to the set
- [x] This gives O(1) lookup for duplicate checking

### Step 3: Check FIN-001 (meal limit by grade)
- [x] Get the grade from `claim["grade"]`
- [x] Look up the limit: `rules["meal_limit"].get(grade)`
- [x] If grade not found in dictionary (returns None), the check fails
- [x] If grade found: compare `claim["amount"] <= limit`
- [x] Build the check dict with rule_id="FIN-001", name describing the rule, checked field showing the comparison (e.g., "₹2,500 against the meal limit of ₹2,500 for grade 3"), and passed boolean
- [x] Store this check

### Step 4: Check FIN-003 (30-day deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare: `age <= rules["max_age_days"]`
- [x] Build the check dict with rule_id="FIN-003", name, checked field showing the age and limit, and passed boolean
- [x] Store this check

### Step 5: Check FIN-008 (duplicate detection)
- [x] Normalize the current claim's vendor the same way (lowercase, collapse spaces)
- [x] Create the pair: `(normalized_vendor, expense_date)`
- [x] Check if the pair is in the duplicate set: `pair in earlier_set`
- [x] Build the check dict with rule_id="FIN-008", name, checked field showing vendor and date, and passed boolean
- [x] Store this check

### Step 6: Determine the decision and decided_by
- [x] Create the checks list from the three check dicts
- [x] Determine decision based on priority:
  - If FIN-008 check failed (duplicate): decision="refused", decided_by="FIN-008"
  - Else if FIN-003 check failed (deadline): decision="refused", decided_by="FIN-003"
  - Else if FIN-001 check failed (over limit or unknown grade): decision="manager_review", decided_by=""
  - Else (all three checks passed): decision="approved", decided_by="AUTO-001"

### Step 7: Return the result dictionary
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Verify the structure matches the docstring contract

### Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
- [x] Run `uv run pytest` to verify no regression in earlier modules
- [x] Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` and verify all checks pass
- [x] Review any failures and fix before moving to Finish stage

## Notes

- **Vendor normalization**: Use `" ".join(vendor.split())` which strips leading/trailing spaces and collapses any sequence of whitespace to a single space, then `.lower()` for case-insensitive comparison
- **Date parsing**: `date.fromisoformat(date_string)` handles "YYYY-MM-DD" format directly
- **Check formatting**: The "checked" field should be human-readable. Examples:
  - "₹2,500 against the meal limit of ₹2,500 for grade 3"
  - "Expense date 2026-12-07 is 2 days old (limit: 30 days)"
  - "Vendor 'Cafe Aroma' on 2026-12-07: not found in earlier claims"
- **Function stays pure**: No imports beyond `datetime.date`, no I/O, no side effects
