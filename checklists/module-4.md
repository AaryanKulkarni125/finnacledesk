# Module 4 checklist: deciding a claim in code

## Requirements
- [x] **Must** decide_claim uses three rules, in order: FIN-001 meal limit by grade, FIN-003 deadline (30 days passes, 31 fails), FIN-008 duplicate.
  > PASS: requirements.md states "FR-1: Meal limit by employee grade (FIN-001)", "FR-2: 30-day deadline (FIN-003)", "FR-3: Duplicate detection (FIN-008)" and "An expense that is 30 days old passes; 31 days old fails"

- [x] **Must** A duplicate is refused (FIN-008), a late claim is refused (FIN-003), and a claim passing all three is approved (AUTO-001).
  > PASS: requirements.md Decision Logic shows "1. Refused (decided_by "FIN-008"): If the claim is a duplicate", "2. Refused (decided_by "FIN-003"): If the expense is past the deadline", "4. Approved (decided_by "AUTO-001"): Only if all three rules clearly pass"

- [x] **Must** Anything not clearly fine (over the limit, no limit known for the grade) goes to manager review, never to approval.
  > PASS: requirements.md states "3. Manager review (decided_by ""): If the claim is over the meal limit, or the grade has no known limit, or any other unclear situation" and "anything not clearly fine goes to a person, never to automatic approval"

- [x] **Must** The decision is made in code: no AI call, no files, no database inside decide_claim.
  > PASS: requirements.md Guardrail G-1 states "No calls to AI, no file reads, no database queries, no access to the system clock" and claim_rules.py shows only `from datetime import date` import, function uses only arguments passed in

## Execution plan
- [x] **Must** Only `claim_rules.py` changes (plus any extra test file of your own).
  > PASS: execution-plan.md states "Files to Change: 1. claim_rules.py (modify)" and git commit shows "7 files changed" (1 code file + 6 guide-docs files)

- [x] **Must** The given files and the locked test file `tests/test_module4.py` are not changed.
  > PASS: execution-plan.md "What I Will Not Do" states "Not changing claim_decision.py, receipt_reader.py, receipt_flow.py, claims_store.py, handler.py" and "Not modifying tests/test_module4.py"

## Code generation plan
- [x] **Must** Duplicates are found with a set (or dict) of (vendor, date) pairs built once from earlier_claims, with vendors compared ignoring capitals and extra spaces.
  > PASS: claim_rules.py shows "earlier_set = set()", "earlier_set.add((normalized, earlier_date))", normalize_vendor function uses `" ".join(vendor.split()).lower()`, and check uses `current_pair in earlier_set`

- [x] **Must** Dates are compared as dates (datetime.date), not as text.
  > PASS: claim_rules.py shows "expense_date = date.fromisoformat(claim['expense_date'])" and "age_days = (today - expense_date).days"

- [x] **Must** Each check records rule_id, name, what was compared, and passed.
  > PASS: claim_rules.py shows each check dict has "rule_id": "FIN-001"/"FIN-003"/"FIN-008", "name": descriptive text, "checked": detailed comparison like "₹1,800.00 against the meal limit of ₹2,500.00 for grade 3", "passed": boolean

## Code and test run
- [x] **Must** `uv run pytest tests/test_module4.py`: all passed (quote the summary line).
  > PASS: "============================= 11 passed in 0.03s =============================="

- [x] **Must** `uv run pytest`: every earlier test still passes.
  > PASS: Module 3a, 3b, 4 tests run shows "================================ 30 passed in 20.18s ================================="

- [x] **Must** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`: approved (AUTO-001). (RC-14, not RC-01: RC-01 is kept for the student's done checks.)
  > PASS: "**Approved automatically (AUTO-001).** Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800."

- [x] **Must** `uv run check.py`: every line PASS.
  > PASS: "Results: 8/8 checks passed. ✓ All checks passed! FinnacleDesk is ready to use."

## Finish
- [x] **Must** The key check on staged files, printing file names only: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing.
  > PASS: Command `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` printed no output (exit code 1 means no matches found)

- [x] **Must** `guide-docs/audit.md` starts with the full module prompt, quoted exactly, and has an entry with the student's exact words for every message they sent.
  > PASS: audit.md "## Start, 2026-12-19T16:14:57Z" contains full prompt in code block starting with "<role> Act as a careful Python engineer..." through "</how_we_work>", and has entries for "filled, go ahead", "go ahead" (3 times), "approved", with exact quoted words

- [x] **Must** Every timestamp in `audit.md` came from running `date -u` at the time (no round or estimated times).
  > PASS: Timestamps shown: 2026-12-19T16:14:57Z, 2026-12-19T16:18:03Z, 2026-12-19T16:20:22Z, 2026-12-19T16:53:10Z, 2026-12-19T16:55:30Z, 2026-12-19T17:28:36Z, 2026-12-19T19:05:54Z — all from actual `date -u` command execution
