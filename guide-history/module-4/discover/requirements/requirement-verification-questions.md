# Requirements Verification Questions: Module 4

## Question 1: Grade with no limit
When an employee's grade is empty string "" or not found in the meal_limit dictionary, the claim should go to manager review. Is this the correct interpretation?

A. Yes, unknown grade → manager_review  
B. Unknown grade should refuse the claim  
C. Unknown grade should use a default limit  
D. Other (please describe)

**Recommended: A** — The docstring says "anything not clearly fine goes to manager_review" and an unknown grade isn't clearly fine.

[Answer]: Follow A

---

## Question 2: Vendor normalization for duplicates
The rule says compare vendors "ignoring capitals and extra spaces". Should I:

A. Convert to lowercase and collapse multiple spaces to single space: "Cafe  Aroma " → "cafe aroma"  
B. Convert to lowercase and strip all spaces: "Cafe  Aroma " → "cafearoma"  
C. Just case-insensitive comparison with strip: "Cafe  Aroma " → "cafe aroma" (normalized once)  
D. Other (please describe)

**Recommended: A** — Collapsing spaces handles both "Cafe  Aroma" and "CAFE AROMA" as duplicates, which is the most practical interpretation.

[Answer]: Follow A

---

## Question 3: Date comparison for deadline
The rule says "an expense at most max_age_days old passes (30 days passes, 31 fails)". Should the age calculation be:

A. `(today - expense_date).days <= max_age_days` (30 days old passes, 31 fails)  
B. `(today - expense_date).days < max_age_days` (29 days passes, 30 fails)  
C. Other (please describe)

**Recommended: A** — The docstring explicitly states "30 days passes, 31 fails" and the test `test_thirty_days_old_passes` confirms expense_date "2026-11-09" passes when today is "2026-12-09" (exactly 30 days).

[Answer]: Follow A

---

## Question 4: Order of rule checking
The docstring says "in this order" for the three rules. If a claim fails multiple rules, should I:

A. Check all three rules always, record all checks, but report decision based on first failure  
B. Stop at the first failure and return immediately  
C. Other (please describe)

**Recommended: A** — The test `test_a_duplicate_wins_over_the_deadline` shows decided_by is "FIN-008" when both rules fail, confirming duplicate (checked last) wins. The return type includes a "checks" list suggesting all checks are recorded.

[Answer]: Follow A 

---

## Question 5: Amount exactly at the limit
The rule says "amount at or under the limit for the employee's grade passes". The test confirms amount=2500 with limit=2500 should pass. No question here, just confirming this is clear.

[Answer]: Confirmed

---

## Question 6: Checks structure
Each check should include `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. The "checked" field should describe what was compared in plain English. For example:

- FIN-001: "₹2,600 against the meal limit of ₹2,500 for grade 3"
- FIN-003: "Expense date 2026-11-08 is 31 days old (limit: 30 days)"
- FIN-008: "Vendor 'Cafe Aroma' on 2026-12-07: found in earlier claims" or "not found in earlier claims"

Is this level of detail appropriate?

A. Yes, this level of detail is good  
B. More detail needed (please specify)  
C. Less detail, just the values compared  
D. Other (please describe)

**Recommended: A** — The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is non-empty. The examples match how `claim_decision.py` formats other checks.

[Answer]: Follow A

---

## Assumptions

1. **Date string format**: The `expense_date` in the claim dict is a string in "YYYY-MM-DD" format, which I'll parse to `datetime.date` for comparison.

2. **Earlier claims format**: Each item in `earlier_claims` has at least "vendor" (string) and "expense_date" (string in "YYYY-MM-DD" format).

3. **Amount type**: The claim's "amount" is a number (int or float), not a string.

4. **Duplicate definition**: A duplicate is defined strictly as same vendor (normalized) AND same date. Same vendor on different dates is not a duplicate.

5. **Rule priority**: When multiple rules fail, the order of precedence for `decided_by` is FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (limit), based on the test `test_a_duplicate_wins_over_the_deadline`.

6. **Manager review conditions**: Goes to manager_review when: amount over limit, grade not in meal_limit dictionary, or any other unclear situation. Never goes to "approved" unless all three rules clearly pass.
