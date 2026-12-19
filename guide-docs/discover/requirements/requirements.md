# Requirements - Module 3b: Guard and Agent

## Goal
Add two functions to FinnacleDesk: a privacy guard that refuses questions about other employees' claims before any AI call, and an agentic loop where the AI model decides which MCP tools to call, the desk calls them, and the model answers from the results.

## Functional Requirements

### FR1: Privacy Guard (`guard.refusal_for`)
The guard examines the message text and returns a refusal if it mentions any staff ID other than the asker's own.

- A staff ID is the letter E (case-insensitive) followed by exactly three digits (for example E012, e017).
- If the message mentions one or more staff IDs and any of them differs from the asker's ID, the function returns `{"title": "Privacy guard", "reason": "You may only ask about your own expense claims."}`.
- If the message mentions no staff ID, or only the asker's own ID, the function returns `None` and the message continues to the agent.
- The guard runs in `handler.handle()` before any AI call, so a refused message never reaches the model.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal; the steps show no AI call and no tool call.

### FR2: Agent Loop (`agent.answer`)
The agent is a LangGraph `StateGraph` with three parts: a model step (node), a tool step (node), and a routing edge.

- The state holds: `conversation` (list of Gemini `Content` objects), `ai_calls` (int counter), `steps` (list of "What I did" dicts), `tool_results` (list of tool data), and final results (`reply`, `input_tokens`, `output_tokens`, `total_tokens`).
- The model step calls `model_tools.call_model(conversation, tools)`, appends its Content to the conversation, increments `ai_calls`, adds its step, and sums tokens.
- The tool step calls each tool the model asked for using `model_tools.call_tool()`, collects the results (or errors if a tool fails), appends `model_tools.tool_reply()` to the conversation, and adds tool steps.
- The routing edge checks: if `ai_calls >= MAX_AI_CALLS` (4), end. If the model's last reply has `tool_calls`, go to the tool step. Otherwise (the model answered in words), end.
- State changes only inside nodes; edges only route. This is a LangGraph rule: state changed in an edge is ignored.
- The agent returns a dict with `reply` (the model's final text, or "" if it stopped at the limit), `steps` (in order), `ai_calls`, and token counts.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` calls `get_my_expense_claims` once and answers with EXP-0033. The steps show AI call, tool call, AI call.

### FR3: Integration
`handler.handle()` already calls `guard.refusal_for()` first, then `agent.answer()` through `mcp_runtime.run_with_mcp()`. The handler adds handbook citations from Module 2.

**Test:** Two messages in a row through `POST /api/chat` both get answers (each opens its own MCP session).

## Guardrails (Enforced in Code)

### GR1: Privacy - No Cross-Employee Access
The guard refuses any message that mentions another employee's staff ID, before the message reaches the AI model. A prompt can be talked out of a rule; code cannot.

**Enforcement:** `guard.refusal_for()` uses a regex to find staff IDs in the text, compares each to the asker's ID (case-insensitive), and returns a refusal if any differs. The refusal becomes a step of kind "refusal"; no AI call or tool call happens.

**Test:** The test suite checks that a message mentioning E012 when the asker is E017 makes zero AI calls (`model.calls == 0`).

### GR2: Cost Control - Maximum 4 AI Calls
The agent stops after 4 AI calls to one message, even if the model wants more tools. A confused or malicious model must not loop and spend money.

**Enforcement:** The routing edge in `agent.answer()` reads `state["ai_calls"]` and ends if it has reached `MAX_AI_CALLS` (a constant set to 4). The model step increments the counter before the edge runs.

**Test:** The test suite gives the agent a fake model that never stops asking for tools; the agent stops at 4 calls and `model.calls <= 4`.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3b.py` checks the guard refuses other employees' IDs, the agent calls tools and answers, the steps are in order, the tokens are summed, the 4-call limit works, and two messages through the chat route both succeed.

2. **Command-line tests:** `ask.py` sends three messages (one for the handbook, one for claims, one refused) and their outputs are checked for the right data and steps.

3. **System check:** `uv run check.py` verifies the whole desk still works (env, routes, Gemini, LangSmith, handler, index).
