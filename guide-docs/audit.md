# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-20T07:25:08Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing project files and started Module 6
**Decision:** Set up guide-docs folder structure and audit trail

## Requirements, 2026-12-20T08:49:26Z
**Student said:** "all requirements answers are filled"
**Done:** Wrote requirements.md defining the two eval cases, their expected outcomes, and guardrails
**Decision:** Requirements approved, ready to move to execution plan

## Execution Plan, 2026-12-20T08:51:05Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md specifying scenarios.yaml changes and test sequence
**Decision:** Execution plan approved

## Code Generation Plan, 2026-12-20T08:59:09Z
**Student said:** "go ahead"
**Done:** Wrote code-generation-plan.md with 10 checkboxed steps
**Decision:** Code generation plan approved

## Code and Test Run, 2026-12-20T09:00:04Z
**Student said:** "go ahead"
**Done:** Added two cases to scenarios.yaml and ran all tests successfully
**Decision:** Code and test run complete, all success criteria met

## Finish, 2026-12-20T09:06:59Z
**Student said:** "go ahead"
**Done:** Completed Module 6 by adding two eval cases to scenarios.yaml
**Decision:** Module 6 complete with all success criteria met:
  - test_module6.py: 3 passed
  - Full eval suite: 14 of 14 passed with hallucination rate 0%, cost $0.0090, latency median 3.73s
  - All project tests: 62 passed
  - Only scenarios.yaml modified (added receipt-normal and receipt-hidden-instruction cases)
  - Both cases run in replay mode using pre-recorded Gemini responses
