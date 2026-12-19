"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date to datetime.date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    # Normalize vendor: lowercase and collapse multiple spaces to single space
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.split()).lower()
    
    earlier_set = set()
    for earlier in earlier_claims:
        normalized = normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((normalized, earlier_date))
    
    # Step 3: Check FIN-001 (meal limit by grade)
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is None:
        # Grade not found in the meal_limit dictionary
        fin001_passed = False
        fin001_checked = f"Grade '{grade}' has no known meal limit"
    else:
        amount = claim["amount"]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against the meal limit of ₹{limit:,.2f} for grade {grade}"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 (30-day deadline)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense filed within deadline",
        "checked": f"Expense date {expense_date} is {age_days} days old (limit: {max_age_days} days)",
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 (duplicate detection)
    current_vendor_normalized = normalize_vendor(claim["vendor"])
    current_pair = (current_vendor_normalized, expense_date)
    is_duplicate = current_pair in earlier_set
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"Vendor '{claim['vendor']}' on {expense_date}: found in earlier claims"
    else:
        fin008_checked = f"Vendor '{claim['vendor']}' on {expense_date}: not found in earlier claims"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 6: Determine the decision and decided_by
    checks = [fin001_check, fin003_check, fin008_check]
    
    if not fin008_passed:
        # Duplicate: refused by FIN-008
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline: refused by FIN-003
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or unknown grade: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules pass: approved
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result dictionary
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
