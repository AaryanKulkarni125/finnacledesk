# Module 3a audit trail

## Start, 2026-12-19T08:53:14Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the G.U.I.D.E. workflow, existing MCP server code showing the `search_handbook` tool pattern, test file showing what the new tool must do, and CSV data structure.
**Decision:** Starting module 3a. Next stage is Requirements.


## Requirements, 2026-12-19T09:01:24Z
**Student said:** "go ahead"
**Done:** Starting Requirements stage — preparing verification questions.
**Decision:** Proceeding to write requirement verification questions.


## Requirements (answers received), 2026-12-19T09:28:07Z
**Student said:** "check the requirements file and move ahead"
**Done:** Student approved all recommended answers (A for all six questions).
**Decision:** Proceeding to write requirements.md.


## Requirements (approved), 2026-12-19T09:30:15Z
**Student said:** "go ahead"
**Done:** Requirements approved. Writing execution plan next.
**Decision:** Moving to Execution Plan stage.


## Execution Plan (approved), 2026-12-19T09:38:22Z
**Student said:** "go ahead"
**Done:** Execution plan approved. Moving to Build phase.
**Decision:** Starting Code Generation Plan stage.


## Code Generation Plan (approved), 2026-12-19T09:40:30Z
**Student said:** "go ahead"
**Done:** Code generation plan approved. Starting code implementation.
**Decision:** Moving to Code and Test Run stage (Build phase).


## Code and Test Run (complete), 2026-12-19T09:45:33Z
**Student said:** (waiting for approval)
**Done:** Implemented all 10 steps of the code generation plan. All tests pass: pytest (7/7), tools_check for E017 and E012, check.py (8/8).
**Decision:** Code is ready. Waiting for student approval to move to Finish stage.


## Code and Test Run (approved), 2026-12-19T09:47:12Z
**Student said:** "go ahead"
**Done:** Code approved. All tests pass. Moving to Finish stage.
**Decision:** Starting Finish stage — writing final audit entry, staging files, checking for keys.


## Finish, 2026-12-19T09:54:40Z
**Student said:** (preparing commit)
**Done:** Module 3a complete. The `get_my_expense_claims` tool is implemented in `finnacle_mcp_server/server.py`. Security guardrails enforced: zero inputs (model cannot name an employee), asker read from system (_meta), error on missing asker. All tests pass: pytest 7/7, tools_check for E017 and E012 showing correct employee-specific claims newest-first, check.py 8/8. Ready to stage files and commit.
**Decision:** Files changed: finnacle_mcp_server/server.py (added imports csv and Path, added GetMyExpenseClaimsInput Pydantic model, added get_my_expense_claims tool with @mcp.tool() decorator). Documentation created: guide-docs/ folder with all Discover and Build artifacts. Next: stage files, run key check, commit on student's instruction.
