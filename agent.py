"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state the agent passes between steps."""
    conversation: list  # list of types.Content objects
    ai_calls: int
    steps: list  # list of step dicts for "What I did"
    tool_results: list  # list of {"name": str, "data": any}
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    session: ClientSession
    asker_id: str
    tools: list  # list of tool dicts


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model. It may answer in words, or ask for tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's Content to the conversation (Gemini 3 needs it unchanged)
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add the step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Sum tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # If the model answered in words, capture it
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tools_step(state: AgentState) -> AgentState:
    """Call the tools the model requested."""
    # Get the tool calls from the last message (the model's Content)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Store the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Add the step (using the helper from model_tools)
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        calls_and_results.append((call, result))
    
    # Create the tool reply message for Gemini
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Routing edge: go to tools, or end?"""
    # Stop if we've reached the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
    
    if has_tool_calls:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools
    tools = await list_tools(session)
    
    # Initialize the state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
