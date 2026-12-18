# Module 1 requirement verification questions

Before writing the requirements document, I need your answers to confirm the design. Each question has options A to D and "Other" if you have a different preference. I've marked my recommendation with **[Recommended]** and explained why.

---

## Question 1: Retry behavior when Gemini is temporarily unavailable

When a call to Gemini fails (for example, with a 503 "overloaded" error), how should the retry wait times grow?

A. Wait 1 second, then 2 seconds, then 4 seconds (doubles each time).  
   **[Recommended]** This is what the module prompt suggests with `wait_exponential(multiplier=1, min=1, max=4)`: the wait starts at 1 second, doubles to 2, and is capped at 4.

B. Wait 1 second, then 1 second, then 1 second (fixed wait).  
   Less effective: if the service is overloaded, hitting it at the same rate won't help.

C. Wait 2 seconds, then 4 seconds, then 8 seconds (doubles, starting higher).  
   Slower recovery, but reduces load on the service more.

D. Wait randomly between 1 and 4 seconds each time.  
   Adds randomness to avoid thundering herd, but the module prompt specifies exponential.

Other (please describe):

[Answer]: AFollow option A . 

---

## Question 2: What to include in the GeminiAPIError message after all retries fail

After three failed attempts, `call_gemini()` raises `GeminiAPIError`. What message should it contain?

A. "Gemini API unavailable after 3 attempts" (short, as the module prompt requests).  
   **[Recommended]** The user sees the friendly apology from `handler.py`, not this message; this is for logs and debugging.

B. The full text of the last exception from Gemini.  
   Could be long and confusing; the module prompt asks for "a short message".

C. "Service unavailable" (even shorter).  
   Loses the detail that retries happened.

D. No message, just raise `GeminiAPIError()`.  
   Makes debugging harder.

Other (please describe):

[Answer]: A

---

## Question 3: What to return if Gemini's response has no text

Sometimes an AI call succeeds but returns no text (for example, if content filters blocked the response). What should `call_gemini()` return for the "reply" field?

A. An empty string `""`, as the docstring says: "the answer's text ("" if there is none)".  
   **[Recommended]** The docstring already specifies this; `handler.py` will show the empty reply to the user.

B. A fallback message like "No response available".  
   Changes the return contract; the caller should decide how to present an empty reply.

C. Raise an exception, treating it as a failure.  
   The call succeeded; an empty response is not necessarily an error.

D. Return `None` for the reply field.  
   Breaks the contract (the dict should have a "reply" string).

Other (please describe):

[Answer]: A

---

## Question 4: Duration measurement scope

The returned `duration` should include the time spent on retries, so LangSmith shows the full time the user waited. Where should the timer start and stop?

A. Start before the first attempt, stop after the successful response or the final failure.  
   **[Recommended]** This is the total time the desk waits for Gemini, including retries.

B. Start before the first attempt, stop after the first attempt (ignore retry time).  
   Understates the real latency the user experiences.

C. Measure only the successful call's time (if retries happened, ignore the failed attempts).  
   Also understates latency.

D. Return the average time per attempt.  
   Confusing and not useful for cost tracking.

Other (please describe):

[Answer]: A

---

## Assumptions

I am making these assumptions based on the module prompt, the existing code, and the locked tests. If any of these is wrong, let me know in your answers.

1. **The model name `gemini-3.5-flash-lite` is correct.** I will verify this against Google's API documentation before the live test, and if it's wrong or deprecated, I'll flag it at that stage rather than stopping now.

2. **The retry decorator from tenacity wraps the Gemini call itself, not the whole function.** The duration timer needs to wrap the retrying call, so it includes wait times. I'll define an inner function decorated with `@retry` and time the call to that inner function.

3. **The `usage_metadata` fields are always present in a successful response.** The tests assume `prompt_token_count`, `candidates_token_count`, and `total_token_count` exist. If they're missing, that's an unexpected API change and should raise an error.

4. **Only network or availability errors (like 503) should be retried.** Programming errors (like a wrong API key or malformed request) should fail immediately, not retry three times. Tenacity retries all exceptions by default; I'll keep that behavior unless you want to filter.

5. **The student already has a valid `GEMINI_API_KEY` in `.env`.** The setup check (`check.py`) runs a live call, so the key must already work. I won't add key validation logic to `call_gemini()`.

---

**Next step:** After you answer, I'll write `guide-docs/discover/requirements/requirements.md` for your approval.
