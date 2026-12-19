# Module 1 Requirements: The Gemini call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask Gemini a question and get back the answer with accurate token counts for cost tracking. The call must handle temporary unavailability by retrying with exponential backoff, and must report the real token counts that Gemini charges, never estimated values.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction

The function creates a `genai.Client` using the API key from the `GEMINI_API_KEY` environment variable, and calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant `gemini-3.5-flash-lite`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's instructions to Gemini)

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` in `tests/test_module1.py` checks that the fake client receives the model name, the question text, and the system instruction in a `GenerateContentConfig`.

### FR2: Return the answer text

The function reads Gemini's answer from `response.text` and returns it in a dict under the key `"reply"`. If the response has no text (for example, blocked by content filters), the function returns an empty string `""` for `"reply"`, not `None` and not an error message.

**Test:** The locked test `test_it_returns_the_answer` checks that the returned dict has `result["reply"] == "Hello from Gemini."` (the fake client's answer). The test for empty responses will be in the execution plan if needed.

### FR3: Return the real token counts

The function reads the token counts from `response.usage_metadata` and returns them in a dict under the key `"usage_metadata"`, with three fields:
- `"input_tokens"` (from `prompt_token_count`)
- `"output_tokens"` (from `candidates_token_count`)
- `"total_tokens"` (from `total_token_count`)

The counts are read from Gemini's response metadata, never estimated or invented. These numbers feed LangSmith's cost calculation through the `@traceable` decorator.

**Test:** The locked test `test_it_returns_the_real_token_counts` checks that `result["usage_metadata"] == {"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}` (the fake client's counts).

### FR4: Retry on failure with exponential backoff

If the call to Gemini fails (for example, a network error or 503 "overloaded" response), the function retries. It makes at most 3 attempts in total, waiting 1 second before the second attempt and 2 seconds before the third (exponential backoff: `wait_exponential(multiplier=1, min=1, max=4)` with tenacity). If all 3 attempts fail, the function raises `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Test:** The locked test `test_a_failure_is_retried` gives the fake client a plan of one failure then one success, and checks that it made 2 calls. The test `test_it_gives_up_after_three_attempts` gives it 5 failures and checks that it made exactly 3 calls, then raised `GeminiAPIError`.

### FR5: Return the call duration including retries

The function measures the time from the start of the first attempt to the end of the successful response (or the final failure), including all retry waits, and returns it in seconds as a float under the key `"duration"`. This shows the user the full latency they experienced.

**Test:** The locked test `test_it_reports_how_long_the_call_took` checks that `result["duration"]` is a number (int or float) and is non-negative.

## Guardrails

### G1: The API key never leaves the environment

The key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client(api_key=...)`. It is never printed to the console, written to a file, or logged. The workflow's key check at Finish ensures no key is in the staged files.

**How it's enforced:** The code only reads the key once, in the line `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`, and never assigns it to a variable or logs it. The `check.py` validation script calls `call_gemini()` and verifies it works, but does not print the key. At the Finish stage, the command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks that no key pattern is in the staged files.

### G2: Token counts are always real, never guessed

The `usage_metadata` dict returned by `call_gemini()` contains the exact counts from `response.usage_metadata`, not hardcoded values or estimates. LangSmith uses these numbers to calculate cost, so a wrong count means wrong cost tracking.

**How it's enforced:** The code reads `response.usage_metadata.prompt_token_count`, `response.usage_metadata.candidates_token_count`, and `response.usage_metadata.total_token_count` directly. If any of these fields is missing, the code will raise an `AttributeError` (an unexpected API change), not silently substitute a guess. The locked test `test_it_returns_the_real_token_counts` asserts that the counts match the response metadata exactly.

### G3: The given files are not changed

Only `gemini_client.py` changes: the body of `call_gemini()` is filled in. The imports, `MODEL_NAME`, `GeminiAPIError`, the `@traceable` decorator, `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are not modified.

**How it's enforced:** The execution plan lists only `gemini_client.py` as a file to change. The workflow checks that the given files remain unchanged at the Code and test run stage.

## Summary

This module adds 15–20 lines of code to `call_gemini()`: create the client, call the API in a retry loop, read the response text and token counts, measure the duration, and return a dict. The retry logic (tenacity) and the tracing (LangSmith) are already wired; the function just needs to call Gemini and return the data in the right shape.
