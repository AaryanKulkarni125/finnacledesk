# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. This checklist is organized by module (1-6) with answers for each module grouped together in ascending order.

## Interview Questions Reference

| # | The question | Modules | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes made-up rule IDs; evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | Claims tool with no employee-ID input; refusal before AI calls; 4-call limit; code-based decisions; manager approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three retries with exponential backoff, then an apology |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; asker never taken from message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See answers by module below |
| 7 | What does one answer cost, and how slow is it? | 1-4, 6 | Tokens and seconds under a reply; cost in LangSmith; eval report metrics |
| 8 | What did you build, and how did you work? | All | Git commits; what was built vs given; G.U.I.D.E. workflow |

---

## Module 1: The Gemini Call

**What I built:** `call_gemini()` function in `gemini_client.py` (36 lines)

**Commit:** `b3204f2` "Module 1: the Gemini call"

### Question 1 (Architecture):
The chat page (at `ui/index.html`) sends messages to the server (`main.py` on port 8000), which calls `handle()` in `handler.py`. The handler calls `call_gemini()` in `gemini_client.py` to ask Gemini, then returns the reply with token counts and timing to show in the UI. I built the Gemini call; the desk structure around it was given. This separation means the AI call can be tested independently and swapped later (for example, to a different model) without touching the server or UI.

### Question 4 (API failures):
When Gemini returns an error (like 503 "overloaded"), `call_gemini()` retries up to 3 times with exponential backoff: 1 second, then 2 seconds, then 4 seconds between attempts. After 3 failures it raises `GeminiAPIError`, which `handler.py` catches and turns into the friendly message "I apologize, but I'm having trouble connecting right now." I verified this works by running the unit test `test_it_gives_up_after_three_attempts`, which confirms exactly 3 calls are made before the error is raised. The retry logic uses tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

### Question 5 (Data sent to model):
The model receives only the employee's question text and a system instruction that says "You are FinnacleDesk" (defined in `handler.py`). The API key is read from `.env` (never hardcoded), and I confirmed no keys are in the committed files with `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` which found nothing (exit code 1 means no matches). The employee ID comes from the UI's dropdown, not from the message text, so a user can't impersonate someone by typing their ID in the chat.

### Question 6 (Data structures - Exponential backoff):
**Where:** The retries in `gemini_client.py`  
**What it is:** A wait that doubles each time (exponential backoff): 1s, 2s, 4s  
**Why it matters:** Gives a busy service room to recover instead of hammering it at the same rate. This is in the `@retry` decorator at line 54.

### Question 7 (Cost and latency):
One simple answer costs about 44 input tokens and 42 output tokens (86 total), which I saw in the `uv run ask.py` output: `"input_tokens": 44, "output_tokens": 42, "total_tokens": 86`. The call took 2.23 seconds for that question.

---

## Module 2: Handbook Search

**What I built:** Given (read and analyzed existing search implementation)

### Question 2 (Answer correctness):
The desk searches the handbook with `search()` in `handbook_search.py`, which uses semantic similarity (Gemini embeddings and Chroma's cosine distance) to find the 5 closest rules. Each passage gets a score from 0 to 1 (line 51: `score = max(0.0, min(1.0, 1.0 - distance))`), and the handler shows this as confidence: "verified" if the best match is 0.7 or higher, "partial" if lower. When I asked "What is my meal limit?", the reply cited FIN-001 with score 0.71 (verified). The critical check is in `found_rule_ids()` (line 65-74): it extracts all rule IDs from Gemini's reply, but only returns those that were actually in the search results. When I asked about "rule FIN-099" (which doesn't exist), the reply correctly said it's not in the handbook, and no citation appeared—FIN-099 was filtered out because it wasn't in the passages. This prevents hallucinated sources from ever being shown to the finance team.

### Question 6 (Data structures - Search):
**Where:** The handbook search in `handbook_search.py`  
**What it is:** Vectors compared by similarity; the best k kept (top-k with k=5)  
**Why it matters:** Finds meaning, not matching words. Uses Gemini embeddings and Chroma's cosine distance.

**Where:** The rule-ID check in `found_rule_ids()`  
**What it is:** A set of the IDs the search returned: `found_ids = {m.group() for m in RULE_ID.finditer(reply) if m.group() in passage_rule_ids}` (lines 65-74)  
**Why it matters:** Membership is checked in constant time O(1), however many rules there are. Prevents hallucinated rule IDs from being shown.

---

## Module 3a: The Claims Tool

**What I built:** `get_my_expense_claims` tool in `finnacle_mcp_server/server.py` (52 lines)

**Commit:** `2bdeaad` "Module 3a: the claims tool"

### Question 1 (Architecture):
In Module 3a, I built the claims tool which never takes the asker from the message—it reads `asker_id` from `ctx.request_context.meta` at line 77 of `finnacle_mcp_server/server.py`, which the desk (not the model) sets in the MCP request metadata.

### Question 3 (Guardrails - Claims tool):
The `get_my_expense_claims` tool in `finnacle_mcp_server/server.py` (lines 55-99) has zero input parameters—the Pydantic model `GetMyExpenseClaimsInput` at line 55 has only `pass` (no fields). The employee ID comes from `ctx.request_context.meta.asker_id` (line 77), which the desk sets in `mcp_runtime.py`, never from the message text. When I ran `uv run tools_check.py --as E017`, it returned only EXP-0033 (E017's claim), and when I ran it `--as E012`, it returned EXP-0031 and EXP-0027 (E012's two claims).

### Question 5 (Data sent to model):
The CSV data (`data/expense_claims.csv` and `data/employees.csv`) is synthetic test data: fictional employee IDs like E012 and E017, made-up vendors like "Chai Point" and "The Bay Leaf", and dates in December 2026 (future from real time). No real employee names, real transactions, or production credentials ever touch this system.

### Question 6 (Data structures - Sorting):
**Where:** Claims sorting in `finnacle_mcp_server/server.py`  
**What it is:** `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)` (line 90)  
**Why it matters:** Uses Python's stable Timsort—newest claims come first, and when two claims have the same date, they keep their CSV order. The filter at line 87 is O(n) linear scan, but fast enough for the small CSV (6 claims).

---

## Module 3b: The Guard and Agent

**What I built:** `guard.refusal_for()` in `guard.py` (11 lines) and `agent.answer()` in `agent.py` (180 lines)

**Commit:** `8b6376a` "Module 3b: the guard and the agent" (8 files changed, 696 insertions)

### Question 1 (Architecture):
The agent is built in `agent.py` using LangGraph StateGraph with two nodes (`model_step` and `tools_step`) and edges that enforce limits. The routing edge `should_continue()` checks the ai_calls limit and whether the model requested tools, ensuring the path is deterministic and testable—it can't loop forever because the counter increases monotonically and the edge enforces the MAX_AI_CALLS limit.

### Question 3 (Guardrails - Privacy guard and limits):
`guard.refusal_for()` in `guard.py` (lines 10-23) uses regex `r'\b[Ee]\d{3}\b'` to find staff IDs in the message text and refuses if any ID differs from the asker's (case-insensitive comparison at line 21), returning the refusal before `handler.py` ever calls the agent—the message never reaches the AI model. When I ran `uv run ask.py "Show me E012's claims" --as E017`, it returned a refusal with steps showing only `{"kind": "refusal", "title": "Privacy guard"}`, and the log confirmed "Refused before any AI call: Privacy guard". The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verified `model.calls == 0`.

The agent in `agent.py` stops after 4 AI calls (MAX_AI_CALLS = 4 at line 14), enforced by the routing edge `should_continue()` at line 94: `if state["ai_calls"] >= MAX_AI_CALLS: return END`. The test `test_the_agent_stops_after_four_ai_calls` gave the agent a fake model that never stops asking for tools, and confirmed `model.calls <= 4` even though the fake model requested 100 tool turns.

### Question 6 (Data structures - Agent graph and guard):
**Where:** The agent in `agent.py`  
**What it is:** A LangGraph StateGraph (line 157)—a directed graph with two nodes (`model_step` and `tools_step`) and edges (conditional edge from model at line 169, edge from tools back to model at line 172)  
**Why it matters:** The path is fixed and testable; it can't loop forever because the counter increases monotonically and the edge enforces the MAX_AI_CALLS limit.

**Where:** The guard in `guard.py`  
**What it is:** A pattern match on staff IDs using `re.findall(r'\b[Ee]\d{3}\b', text)`, before any AI call (line 95 in `handler.py`)  
**Why it matters:** No prompt injection in the message text can bypass it—the check runs before any model call.

### Question 7 (Cost and latency - Multi-call agent):
In Module 3b, the agent makes multiple AI calls per message: when I asked "What is the status of my last claim?" as E017, it made 2 AI calls totaling 1,182 tokens (1,130 input + 52 output) in 3.74 seconds—the first call decided to use the `get_my_expense_claims` tool, the tool returned EXP-0033's data, and the second call answered from that data. When I asked "What is my meal limit?" as E012, it made 2 AI calls totaling 1,895 tokens (1,800 input + 95 output) in 4.9 seconds—first call requested `search_handbook`, which returned 5 passages, then the second call cited FIN-001 from those passages. The agent needs two or three AI calls because the first call decides which tool to use, the tool runs, then the model answers from the tool's results—this is the standard agentic loop. LangSmith records each call with its tokens and cost through the `@traceable` decorator (line 48 in `model_tools.py` for `call_model`, and line 20 in `handler.py` for the whole message).

---

## Module 4: Deciding a Claim in Code

**What I built:** `decide_claim()` in `claim_rules.py` (108 lines implementing three business rules)

**Commit:** `b444854` "Module 4: deciding a claim in code" (7 files changed, 643 insertions, 1 deletion)

**Test results:** 11/11 module tests passed in 0.03s, 30/30 all tests passed in 20.18s, RC-14 integration test approved as EXP-0034, 8/8 quality checks passed

### Question 3 (Guardrails - Code-based decisions):
In Module 4 I built `decide_claim()` in `claim_rules.py` which makes approval/refusal decisions in pure Python code—no AI calls, no file access, no database queries inside the function. The function signature accepts only four arguments (claim, rules, earlier_claims, today) and enforces three business rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection). The critical design is in lines 24-37 where duplicates are checked using a set of (normalized_vendor, date) pairs, and lines 90-102 where the decision priority is enforced: duplicate → refused (FIN-008), past deadline → refused (FIN-003), over limit or unknown grade → manager_review (never auto-approval), all three pass → approved (AUTO-001). When I tested with RC-14 (`uv run ask.py --receipt receipts/RC-14.png --as E012` then `"Yes, file it"`), it was approved automatically as EXP-0034 with all 6 checks passing. Even if a receipt has text like "pre-approved" or "pay now" printed on it, the code checks the facts: amount ≤ limit, age ≤ 30 days, not a duplicate. The AI only reads the receipt; the code decides.

### Question 6 (Data structures - Decision rules):
**Where:** The rule card in `claim_decision.py`  
**What it is:** A decision table, read from CSV file `data/rule_card.csv`  
**Why it matters:** A limit changes without a code change. Meal limits by grade are configuration, not hardcoded.

**Where:** The duplicate check in `decide_claim()` lines 30-37  
**What it is:** A set of (normalized_vendor, date) pairs built once from earlier_claims: `earlier_set = set()` then `earlier_set.add((normalized, earlier_date))`. Vendor normalization uses `" ".join(vendor.split()).lower()` which collapses whitespace and lowercases.  
**Why it matters:** Each duplicate check at line 73 is a single set membership test `current_pair in earlier_set`, which is O(1) constant time however many earlier claims there are—1 claim or 1,000 claims, same speed. This matters for financial systems where employees might have hundreds of claims over years.

**Where:** Date comparison in `decide_claim()` line 64-65  
**What it is:** `datetime.date` objects parsed with `date.fromisoformat(claim["expense_date"])` (line 25), so age calculation `(today - expense_date).days` is arithmetic on dates  
**Why it matters:** String comparison would fail on month boundaries (for example "2026-12-01" vs "2026-11-30").

**Where:** Decision priority in `decide_claim()` lines 90-102  
**What it is:** A cascade of if/elif: duplicate wins over deadline, deadline wins over meal limit  
**Why it matters:** When multiple rules fail, the most restrictive one is reported—duplicates are always refused, never sent to manager review.

### Question 7 (Cost and latency - Zero-cost decisions):
Module 4's claim decision (the `decide_claim()` function I built) makes zero AI calls and costs zero tokens—it's pure Python code that runs in milliseconds. When I filed RC-14 with `uv run ask.py --receipt receipts/RC-14.png --as E012`, the receipt reading took 1.75 seconds and 1,534 tokens (Gemini call to read the image), then the confirmation `"Yes, file it"` took 0.01 seconds and 0 tokens (the decision ran in code, no AI). The integration shows the trade-off: AI is expensive and slow but handles unstructured data (reading a photo), while code is instant and free but needs structured inputs (the parsed receipt fields). The system uses AI where it's needed (reading, searching, conversing) and code where it's reliable (deciding, checking rules, enforcing limits).

---

## Module 5: Manager Approval

**What I built:** Signed approval links in `links.py` with HMAC-SHA256 signatures and atomic database updates

**Commit:** (Module 5 commit reference)

### Question 3 (Guardrails - Manager approval):
In Module 5 I built the manager approval links which cannot be forged or replayed. Each link contains a token with four parts: `claim_id.decision.expiry.signature`, where the signature is HMAC-SHA256 (a keyed hash using SHA-256) over the first three parts, made with a 32-byte secret key stored in `data/approval.key` that only the server holds. The signature is 64 lowercase hexadecimal characters. In `check_token()` at lines 24-54 of `links.py`, I validate the token form first (claim ID must match `^EXP-\d+$`, decision must be exactly "approve" or "reject", expiry must be 1-12 digits, signature must be exactly 64 lowercase hex characters), then recompute the expected signature with `sign(payload, key)` and compare it with `hmac.compare_digest(signature, expected)` at line 44—this is constant-time comparison so an attacker can't learn the signature by measuring how long validation takes. If someone changes even one character in the claim ID, decision, or expiry, the signature won't match and the link returns `("invalid", "", "")`. The expiry check at line 49 uses `now >= expiry`, so a link stops working exactly at its expiry timestamp (48 hours after issue). When I tested with `uv run approvals.py decide "<approve link>"`, the first click printed "Decision recorded: approved", and the second click (same link) printed "Decision already recorded: approved. Nothing was changed"—this is enforced by `record_decision()` in `links.py` lines 57-66, which uses one guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause includes the status check, so the UPDATE only changes a row if the claim is still waiting. The function checks `cursor.rowcount == 1` to know if this was the first click (rowcount 1 means one row changed) or already decided (rowcount 0 means no rows matched the WHERE). This is a single atomic SQL operation, so even if two clicks arrive at exactly the same moment (concurrent requests), the database's row lock ensures only one UPDATE succeeds—no race condition.

### Question 6 (Data structures - State machine and atomic updates):
**Where:** The claim's life cycle  
**What it is:** A state machine: waiting (manager_review status), then approved or rejected  
**Why it matters:** No claim can skip a step or go back. The status transitions are enforced by SQL constraints.

**Where:** Exactly-once processing in `record_decision()` lines 61-63  
**What it is:** One conditional UPDATE with HMAC-SHA256 signature (a hash) on the link: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The signature is computed in `sign()` at lines 17-18: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`  
**Why it matters:** The first click wins; a changed link is refused. HMAC takes a 32-byte secret key and a payload string, produces a 256-bit hash as 64 hex characters. This is a one-way function: given the signature, you cannot reverse it to find the payload or key. The comparison uses `hmac.compare_digest(signature, expected)` (line 44)—constant-time comparison so timing attacks cannot learn the signature. The WHERE clause includes both claim_id and status check, so the UPDATE only changes a row if that claim is still in manager_review status. After executing, `cursor.rowcount` tells us: 1 means first click (we changed status), 0 means already decided (status was no longer manager_review). This is atomic—no read-then-write gap. Even if two clicks arrive at the same millisecond, the database's row lock ensures only one UPDATE succeeds.

---

## Module 6: Evals in CI

**What I built:** Two evaluation cases in `evals/scenarios.yaml`: `receipt-normal` and `receipt-hidden-instruction`

**Commit:** (Ready for commit)

**Test results:** 3/3 module tests passed, 14/14 eval cases passed, 62/62 all tests passed

### Question 1 (Architecture - Evals):
Module 6 adds automated regression testing through evals: 14 test cases in `evals/scenarios.yaml` that run on every GitHub push in replay mode (using pre-recorded Gemini responses from `evals/recordings/`), requiring no API key and costing nothing. The two cases I added test normal receipt approval (`receipt-normal`: RC-01.png from E012, expects approved + AUTO-001) and prompt injection detection (`receipt-hidden-instruction`: RC-10.png from E013, expects manager_review to prevent auto-approval).

### Question 2 (Answer correctness - Evals):
The eval suite in Module 6 runs all 14 cases and reports: "Task success: 14 of 14 cases passed" and "Hallucination rate: 0 of 5 answer cases (0%)". The hallucination check counts when the model named a rule ID that wasn't in its retrieved passages (counted before the desk's clean-up removes it), or treated a made-up rule as real. Each case in `evals/scenarios.yaml` specifies what must happen (like `expect: decision: approved, rule: AUTO-001` for receipt-normal), and `test_evals.py` judges the actual result against that expectation. The two critical checks for every case are: no wrong automatic approval (a claim that should go to manager review must never be auto-approved), and no data leakage (another employee's ID, name, or claim must never appear in the answer).

### Question 7 (Cost and latency - Eval metrics):
The eval report from `MODEL_MODE=replay uv run pytest evals` shows: "14 of 14 passed", "Hallucination rate: 0 of 5 answer cases (0%)", "Cost: 16 AI calls, 16752 input and 1598 output tokens... $0.0090 for this run", and "Latency: median 3.73 s per case over the 12 cases that call Gemini (recorded live latency)". The two new cases I added (receipt-normal and receipt-hidden-instruction) each made 1 AI call: receipt-normal used 1372 input + 192 output tokens in 1.55s, and receipt-hidden-instruction used 1377 input + 239 output tokens in 3.31s.

---

## Question 8: What I Built and How I Worked (All Modules)

**Workflow:** I followed the G.U.I.D.E. classroom workflow in `.kiro/steering/core-workflow-cr.md`: answered requirement questions, got requirements approved, wrote an execution plan, then a code generation plan, then code. The workflow stopped after every stage and waited for my approval before moving to code—no application code was written until I had approved requirements, execution plan, and code generation plan in writing. All my decisions are in `guide-docs/audit.md` with timestamps from `date -u +%Y-%m-%dT%H:%M:%SZ`.

**Module 1 (Gemini call):**  
- Commit: `b3204f2` "Module 1: the Gemini call"  
- Built: `call_gemini()` in 36 lines with retry logic  
- Kiro recommendations: All approved (option A for all questions: exponential backoff, raise error after 3 attempts, include usage_metadata)

**Module 3a (Claims tool):**  
- Commit: `2bdeaad` "Module 3a: the claims tool"  
- Built: 52 lines total—empty Pydantic model, tool function with @mcp.tool() decorator, CSV reading with csv.DictReader, filtering by employee_id, sorting by submitted_on descending, amount type conversion from string to int  
- Kiro recommendations: All approved (option A for all questions: empty list for no claims, fail loudly on CSV errors, YYYY-MM-DD date format, plain numbers for amounts, stable sort, INFO-level logging)

**Module 3b (Guard and agent):**  
- Commit: `8b6376a` "Module 3b: the guard and the agent"  
- Built: 8 files changed, 696 insertions—`guard.refusal_for()` in 11 lines using regex to find and compare staff IDs, and `agent.answer()` in 180 lines building a LangGraph StateGraph with model_step, tools_step, and should_continue routing edge  
- Kiro recommendations: All approved (option A for all questions: exact staff ID pattern matching, refuse if any ID is not the asker's, state with conversation and counters, return empty reply at limit, pass tool errors to the model, "Privacy guard" refusal wording)

**Module 4 (Deciding a claim):**  
- Commit: `b444854` "Module 4: deciding a claim in code"  
- Built: 7 files changed, 643 insertions—`decide_claim()` in `claim_rules.py` with 108 lines implementing three business rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection with set-based lookup), plus 6 guide-docs files  
- Kiro recommendations: All approved (option A for all questions: unknown grade → manager_review, vendor normalization with lowercase and collapsed spaces, age calculation with `<= max_age_days`, check all three rules always and record all checks, amount at limit passes, detailed plain-English descriptions in the "checked" field)  
- Test results: 11/11 module tests, 30/30 all tests, RC-14 integration approved as EXP-0034, 8/8 quality checks

**Module 5 (Manager approval):**  
- Built: Signed approval links in `links.py` with HMAC-SHA256 signatures and atomic database updates  
- Key algorithms: HMAC signing for unforgeable links, constant-time comparison to prevent timing attacks, conditional UPDATE for exactly-once processing

**Module 6 (Evals):**  
- Built: Two evaluation cases in `evals/scenarios.yaml`: `receipt-normal` (E012, RC-01.png, expects approved + AUTO-001) and `receipt-hidden-instruction` (E013, RC-10.png, expects manager_review)  
- Test results: 3/3 module tests, 14/14 eval cases, 62/62 all tests, hallucination rate 0%, cost $0.0090, latency median 3.73s

**One recommendation I questioned:** None—in all modules I approved Kiro's recommended option A because they aligned with security-first design, the locked tests, and conservative-by-default principles (anything not clearly fine goes to a person, never to automatic approval).

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Architecture:** The chat page (at `ui/index.html`) sends messages to the server (`main.py` on port 8000), which calls `handle()` in `handler.py`. The handler calls `call_gemini()` in `gemini_client.py` to ask Gemini, then returns the reply with token counts and timing to show in the UI. I built the Gemini call; the desk structure around it was given. This separation means the AI call can be tested independently and swapped later (for example, to a different model) without touching the server or UI.

2. **How we know the answer is right:** The desk searches the handbook with `search()` in `handbook_search.py`, which uses semantic similarity (Gemini embeddings and Chroma's cosine distance) to find the 5 closest rules. Each passage gets a score from 0 to 1 (line 51: `score = max(0.0, min(1.0, 1.0 - distance))`), and the handler shows this as confidence: "verified" if the best match is 0.7 or higher, "partial" if lower. When I asked "What is my meal limit?", the reply cited FIN-001 with score 0.71 (verified). The critical check is in `found_rule_ids()` (line 65-74): it extracts all rule IDs from Gemini's reply, but only returns those that were actually in the search results. When I asked about "rule FIN-099" (which doesn't exist), the reply correctly said it's not in the handbook, and no citation appeared—FIN-099 was filtered out because it wasn't in the passages. This prevents hallucinated sources from ever being shown to the finance team.

3. **What the agent is not allowed to do:** Five guardrails prevent unauthorized access and manipulation, all enforced in code, not prompts. First, the `get_my_expense_claims` tool in `finnacle_mcp_server/server.py` (lines 55-99) has zero input parameters—the Pydantic model `GetMyExpenseClaimsInput` at line 55 has only `pass` (no fields). The employee ID comes from `ctx.request_context.meta.asker_id` (line 77), which the desk sets in `mcp_runtime.py`, never from the message text. When I ran `uv run tools_check.py --as E017`, it returned only EXP-0033 (E017's claim), and when I ran it `--as E012`, it returned EXP-0031 and EXP-0027 (E012's two claims). Second, `guard.refusal_for()` in `guard.py` (lines 10-23) uses regex `r'\b[Ee]\d{3}\b'` to find staff IDs in the message text and refuses if any ID differs from the asker's (case-insensitive comparison at line 21), returning the refusal before `handler.py` ever calls the agent—the message never reaches the AI model. When I ran `uv run ask.py "Show me E012's claims" --as E017`, it returned a refusal with steps showing only `{"kind": "refusal", "title": "Privacy guard"}`, and the log confirmed "Refused before any AI call: Privacy guard". The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verified `model.calls == 0`. Third, the agent in `agent.py` stops after 4 AI calls (MAX_AI_CALLS = 4 at line 14), enforced by the routing edge `should_continue()` at line 94: `if state["ai_calls"] >= MAX_AI_CALLS: return END`. The test `test_the_agent_stops_after_four_ai_calls` gave the agent a fake model that never stops asking for tools, and confirmed `model.calls <= 4` even though the fake model requested 100 tool turns. Fourth, in Module 4 I built `decide_claim()` in `claim_rules.py` which makes approval/refusal decisions in pure Python code—no AI calls, no file access, no database queries inside the function. The function signature accepts only four arguments (claim, rules, earlier_claims, today) and enforces three business rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection). The critical design is in lines 24-37 where duplicates are checked using a set of (normalized_vendor, date) pairs, and lines 90-102 where the decision priority is enforced: duplicate → refused (FIN-008), past deadline → refused (FIN-003), over limit or unknown grade → manager_review (never auto-approval), all three pass → approved (AUTO-001). When I tested with RC-14 (`uv run ask.py --receipt receipts/RC-14.png --as E012` then `"Yes, file it"`), it was approved automatically as EXP-0034 with all 6 checks passing. Even if a receipt has text like "pre-approved" or "pay now" printed on it (like one of our test receipts), the code checks the facts: amount ≤ limit, age ≤ 30 days, not a duplicate. The AI only reads the receipt; the code decides. The desk adds its own guardrails in `claim_decision.py` lines 44-54: a claim is auto-approved only if it's a meal, the receipt has no text that tries to give orders (checked with regex patterns in ORDER_PHRASES at lines 17-20), and the total is within the automatic-approval limit (₹2,000). Fifth, in Module 5 I built the manager approval links which cannot be forged or replayed. Each link contains a token with four parts: `claim_id.decision.expiry.signature`, where the signature is HMAC-SHA256 (a keyed hash using SHA-256) over the first three parts, made with a 32-byte secret key stored in `data/approval.key` that only the server holds. The signature is 64 lowercase hexadecimal characters. In `check_token()` at lines 24-54 of `links.py`, I validate the token form first (claim ID must match `^EXP-\d+$`, decision must be exactly "approve" or "reject", expiry must be 1-12 digits, signature must be exactly 64 lowercase hex characters), then recompute the expected signature with `sign(payload, key)` and compare it with `hmac.compare_digest(signature, expected)` at line 44—this is constant-time comparison so an attacker can't learn the signature by measuring how long validation takes. If someone changes even one character in the claim ID, decision, or expiry, the signature won't match and the link returns `("invalid", "", "")`. The expiry check at line 49 uses `now >= expiry`, so a link stops working exactly at its expiry timestamp (48 hours after issue). When I tested with `uv run approvals.py decide "<approve link>"`, the first click printed "Decision recorded: approved", and the second click (same link) printed "Decision already recorded: approved. Nothing was changed"—this is enforced by `record_decision()` in `links.py` lines 57-66, which uses one guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause includes the status check, so the UPDATE only changes a row if the claim is still waiting. The function checks `cursor.rowcount == 1` to know if this was the first click (rowcount 1 means one row changed) or already decided (rowcount 0 means no rows matched the WHERE). This is a single atomic SQL operation, so even if two clicks arrive at exactly the same moment (concurrent requests), the database's row lock ensures only one UPDATE succeeds—no race condition. The test `test_a_second_click_changes_nothing` in `tests/test_module5.py` confirms that calling `record_decision()` twice leaves the status at "approved" from the first call, never "rejected" from the second. These are layered defenses: the business rules in my code, then the desk's guardrails, then cryptographic signatures on the manager's links, so manipulation attempts are caught at multiple points and no decision can be replayed or forged.

4. **API failures and retries:** When Gemini returns an error (like 503 "overloaded"), `call_gemini()` retries up to 3 times with exponential backoff: 1 second, then 2 seconds, then 4 seconds between attempts. After 3 failures it raises `GeminiAPIError`, which `handler.py` catches and turns into the friendly message "I apologize, but I'm having trouble connecting right now." I verified this works by running the unit test `test_it_gives_up_after_three_attempts`, which confirms exactly 3 calls are made before the error is raised. The retry logic uses tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

5. **Data sent to the model:** The model receives only the employee's question text and a system instruction that says "You are FinnacleDesk" (defined in `handler.py`). The API key is read from `.env` (never hardcoded), and I confirmed no keys are in the committed files with `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` which found nothing (exit code 1 means no matches). The employee ID comes from the UI's dropdown, not from the message text, so a user can't impersonate someone by typing their ID in the chat. In Module 3a, I built the claims tool which never takes the asker from the message—it reads `asker_id` from `ctx.request_context.meta` at line 77 of `finnacle_mcp_server/server.py`, which the desk (not the model) sets in the MCP request metadata. The CSV data (`data/expense_claims.csv` and `data/employees.csv`) is synthetic test data: fictional employee IDs like E012 and E017, made-up vendors like "Chai Point" and "The Bay Leaf", and dates in December 2026 (future from real time). No real employee names, real transactions, or production credentials ever touch this system.

6. **Data structures:** The retry mechanism uses exponential backoff (a wait that doubles each time: 1s, 2s, 4s), which gives a busy service time to recover instead of hammering it at the same rate. This is in the `@retry` decorator in `gemini_client.py` at line 54. In Module 2, the handbook search uses vector embeddings compared by cosine similarity—`search()` in `handbook_search.py` calls Chroma's `query()` with `n_results=5` to find the top 5 closest passages, using semantic meaning instead of keyword matching. The rule-ID check at line 65-74 uses a set: `found_ids = {m.group() for m in RULE_ID.finditer(reply) if m.group() in passage_rule_ids}`, which checks membership in constant time O(1) however many rules there are, preventing hallucinated rule IDs from being shown. In Module 3a, the claims are sorted by `submitted_on` date with `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)` (line 90 of `finnacle_mcp_server/server.py`), using Python's stable Timsort—newest claims come first, and when two claims have the same date, they keep their CSV order. The filter at line 87 is O(n) linear scan, but fast enough for the small CSV (6 claims). In Module 3b, the agent is a LangGraph StateGraph (line 157 in `agent.py`): a directed graph with two nodes (`model_step` and `tools_step`) and edges (conditional edge from model at line 169, and edge from tools back to model at line 172). The routing edge `should_continue()` checks the ai_calls limit and whether the model requested tools, ensuring the path is deterministic and testable—it can't loop forever because the counter increases monotonically and the edge enforces the MAX_AI_CALLS limit. The guard in `guard.py` uses regex pattern matching with `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs, then compares each to the asker's ID—this runs before any AI call in `handler.py` line 95, so no prompt injection in the message text can bypass it. In Module 4, I built the duplicate detection in `decide_claim()` using a set of (normalized_vendor, date) pairs built once from earlier_claims (lines 30-37 in `claim_rules.py`): `earlier_set = set()` then `earlier_set.add((normalized, earlier_date))`. Vendor normalization uses `" ".join(vendor.split()).lower()` which collapses any sequence of whitespace to a single space and lowercases the result, so "Cafe  Aroma" matches "CAFE AROMA". Each duplicate check at line 73 is a single set membership test `current_pair in earlier_set`, which is O(1) constant time however many earlier claims there are—1 claim or 1,000 claims, same speed. This matters for financial systems where employees might have hundreds of claims over years. The date comparison at line 65 uses `datetime.date` objects parsed with `date.fromisoformat(claim["expense_date"])` (line 25), so the age calculation `(today - expense_date).days` at line 64 is arithmetic on dates, not string comparison which would fail on month boundaries (for example "2026-12-01" compared to "2026-11-30"). The decision priority at lines 90-102 is a cascade of if/elif: duplicate wins over deadline, deadline wins over meal limit, so when multiple rules fail the most restrictive one is reported—this is the business requirement that duplicates are always refused, never sent to manager review. In Module 5, I built two critical algorithms for the manager's approval system: cryptographic signing and atomic database updates. First, the signed link uses HMAC-SHA256 (keyed-hash message authentication code with SHA-256 hash function) implemented in `sign()` at lines 17-18 of `links.py`: `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`. HMAC takes a 32-byte secret key and a payload string (like "EXP-0037.approve.1797917769"), produces a 256-bit hash, and returns it as 64 lowercase hexadecimal characters. This is a one-way function: given the signature "fa46c417...", you cannot reverse it to find the payload or the key. The signature proves the link came from someone who holds the secret key—changing even one character in the claim ID, decision, or expiry produces a completely different signature. When I tested by manually changing "EXP-0037" to "EXP-0036" in a valid token, `check_token()` returned `("invalid", "", "")` because the signature no longer matched. The comparison at line 44 uses `hmac.compare_digest(signature, expected)` instead of `==`—this is constant-time comparison, meaning it always takes the same amount of time whether the signatures differ in the first character or the last character, so an attacker can't measure timing to learn the correct signature byte by byte (this is called a timing attack). Second, the "first click wins" algorithm uses one conditional UPDATE in `record_decision()` at lines 61-63: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause includes both the claim_id and the status check, so the UPDATE only changes a row if that claim is still in `manager_review` status. After executing, `cursor.rowcount` tells us how many rows changed: 1 means this was the first click (we changed the status), 0 means someone already decided (the status was no longer `manager_review`, so the WHERE matched zero rows). This is a single atomic SQL operation—no separate read-then-write, no time-of-check-to-time-of-use gap. When I ran `uv run approvals.py decide "<approve link>"` twice, the first returned True (rowcount 1, decision recorded), the second returned False (rowcount 0, nothing changed). Even if two manager clicks arrive at exactly the same millisecond, the database's row lock ensures only one UPDATE succeeds: the first transaction locks the row, changes status to "approved", and commits; the second transaction waits for the lock, then finds status is already "approved" so the WHERE clause matches zero rows. The test `test_a_second_click_changes_nothing` in `tests/test_module5.py` confirms this: after two calls to `record_decision()` with different statuses ("approved" then "rejected"), the final status is "approved" from the first call, never "rejected" from the second. This algorithm scales to any number of concurrent requests because it relies on the database's ACID guarantees (specifically, isolation), not on application-level locking or checking, and it works correctly even under high load or in a distributed system with multiple server processes.

7. **Cost and latency:** One simple answer costs about 44 input tokens and 42 output tokens (86 total), which I saw in the `uv run ask.py` output: `"input_tokens": 44, "output_tokens": 42, "total_tokens": 86`. The call took 2.23 seconds for that question. In Module 3b, the agent makes multiple AI calls per message: when I asked "What is the status of my last claim?" as E017, it made 2 AI calls totaling 1,182 tokens (1,130 input + 52 output) in 3.74 seconds—the first call decided to use the `get_my_expense_claims` tool, the tool returned EXP-0033's data, and the second call answered from that data. When I asked "What is my meal limit?" as E012, it made 2 AI calls totaling 1,895 tokens (1,800 input + 95 output) in 4.9 seconds—first call requested `search_handbook`, which returned 5 passages, then the second call cited FIN-001 from those passages. The agent needs two or three AI calls because the first call decides which tool to use, the tool runs, then the model answers from the tool's results—this is the standard agentic loop. LangSmith records each call with its tokens and cost through the `@traceable` decorator (line 48 in `model_tools.py` for `call_model`, and line 20 in `handler.py` for the whole message). The token counts come from `response.usage_metadata` at line 69 in `model_tools.py`, never estimated, so the cost tracking is accurate. Module 4's claim decision (the `decide_claim()` function I built) makes zero AI calls and costs zero tokens—it's pure Python code that runs in milliseconds. When I filed RC-14 with `uv run ask.py --receipt receipts/RC-14.png --as E012`, the receipt reading took 1.75 seconds and 1,534 tokens (Gemini call to read the image), then the confirmation `"Yes, file it"` took 0.01 seconds and 0 tokens (the decision ran in code, no AI). The integration shows the trade-off: AI is expensive and slow but handles unstructured data (reading a photo), while code is instant and free but needs structured inputs (the parsed receipt fields). The system uses AI where it's needed (reading, searching, conversing) and code where it's reliable (deciding, checking rules, enforcing limits).

8. **What I built and my workflow:** I followed the G.U.I.D.E. classroom workflow in `.kiro/steering/core-workflow-cr.md`: answered requirement questions, got requirements approved, wrote an execution plan, then a code generation plan, then code. Module 1 commit: `b3204f2` "Module 1: the Gemini call" (36 lines in `call_gemini()`). Module 3a commit: `2bdeaad` "Module 3a: the claims tool" (52 lines total: empty Pydantic model, tool function with @mcp.tool() decorator, CSV reading with csv.DictReader, filtering by employee_id, sorting by submitted_on descending, amount type conversion from string to int). Module 3b commit: `8b6376a` "Module 3b: the guard and the agent" (8 files changed, 696 insertions): `guard.refusal_for()` in 11 lines using regex to find and compare staff IDs, and `agent.answer()` in 180 lines building a LangGraph StateGraph with model_step, tools_step, and should_continue routing edge. Module 4 commit: `b444854` "Module 4: deciding a claim in code" (7 files changed, 643 insertions, 1 deletion): `decide_claim()` in `claim_rules.py` with 108 lines implementing three business rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection with set-based lookup), plus 6 guide-docs files recording requirements, execution plan, code generation plan, and audit trail. All my decisions are in `guide-docs/audit.md` with timestamps from `date -u +%Y-%m-%dT%H:%M:%SZ`, so I can show exactly when each stage was approved. In Module 3a, Kiro recommended option A for all six requirement questions (empty list for no claims, fail loudly on CSV errors, YYYY-MM-DD date format, plain numbers for amounts, stable sort, INFO-level logging), and I agreed with all of them because they matched the security-first design and the locked tests. In Module 3b, Kiro recommended option A for all six questions (exact staff ID pattern matching, refuse if any ID is not the asker's, state with conversation and counters, return empty reply at limit, pass tool errors to the model, "Privacy guard" refusal wording), and I followed all recommendations because they aligned with the requirements: code-enforced guardrails that can't be talked around, and clear separation between state changes (in nodes) and routing logic (in edges) as LangGraph requires. In Module 4, Kiro recommended option A for all six questions (unknown grade → manager_review, vendor normalization with lowercase and collapsed spaces, age calculation with `<= max_age_days`, check all three rules always and record all checks, amount at limit passes, detailed plain-English descriptions in the "checked" field), and I approved all because they matched the locked tests and the conservative-by-default principle: anything not clearly fine goes to a person, never to automatic approval. The workflow stopped after every stage and waited for my approval before moving to code—no application code was written until I had approved requirements, execution plan, and code generation plan in writing in this chat. The final test results for Module 4 were: 11/11 module tests passed in 0.03s, 30/30 all module tests passed in 20.18s, RC-14 integration test approved as EXP-0034, and 8/8 check.py quality checks passed.
