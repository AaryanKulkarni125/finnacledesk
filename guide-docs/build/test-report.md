# Module 1 Test Report

## Unit Tests: `uv run pytest tests/test_module1.py`

**Result:** ✅ All passed

```
......s                                                                  [100%]
6 passed, 1 skipped in 4.26s
```

**What this tests:**
- Six unit tests in `tests/test_module1.py` all pass, using a fake Gemini client
- One test is skipped (the live test, which needs `RUN_LIVE=1`)
- Tests verify: answer returned, real token counts, question and instruction sent, duration reported, retry on failure, give up after 3 attempts

---

## Integration Test: `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** ✅ Success, real Gemini API called

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant...",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 2.23,
      "tokens": 86
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 42,
    "total_tokens": 86,
    "seconds": 2.23
  }
}
```

**What this confirms:**
- Real Gemini API responds successfully (model `gemini-3.5-flash-lite` is valid)
- Token counts are real and above zero: 44 input, 42 output, 86 total
- Duration is measured: 2.23 seconds
- Handler processes the response correctly and shows usage under the reply

---

## Full Validation: `uv run check.py`

**Result:** ✅ 7/7 checks passed

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply

Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**What this confirms:**
- Environment is configured correctly
- All endpoints work (GET /, GET /api/employees, POST /api/chat)
- Gemini call succeeds
- Handler returns correct response structure
- LangSmith tracing is enabled

---

## Chat Route Test: Direct `POST /api/chat` call

**Result:** ✅ Success

```
Status: 200
Has reply: True
Has usage: True
Input tokens: 39
Output tokens: 24
```

**What this confirms:**
- The chat endpoint (what the UI actually calls) works correctly
- Returns HTTP 200 with reply and usage
- Token counts are real and non-zero

---

## Summary

All four test categories pass:
1. ✅ Unit tests (fake Gemini)
2. ✅ Integration test (real Gemini via CLI)
3. ✅ Full validation (all checks)
4. ✅ Chat route test (FastAPI endpoint)

The implementation correctly:
- Calls Gemini with the question and system instruction
- Returns the answer text
- Returns real token counts from `response.usage_metadata`
- Measures duration including retries
- Retries on failure with exponential backoff (verified by unit tests)
- Gives up after 3 attempts and raises `GeminiAPIError` (verified by unit tests)
