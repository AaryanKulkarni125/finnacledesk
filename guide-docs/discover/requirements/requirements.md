# Requirements — Module 3a: get_my_expense_claims tool

## Goal

Add a secure tool to the FinnacleDesk MCP server that lets employees see their own expense claims. The tool prevents the AI model from naming an employee (security by design), reads who is asking from the system, and returns only that employee's claims in newest-first order.

## Functional requirements

### FR1: Tool returns employee-specific claims only
The `get_my_expense_claims` tool reads `data/expense_claims.csv` and returns a JSON list of expense claims for the employee whose ID is in the request's `_meta.asker_id` field. Each claim includes all eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on, and decided_by.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes. When E017 calls the tool, the result contains only EXP-0033 (E017's claim), not claims belonging to E012, E013, E014, or E016.

### FR2: Claims are sorted newest first
Claims are sorted by the `submitted_on` date in descending order (most recent submission first). If two claims have the same date, they keep their CSV order (stable sort).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes. When E012 calls the tool, the result is [EXP-0031, EXP-0027], because EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21.

### FR3: Output format matches specification
Each claim is a JSON object with nine fields. Dates are strings in YYYY-MM-DD format. Amounts are plain numbers (rupees, no currency symbol). Unknown employees get an empty list.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, confirming all fields are present and dates are formatted correctly. `test_an_unknown_employee_gets_no_claims` passes, confirming E999 (not in the CSV) gets `[]`.

### FR4: Tool description guides the AI model
The tool's docstring tells the model what the tool does, what it returns (JSON list of claims with field descriptions), and that it takes no input. The description states that dates are YYYY-MM-DD and amounts are in rupees.

**Test:** Read the tool's docstring in the final code and confirm it describes the return format and states "Takes no input".

## Guardrails (security requirements)

### GR1: The model cannot choose which employee to query
The tool accepts zero input parameters. A Pydantic model with no fields validates the (empty) input. This guarantees the AI model has no way to put an employee ID in the tool call.

**How enforced:** The tool function signature has no parameters except `ctx: Context`. An empty Pydantic class (e.g., `class GetMyExpenseClaimsInput(BaseModel): pass`) validates the input.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, checking that the tool's input schema has no properties.

### GR2: Asker identity comes from the system, never the model
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk (via `mcp_runtime.py`) sets this in `_meta` for every tool call; the model never sees it and cannot change it.

**How enforced:** The code uses `asker_id_from(ctx)` (the helper already in the file) to read the asker. If `asker_id` is None, the tool raises an error.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming that a call with no `_meta.asker_id` fails with an error message mentioning "asker".

### GR3: System errors fail loudly
If `data/expense_claims.csv` is missing or malformed, the tool raises an error (it does not return an empty list). This ensures we notice and fix system problems immediately.

**How enforced:** The CSV-reading code does not catch FileNotFoundError or CSV parsing exceptions. Python's default behavior is to raise the error, which the MCP runtime returns as `isError: true`.

**Test:** Manual check: temporarily rename the CSV file and call the tool; confirm it fails with an error, not an empty result.

## Logging

The tool logs at INFO level when called: "get_my_expense_claims called by {asker_id}, returned {count} claim(s)". This matches the pattern of `search_handbook` and helps monitor tool usage without flooding logs.

**Test:** Run `uv run tools_check.py --as E017` and check the terminal for the INFO log line.
