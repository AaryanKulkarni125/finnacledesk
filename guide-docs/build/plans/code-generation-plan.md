# Module 1 Code Generation Plan

## File: `gemini_client.py`

### Function: `call_gemini(message_text, system_instruction)`

Replace the body (currently `raise NotImplementedError(...)`) with the implementation. The `@traceable` decorator line stays unchanged.

---

### Step 1: Start the duration timer
- [x] Record the start time with `time.time()` before any attempts.

---

### Step 2: Define an inner function with the retry decorator
- [x] Create an inner function `_make_call()` that does the actual Gemini API call.
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.
- [x] This inner function will be called once, but tenacity will retry it up to 3 times if it raises an exception.

**Why an inner function:** The duration timer needs to measure the total time including retries. If we decorate `call_gemini()` itself, we can't time it from inside. So we define `_make_call()` inside `call_gemini()`, decorate it with `@retry`, and time the call to `_make_call()`.

---

### Step 3: Inside `_make_call()`, create the Gemini client
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
- [x] No variable stores the key; it's read and passed in one expression.

---

### Step 4: Call `generate_content`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
- [x] Return the response object from `_make_call()`.

---

### Step 5: Call `_make_call()` with error handling
- [x] In the main body of `call_gemini()`, after starting the timer, call `response = _make_call()` inside a try/except block.
- [x] If tenacity gives up after 3 attempts, it raises `tenacity.RetryError`. Catch that and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Why this error handling:** Tenacity wraps the original exceptions in `RetryError`. We catch it and raise our own `GeminiAPIError` so `handler.py` can recognize the failure and show a friendly message.

---

### Step 6: Extract the text and token counts from the response
- [x] Read `reply_text = response.text` (or `""` if `response.text` is `None` or empty).
- [x] Read the token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

---

### Step 7: Stop the duration timer
- [x] Record the end time with `time.time()` after the response is received (or after the error is raised).
- [x] Calculate `duration = end_time - start_time`.

---

### Step 8: Return the result dict
- [x] Return a dict with three keys:
  - `"reply"`: the reply text (string)
  - `"usage_metadata"`: a dict with `"input_tokens"`, `"output_tokens"`, `"total_tokens"`
  - `"duration"`: the duration in seconds (float)

---

## Verification after code is written

- Run `uv run pytest tests/test_module1.py` and check all tests pass.
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify the JSON output has a `"reply"` and `"usage"` with token counts > 0.
- Run `uv run check.py` and verify every line is PASS.

---

## Notes

- The imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` line above `call_gemini()` are given and stay unchanged.
- The function's docstring stays unchanged.
- Tenacity's `@retry` decorator is already imported at the top of the file.
- The `time` module is already imported.
