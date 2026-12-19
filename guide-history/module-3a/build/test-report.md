# Test report — Module 3a

## Test run timestamp
2026-12-19T09:45:30Z

## 1. pytest tests/test_module3a.py

**Command:** `uv run pytest tests/test_module3a.py -v`

**Result:** All 7 tests passed

**Output summary line:**
```
============================= 7 passed in 14.16s ==============================
```

**Tests that passed:**
- `test_the_tool_exists` — Tool is registered with MCP server
- `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033
- `test_claims_come_newest_first` — E012's claims are ordered [EXP-0031, EXP-0027]
- `test_each_claim_has_the_described_fields` — All 9 fields present, correct date format
- `test_the_tool_takes_no_inputs` — Input schema has no properties (model cannot name employee)
- `test_a_call_with_no_asker_is_refused` — Call without meta.asker_id fails with error mentioning "asker"
- `test_an_unknown_employee_gets_no_claims` — E999 gets empty list []

## 2. tools_check.py --as E017

**Command:** `uv run python tools_check.py --as E017`

**Result:** SUCCESS — Lists only EXP-0033 (E017's claim), no other employee's claims

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verification:** 
- ✓ Shows only EXP-0033
- ✓ employee_id is E017
- ✓ No claims from E012, E013, E014, or E016

## 3. tools_check.py --as E012

**Command:** `uv run python tools_check.py --as E012`

**Result:** SUCCESS — Lists only E012's 2 claims in correct order (newest first)

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Verification:**
- ✓ Shows only claims where employee_id is E012
- ✓ Order is [EXP-0031, EXP-0027] (newest first by submitted_on: 2026-12-02 before 2026-11-21)
- ✓ No claims from other employees

## 4. check.py

**Command:** `uv run python check.py`

**Result:** All 8 checks passed

**Output summary line:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks that passed:**
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- PASS: POST /api/chat returns reply, steps, usage
- PASS: Gemini answers test question
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply
- PASS: Handbook index exists

## Summary

All four success criteria are met:

1. ✅ `uv run pytest tests/test_module3a.py` — 7 passed in 14.16s
2. ✅ `uv run tools_check.py --as E017` — Lists EXP-0033 only
3. ✅ `uv run tools_check.py --as E012` — Lists EXP-0031 and EXP-0027 only, in correct order
4. ✅ `uv run check.py` — 8/8 checks passed

The `get_my_expense_claims` tool is working correctly. It returns only the asker's claims, sorted newest first, with all fields in the correct format. The security guardrails are enforced: the model cannot name an employee (zero inputs), and the asker comes from the system (_meta), not the model.
