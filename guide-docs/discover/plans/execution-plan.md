# Module 1 Execution Plan

## Files to change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` (currently raises `NotImplementedError`).

**What stays the same:** The imports, `MODEL_NAME`, `GeminiAPIError` class definition, and the `@traceable` decorator line above the function. These are given and must not change.

**Lines of code to add:** About 15–20 lines inside the function body.

## Files that do NOT change

- `handler.py`: already calls `call_gemini()` and handles the returned dict
- `main.py`: the FastAPI server
- `ask.py`: the CLI command
- `check.py`: the validation script
- `ui/`: the chat page
- `tests/test_module1.py`: the locked tests (if I want extra tests, I'll add a new file like `tests/test_module1_extra.py`)
- `pyproject.toml`: the library versions stay as given

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module1.py`  
   Six tests in the locked file, using a fake Gemini client. The live test is skipped (needs `RUN_LIVE=1`).

2. **Integration check with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012`  
   Calls the real Gemini API through `handler.py` → `call_gemini()`. Should print a JSON response with `"reply"` text and `"usage"` showing real token counts above zero.

3. **Full validation:** `uv run check.py`  
   Runs all setup checks including a live Gemini call, the chat endpoint, and the employees endpoint.

4. **Chat page route test:** A `POST /api/chat` test using FastAPI's `TestClient` (this is in `check.py`, which calls the route directly).

## What I will NOT do

- I will not add error handling for a missing or invalid API key (assumption 5: the student already has a working key in `.env`).
- I will not change the model name or verify it against Google's model list at this stage (assumption 1: I'll check it at the Code and test run stage if the live test fails).
- I will not add filtering to retry only specific exception types (assumption 4: tenacity will retry all exceptions, which is acceptable for this module's scope).
- I will not add extra logging beyond what's already in the given code.
- I will not change the return dict structure or add extra fields beyond `"reply"`, `"usage_metadata"`, and `"duration"`.

## Summary

This is a one-file change: about 20 lines in `gemini_client.py` to call Gemini, handle retries with tenacity, read the response text and token counts, measure the duration, and return the dict. The tests are already written and locked. The integration points (`handler.py`, the `@traceable` decorator, the test framework) are given and working.
