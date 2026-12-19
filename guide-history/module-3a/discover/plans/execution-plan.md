# Execution plan — Module 3a

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool (after the comment "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is the MCP server file where all tools live. The comment marks exactly where the new tool goes.

**Changes:**
- Add an empty Pydantic input model (`GetMyExpenseClaimsInput`) with no fields to validate that the tool receives no arguments
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes only `ctx: Context` as a parameter (no other inputs)
  - Reads the asker with `asker_id_from(ctx)` and raises an error if None
  - Reads and parses `data/expense_claims.csv` using Python's `csv` module
  - Filters claims where `employee_id` matches the asker
  - Sorts by `submitted_on` date descending (newest first) with stable sort
  - Returns the claims as JSON
  - Logs at INFO level: how many claims were returned and for which employee
- Write a docstring that describes the tool for the AI model: what it returns, field formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input

## Tests to run

### 1. `uv run pytest tests/test_module3a.py`
All seven tests in the locked test file must pass:
- `test_the_tool_exists` — confirms the tool is registered
- `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033
- `test_claims_come_newest_first` — E012's claims are ordered [EXP-0031, EXP-0027]
- `test_each_claim_has_the_described_fields` — all nine fields present, date format correct
- `test_the_tool_takes_no_inputs` — input schema has no properties
- `test_a_call_with_no_asker_is_refused` — call without meta.asker_id fails with error mentioning "asker"
- `test_an_unknown_employee_gets_no_claims` — E999 gets empty list

### 2. `uv run tools_check.py --as E017`
Must list EXP-0033 (E017's claim) and no other employee's claims.

### 3. `uv run tools_check.py --as E012`
Must list EXP-0031 and EXP-0027 (E012's two claims) in that order, and no other employee's claims.

### 4. `uv run check.py`
All checks must pass (no security issues, no leaked keys, code quality checks pass).

## What we will NOT do

- **No changes to the locked test file** `tests/test_module3a.py` — it's given and must pass as-is
- **No changes to** `mcp_runtime.py`, `handler.py`, or `main.py` — the desk already knows how to call MCP tools
- **No web UI changes** — part 3b (later) will build the agent that decides when to use this tool; for now we only test via command line
- **No employee validation** — if the asker is E999 (not in `data/employees.csv`), we simply return an empty list (they have no claims), not an error
- **No new dependencies** — Python's built-in `csv` module handles CSV parsing; we already have `mcp`, `pydantic`, and `python-dotenv` pinned

## Order of work

1. Add the empty Pydantic input model
2. Write the tool function with the `@mcp.tool()` decorator
3. Write the tool's docstring for the AI model
4. Implement CSV reading and parsing (using Python's `csv.DictReader`)
5. Implement filtering by employee_id
6. Implement sorting by submitted_on descending
7. Add logging at INFO level
8. Add error handling for missing asker_id
9. Run all four test commands and verify they pass
