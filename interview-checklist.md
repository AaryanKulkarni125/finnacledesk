# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Architecture:** The chat page (at `ui/index.html`) sends messages to the server (`main.py` on port 8000), which calls `handle()` in `handler.py`. The handler calls `call_gemini()` in `gemini_client.py` to ask Gemini, then returns the reply with token counts and timing to show in the UI. I built the Gemini call; the desk structure around it was given. This separation means the AI call can be tested independently and swapped later (for example, to a different model) without touching the server or UI.

2. **How we know the answer is right:** The desk searches the handbook with `search()` in `handbook_search.py`, which uses semantic similarity (Gemini embeddings and Chroma's cosine distance) to find the 5 closest rules. Each passage gets a score from 0 to 1 (line 51: `score = max(0.0, min(1.0, 1.0 - distance))`), and the handler shows this as confidence: "verified" if the best match is 0.7 or higher, "partial" if lower. When I asked "What is my meal limit?", the reply cited FIN-001 with score 0.71 (verified). The critical check is in `found_rule_ids()` (line 65-74): it extracts all rule IDs from Gemini's reply, but only returns those that were actually in the search results. When I asked about "rule FIN-099" (which doesn't exist), the reply correctly said it's not in the handbook, and no citation appeared—FIN-099 was filtered out because it wasn't in the passages. This prevents hallucinated sources from ever being shown to the finance team.

3. (Modules 3a, 3b, 4, 5 will fill this in)

4. **API failures and retries:** When Gemini returns an error (like 503 "overloaded"), `call_gemini()` retries up to 3 times with exponential backoff: 1 second, then 2 seconds, then 4 seconds between attempts. After 3 failures it raises `GeminiAPIError`, which `handler.py` catches and turns into the friendly message "I apologize, but I'm having trouble connecting right now." I verified this works by running the unit test `test_it_gives_up_after_three_attempts`, which confirms exactly 3 calls are made before the error is raised. The retry logic uses tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

5. **Data sent to the model:** The model receives only the employee's question text and a system instruction that says "You are FinnacleDesk" (defined in `handler.py`). The API key is read from `.env` (never hardcoded), and I confirmed no keys are in the committed files with `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` which found nothing. The employee ID comes from the UI's dropdown, not from the message text, so a user can't impersonate someone by typing their ID in the chat.

6. **Data structures:** The retry mechanism uses exponential backoff (a wait that doubles each time: 1s, 2s, 4s), which gives a busy service time to recover instead of hammering it at the same rate. This is in the `@retry` decorator in `gemini_client.py` at line 54. See the data structures table for the full list.

7. **Cost and latency:** One answer costs about 44 input tokens and 42 output tokens (86 total), which I saw in the `uv run ask.py` output: `"input_tokens": 44, "output_tokens": 42, "total_tokens": 86`. The call took 2.23 seconds for that question. LangSmith records each call with its tokens and cost through the `@traceable` decorator (line 32 in `gemini_client.py`). The token counts come from `response.usage_metadata`, never estimated, so the cost tracking is accurate.

8. **What I built and my workflow:** I followed the G.U.I.D.E. classroom workflow in `.kiro/steering/core-workflow-cr.md`: answered requirement questions, got requirements approved, wrote an execution plan, then a code generation plan, then 36 lines of code in `call_gemini()`. My commit is `b3204f2` "Module 1: the Gemini call". All my decisions are in `guide-docs/audit.md` with timestamps from `date -u`, so I can show exactly when each stage was approved. Kiro recommended option A for all four requirement questions (exponential backoff, short error message, return empty string for no text, duration includes retries), and I agreed with all of them because they matched the module prompt and the locked tests.
