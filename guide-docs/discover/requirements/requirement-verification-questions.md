# Requirement verification questions — Module 3a

## Question 1: Return format for employees with no claims
When an employee like E999 (not in the CSV) calls the tool, what should it return?

A. An empty JSON list `[]` ✓ **Recommended**  
B. A JSON object with a message like `{"claims": [], "message": "No claims found"}`  
C. An error saying "Employee not found"  
D. Other (please describe)

**Why:** An empty list is simplest and matches how search results work (no matches = empty list). The test expects this.

[Answer]:Follow A 

---

## Question 2: CSV parsing error handling
If `data/expense_claims.csv` is missing or malformed, what should the tool do?

A. Raise an error that the desk will show to the employee ✓ **Recommended**  
B. Log the error and return an empty list  
C. Return a JSON error object  
D. Other (please describe)

**Why:** A missing data file is a system problem, not a user problem, so it should fail loudly so we notice and fix it.

[Answer]:Follow A

---

## Question 3: Date field format in output
The CSV has dates like `2026-12-07`. Should the output keep them as strings in YYYY-MM-DD format?

A. Yes, return dates as strings in YYYY-MM-DD format ✓ **Recommended**  
B. Convert them to ISO 8601 with time (2026-12-07T00:00:00Z)  
C. Convert them to Unix timestamps  
D. Other (please describe)

**Why:** The test checks for the exact string "2026-12-07", and YYYY-MM-DD is clear and matches what finance teams expect.

[Answer]:Follow A

---

## Question 4: Amount field format
The CSV has amounts like `650` (rupees). Should the output include the currency?

A. Return amounts as plain numbers (650) ✓ **Recommended**  
B. Return amounts with currency symbol ("₹650")  
C. Return amounts with currency code (650 INR)  
D. Other (please describe)

**Why:** The description will say "amounts in rupees", so we don't need to repeat it in every record. Plain numbers are easier for the model to work with.

[Answer]: Follow A

---

## Question 5: Sorting when dates are equal
If two claims have the same `submitted_on` date, what order should they appear in?

A. Keep the CSV order (stable sort) ✓ **Recommended**  
B. Sort by claim_id as a tiebreaker  
C. Sort by amount as a tiebreaker  
D. Other (please describe)

**Why:** The CSV order is predictable and the tests don't check this case, so stable sort is simplest.

[Answer]:Follow A

---

## Question 6: Logging level for successful calls
When the tool successfully returns claims, should it log anything?

A. Log at INFO level: "get_my_expense_claims called by E017, returned 1 claim" ✓ **Recommended**  
B. Log at DEBUG level only  
C. Don't log successful calls  
D. Other (please describe)

**Why:** INFO-level logging matches the `search_handbook` tool's pattern and helps us see the tool is being used without flooding logs.

[Answer]:Follow A

---

## Assumptions

I'm assuming these things unless you tell me otherwise:

1. **All eight CSV columns are required fields** in the output: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. The test checks all eight.

2. **The CSV structure is fixed**: we don't need to handle extra columns or missing columns gracefully; if the CSV format changes, the tool can break until we update it.

3. **Employee IDs are case-sensitive**: "E017" and "e017" are different employees.

4. **The decided_by column** is in the CSV but not tested, so I'll include it in the output for completeness (it's part of the claim data).

5. **Sort order "newest first"** means sorting by the `submitted_on` column in descending order, not by `expense_date`.
