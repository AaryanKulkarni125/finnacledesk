# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (pattern: letter E followed by exactly 3 digits, case-insensitive)
- Compare each found ID to the asker's ID (case-insensitive comparison)
- If any ID differs from the asker's, return `{"title": "Privacy guard", "reason": "You may only ask about your own expense claims."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state type with `TypedDict`: `conversation`, `ai_calls`, `steps`, `tool_results`, `reply`, `input_tokens`, `output_tokens`, `total_tokens`, `session`, `asker_id`, `tools`
- Write three functions:
  - `model_step(state)`: calls the model, updates conversation, increments ai_calls, adds step, sums tokens, extracts reply if present
  - `tool_step(state)`: calls each tool the model requested, collects results or errors, appends tool_reply to conversation, adds tool steps
  - `should_continue(state)`: routing edge that returns "tools" if ai_calls < MAX_AI_CALLS and the model asked for tools, else END
- Build the graph: add both nodes, set model_step as entry, add conditional edge from model_step, add edge from tool_step back to model_step
- Compile and invoke the graph with initial state
- Return the result dict

## Tests to Write
No new test file needed. The locked test file `tests/test_module3b.py` already covers:
- Guard refuses another employee's ID
- Guard allows no ID or the asker's own
- A refused message makes no AI call or tool call
- Agent calls tool then answers
- Steps are in order
- Tokens are summed
- Agent stops at 4 AI calls
- Two messages in a row through the chat route

## What Will Not Be Done
- Conversation memory (remembering earlier messages in a session): not in this module
- Asking the user clarifying questions: not in this module
- An allow-list of which employees may ask about which topics: not in this module
- These features are in the full FinnacleDesk build that the facilitator demonstrates

## Order of Work
1. Fill `guard.refusal_for()` first (simpler, no dependencies)
2. Fill `agent.answer()` with the LangGraph structure
3. Run the tests to verify both work together
