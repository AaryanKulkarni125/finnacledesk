# Code generation plan — Module 3a

## File: finnacle_mcp_server/server.py

Working in this file after the existing `search_handbook` tool, starting at the comment "# Module 3a: add the get_my_expense_claims tool below this line."

### Step 1: Add the empty Pydantic input model
- [x] Create `class GetMyExpenseClaimsInput(BaseModel):` with only a `pass` statement (no fields)
- [x] Add a docstring: "The checked input of get_my_expense_claims. This tool takes no arguments."

**Why:** This model enforces that the tool accepts zero inputs, so the AI model cannot specify which employee to query. Pydantic will validate that the arguments dictionary is empty.

### Step 2: Add the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add docstring with tool description for the AI model (see step 3)

**Why:** The `@mcp.tool()` decorator registers this function as an MCP tool. The function takes only `ctx: Context` (no other parameters), which combined with the empty Pydantic model means the model cannot pass any arguments. It returns `str` because MCP tools return JSON as a string.

### Step 3: Write the tool's docstring
- [x] Write a docstring that describes:
  - What the tool does ("Get the expense claims for the employee who is asking")
  - That it takes no input ("Takes no input; automatically retrieves claims for the authenticated employee")
  - What it returns ("Returns a JSON list of expense claim objects, newest first")
  - Field descriptions with formats: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD), vendor (string), category (string), amount (number in rupees), status (string), submitted_on (YYYY-MM-DD), decided_by (string or empty)

**Why:** The AI model reads this docstring to understand when and how to use the tool. It must clearly state the return format so the model can interpret the results correctly.

### Step 4: Read and validate the asker
- [x] Call `asker = asker_id_from(ctx)` to get who is asking
- [x] Check `if asker is None:` and `raise ValueError("Cannot retrieve claims: no asker identified in request")`
- [x] Add a logger.info line: `logger.info("get_my_expense_claims called by %s", asker)`

**Why:** This enforces security guardrail GR2: the asker must come from the system (via `_meta`), never from the model. If there's no asker, we fail immediately with a clear error. Logging at INFO level matches the `search_handbook` pattern and helps monitor usage.

### Step 5: Read the CSV file
- [x] Import `csv` at the top of the file (Python built-in, already available)
- [x] Import `Path` from `pathlib` at the top of the file (already imported for other uses)
- [x] Define `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file: `with open(csv_path, encoding="utf-8") as f:`
- [x] Read with `csv.DictReader(f)` into a list: `all_claims = list(csv.DictReader(f))`

**Why:** We use `Path(__file__).parent.parent` to get the project root (server.py is in finnacle_mcp_server/, so parent.parent gives us the project folder). `DictReader` parses CSV into dictionaries with column names as keys, which is exactly what we need. We read all claims into memory (the file is small) so we can filter and sort them.

### Step 6: Filter claims for the asker
- [x] Filter: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker]`

**Why:** This enforces security guardrail GR1 and functional requirement FR1: return only the asker's claims. The comparison is case-sensitive (E017 ≠ e017) as specified in our assumptions.

### Step 7: Sort claims newest first
- [x] Sort by `submitted_on` descending with stable sort: `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

**Why:** This satisfies functional requirement FR2. Python's sort is stable (preserves CSV order for equal dates). The `submitted_on` field is already YYYY-MM-DD format, so lexicographic sorting works correctly (2026-12-02 > 2026-11-21).

### Step 8: Convert amounts to numbers
- [x] For each claim, convert the amount field: `for claim in my_claims: claim["amount"] = int(claim["amount"])`

**Why:** The CSV has amounts as strings ("650"), but the requirements specify "amounts are plain numbers" and the model needs to work with numeric values. We use `int()` because all amounts in the CSV are whole rupees (no decimal points).

### Step 9: Log and return the result
- [x] Add logger.info line: `logger.info("get_my_expense_claims returned %d claim(s) for %s", len(my_claims), asker)`
- [x] Return: `return json.dumps(my_claims, ensure_ascii=False)`

**Why:** Logging the count helps us see the tool is working. `json.dumps()` converts the list of dictionaries to a JSON string. `ensure_ascii=False` preserves Unicode characters in vendor names (like "Café") correctly.

### Step 10: Verify imports are complete
- [x] Ensure these imports exist at the top of the file:
  - `import csv` (new)
  - `from pathlib import Path` (may already exist)
  - `import json` (already exists for search_handbook)
  - `import logging` (already exists)

**Why:** The code won't run without these imports. Most are already there for the existing tool; we're just adding `csv` and possibly `Path`.

---

## After coding: Run all tests

After completing all 10 steps above, run these commands in order and verify the output:

1. `uv run pytest tests/test_module3a.py` — all 7 tests pass
2. `uv run tools_check.py --as E017` — shows EXP-0033 only
3. `uv run tools_check.py --as E012` — shows EXP-0031 and EXP-0027 only, in that order
4. `uv run check.py` — all checks pass

Tick each checkbox as you complete it. If a test fails, fix the issue before moving to the next step.
