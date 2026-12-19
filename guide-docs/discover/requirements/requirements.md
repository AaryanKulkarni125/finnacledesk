# Requirements: Module 4 — Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three business rules that determine whether an expense claim is approved, refused, or sent to a manager for review. The function must be pure Python—no AI calls, no file access, no database queries—so it's fast, testable, and impossible to manipulate through prompt injection.

## Functional Requirements

### FR-1: Meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits from the rule card are:
- Grade 1: ₹1,500
- Grade 2: ₹2,000  
- Grade 3: ₹2,500

**Passes when:** `amount <= meal_limit[grade]`  
**Fails when:** Amount exceeds the limit, or the employee's grade is not in the meal_limit dictionary (empty string or unknown grade)

**Test:** Check if `claim["amount"]` is at or under `rules["meal_limit"][claim["grade"]]`. An amount exactly at the limit passes. An unknown grade goes to manager review (not approved, not refused).

---

### FR-2: 30-day deadline (FIN-003)
An expense claim must be filed within 30 calendar days of the expense date. An expense that is 30 days old passes; 31 days old fails.

**Passes when:** `(today - expense_date).days <= 30`  
**Fails when:** The expense is more than 30 days old

**Test:** Parse `claim["expense_date"]` as a `datetime.date`, calculate the age in days, and compare against `rules["max_age_days"]`. A claim filed on day 30 passes; day 31 is refused with `decided_by="FIN-003"`.

---

### FR-3: Duplicate detection (FIN-008)
A claim is a duplicate if another claim from the same employee has the same vendor and the same expense date. Vendor matching is case-insensitive and ignores extra spaces: "Cafe  Aroma" matches "CAFE AROMA".

**Passes when:** No earlier claim has the same (normalized vendor, date) pair  
**Fails when:** An earlier claim matches both vendor and date

**Test:** Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start. Normalize by converting to lowercase and collapsing multiple spaces to a single space. Check if the current claim's pair is in the set. Same vendor on a different date is not a duplicate.

---

## Decision Logic

The function checks all three rules in order (FIN-001, FIN-003, FIN-008) and records each check with its result. The final decision follows this priority:

1. **Refused (decided_by "FIN-008")**: If the claim is a duplicate  
2. **Refused (decided_by "FIN-003")**: If the expense is past the deadline (and not a duplicate)  
3. **Manager review (decided_by "")**: If the claim is over the meal limit, or the grade has no known limit, or any other unclear situation  
4. **Approved (decided_by "AUTO-001")**: Only if all three rules clearly pass

The rule is: anything not clearly fine goes to a person, never to automatic approval. A refusal from the business rules (deadline or duplicate) always stands.

---

## Guardrails

**G-1: Pure function**  
`decide_claim()` receives everything it needs as arguments. No calls to AI, no file reads, no database queries, no access to the system clock. This makes it impossible to fool through prompt injection and easy to test with any date or any set of earlier claims.

**Code enforces:** The function signature accepts only four arguments: `claim`, `rules`, `earlier_claims`, `today`. No imports of `claims_store`, `app_now`, or any AI client. Only `datetime.date` for date parsing.

---

**G-2: Conservative approval**  
Approval is only for claims that clearly pass all three rules. Any ambiguity—unknown grade, missing data, edge case—goes to manager review, never to approval. A refusal is final.

**Code enforces:** The decision logic returns "approved" only when all three checks pass and the grade is found in the meal_limit dictionary. Any other path (over limit, no grade, past deadline, duplicate) goes to "manager_review" or "refused".

---

**G-3: Efficient duplicate checking**  
With hundreds or thousands of earlier claims, checking duplicates must be fast. Build the set of (vendor, date) pairs once, then each lookup is O(1).

**Code enforces:** Normalize all earlier claims into a set at the start of the function. Each duplicate check is a single `in` test against the set, not a loop over the list.

---

**G-4: Audit trail**  
Every decision must be explainable. The return value includes a "checks" list showing what was compared for each rule and whether it passed.

**Code enforces:** Each check is a dict with `rule_id`, `name`, `checked` (a plain-English description of what was compared), and `passed` (boolean). All three checks are always recorded, even if a rule fails.

---

## How Requirements Will Be Tested

**Test 1: All three rules pass → approved**  
Claim: ₹1,200, grade 3, expense date 2 days ago, vendor "Cafe Aroma", no earlier claims.  
Expected: `decision="approved"`, `decided_by="AUTO-001"`, all three checks pass.  
Verifies: FR-1, FR-2, FR-3, Decision Logic rule 4

---

**Test 2: Exactly at the meal limit → approved**  
Claim: ₹2,500, grade 3.  
Expected: `decision="approved"` (₹2,500 is at the limit, not over).  
Verifies: FR-1 boundary condition

---

**Test 3: One rupee over the meal limit → manager review**  
Claim: ₹2,501, grade 3.  
Expected: `decision="manager_review"`, `decided_by=""`, FIN-001 check fails.  
Verifies: FR-1, Guardrail G-2

---

**Test 4: Meal limit depends on grade**  
Claim: ₹1,800, grade 1 → manager review (over ₹1,500 limit).  
Claim: ₹1,800, grade 2 → approved (under ₹2,000 limit).  
Verifies: FR-1 reads the correct limit for each grade

---

**Test 5: Unknown grade → manager review**  
Claim: grade is empty string "".  
Expected: `decision="manager_review"` (not approved, not refused).  
Verifies: FR-1, Guardrail G-2

---

**Test 6: Expense 30 days old → passes**  
Expense date: 30 days before today.  
Expected: `decision="approved"`, FIN-003 check passes.  
Verifies: FR-2 boundary (30 days passes)

---

**Test 7: Expense 31 days old → refused by FIN-003**  
Expense date: 31 days before today.  
Expected: `decision="refused"`, `decided_by="FIN-003"`, FIN-003 check fails.  
Verifies: FR-2 boundary (31 days fails)

---

**Test 8: Duplicate vendor and date → refused by FIN-008**  
Earlier claim: vendor "CAFE AROMA", date "2026-12-07".  
Current claim: vendor "Cafe  Aroma ", date "2026-12-07" (extra spaces, different case).  
Expected: `decision="refused"`, `decided_by="FIN-008"`, FIN-008 check fails.  
Verifies: FR-3, case-insensitive and space-normalized matching

---

**Test 9: Same vendor, different date → not a duplicate**  
Earlier claim: vendor "Cafe Aroma", date "2026-12-02".  
Current claim: vendor "Cafe Aroma", date "2026-12-07".  
Expected: `decision="approved"`, FIN-008 check passes.  
Verifies: FR-3 requires both vendor and date to match

---

**Test 10: Duplicate wins over deadline**  
Earlier claim: vendor "Cafe Aroma", date "2026-11-01" (38 days ago).  
Current claim: same vendor and date (also 38 days old, so it fails both FIN-003 and FIN-008).  
Expected: `decided_by="FIN-008"` (duplicate is checked last and takes priority).  
Verifies: Decision Logic rule 1 (duplicate refusal wins)

---

**Test 11: Each check describes what was compared**  
Every check has a non-empty `"checked"` field with a plain-English description.  
Example: "₹2,600 against the meal limit of ₹2,500 for grade 3".  
Verifies: Guardrail G-4

---

**Integration test: File a receipt through the chat page**  
Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then confirm with `"Yes, file it"`.  
Expected: "Approved automatically (AUTO-001)" (RC-14 is a valid meal receipt under the limit).  
Verifies: The function integrates correctly with `claim_decision.py` and the full flow.

---

**Code quality: All tests pass**  
Run `uv run pytest tests/test_module4.py` and `uv run pytest` (all modules).  
Run `uv run check.py` (Ruff linter and formatting).  
Expected: All pass.  
Verifies: The implementation is correct, doesn't break earlier modules, and follows code standards.
