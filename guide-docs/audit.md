# Audit trail: Module 2

## Start, 2026-12-19T05:37:19Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read Module 1 notes and existing code (handler, build_index, handbook_search, tests).
**Decision:** Starting Module 2: RAG over the handbook. Three functions to fill: split_into_rules, search, found_rule_ids.

## Requirements, 2026-12-19T05:40:19Z
**Student said:** "go ahead"
**Done:** Moving to Requirements stage - preparing requirement verification questions.
**Decision:** Proceeding to write questions document.

## Requirements, 2026-12-19T06:11:44Z
**Student said:** "all answers for the requirements are filled , check and continue, if not filled any notify ."
**Done:** Reviewed answers - all five questions answered.
**Decision:** Confirmed interpretations (Q4: return empty list; Q5: strip leading/trailing whitespace). Writing requirements.md now.

## Requirements, 2026-12-19T06:11:44Z
**Student said:** "proceed"
**Done:** Clarified Q4 and Q5 interpretations with student.
**Decision:** Writing requirements document with approved answers.

## Requirements approval, 2026-12-19T06:21:37Z
**Student said:** "proceed"
**Done:** Wrote requirements.md covering FR1 (split_into_rules), FR2 (search), FR3 (found_rule_ids) and guardrails. Checked against Module 2 checklist - all PASS.
**Decision:** Requirements approved. Moving to Execution Plan stage.

## Execution Plan approval, 2026-12-19T06:47:33Z
**Student said:** "go ahead"
**Done:** Wrote execution-plan.md listing three file changes (build_index.py, handbook_search.py twice), tests to run, and what not to change. Checked against checklist - all PASS.
**Decision:** Execution plan approved. Moving to Code Generation Plan stage.

## Code Generation Plan approval, 2026-12-19T06:49:18Z
**Student said:** "go ahead"
**Done:** Wrote code-generation-plan.md with 8 steps covering implementation, unit tests, index building, integration tests, quality checks, and verification. Checked against checklist - all PASS.
**Decision:** Code generation plan approved. Starting implementation.

## Code and test run, 2026-12-19T07:05:28Z
**Student said:** "go ahead"
**Done:** Implemented three functions (split_into_rules, search, found_rule_ids). Tests: pytest 6 passed/1 skipped, build_index "Rules indexed: 12", ask.py FIN-001 cited correctly, FIN-099 not cited, check.py 8/8 passed. All checklist items PASS.
**Decision:** Code and test run approved. Moving to Finish stage.

## Finish, 2026-12-19T07:05:56Z
**Student said:** "go ahead"
**Done:** Writing Finish entry. Module 2 complete: RAG over the handbook with three functions implemented.
**Decision:** Preparing for commit - staging files and running key check.
