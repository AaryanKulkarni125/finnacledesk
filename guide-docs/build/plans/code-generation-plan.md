# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` for regex matching
- [x] Define the staff ID pattern: `r'\b[Ee]\d{3}\b'` (word boundary, letter E case-insensitive, exactly 3 digits, word boundary)
- [x] Use `re.findall()` to find all staff IDs in the text
- [x] Compare each found ID to `asker_id` using case-insensitive comparison
- [x] If any ID differs, return `{"title": "Privacy guard", "reason": "You may only ask about your own expense claims."}`
- [x] Otherwise return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `time` for timing tool calls
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the state type
- [x] Create `AgentState(TypedDict)` with these fields:
  - `conversation`: list (of Gemini Content objects)
  - `ai_calls`: int
  - `steps`: list (of step dicts)
  - `tool_results`: list (of tool result dicts)
  - `reply`: str
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `session`: ClientSession
  - `asker_id`: str
  - `tools`: list (of tool dicts)

## Step 4: Implement model_step()
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the returned `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Sum tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Return the updated state

## Step 5: Implement tool_step()
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from `state["conversation"]` (the model's Content with tool_calls)
- [x] Extract `tool_calls` from the last message's parts
- [x] For each tool call:
  - Start timing: `start = time.time()`
  - Try to call the tool: `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - If it fails, catch the exception and store it as the result
  - Calculate `seconds = round(time.time() - start, 2)`
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Append `tool_step(call.name, result, seconds)` to `state["steps"]`
- [x] Create the tool reply message: `tool_reply(calls_and_results)` where calls_and_results is a list of (call, result) tuples
- [x] Append the tool reply to `state["conversation"]`
- [x] Return the updated state

## Step 6: Implement should_continue()
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last message from `state["conversation"]`
- [x] Check if it has any `tool_calls` in its parts
- [x] If yes and ai_calls < MAX_AI_CALLS, return `"tools"` (the name of the tool_step node)
- [x] Otherwise return `END`

## Step 7: Build and run the graph
- [x] In `answer()`, get the tools: `tools = await list_tools(session)`
- [x] Initialize the state with:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `ai_calls`: 0
  - `steps`: []
  - `tool_results`: []
  - `reply`: ""
  - `input_tokens`, `output_tokens`, `total_tokens`: 0
  - `session`: session
  - `asker_id`: asker_id
  - `tools`: tools
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Return the dict with reply, steps, ai_calls, and token counts from final_state

## Step 8: Test the implementation
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run the three command-line tests from the success criteria
- [x] Run `uv run check.py` and verify all checks pass
