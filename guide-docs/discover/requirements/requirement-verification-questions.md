# Requirement Verification Questions - Module 3b

## Question 1: Staff ID matching strictness
When checking if a message mentions another employee's ID, should the guard:

A. Match only exact patterns like "E012" or "e012" (letter E followed by exactly three digits) ✓ **Recommended**  
B. Match partial patterns like "12" or "E12"  
C. Match any mention of employee IDs from the CSV file  
D. Other (please describe)

**Why A:** The task says "names a staff ID other than the asker's (for example E012 or e012)", which suggests the full ID format. Matching partial patterns would create false positives (people might write "12 days" or "E12 error").

[Answer]:follow A.

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Show me E012's and E013's claims"), should the guard:

A. Refuse if any of them is not the asker's ✓ **Recommended**  
B. Refuse only if all of them are not the asker's  
C. Allow it if at least one is the asker's own  
D. Other (please describe)

**Why A:** The guardrail says "a question about another employee's claims is refused", so any mention of another employee triggers the refusal.

[Answer]:follow A.

---

## Question 3: LangGraph state structure
The agent's state should include:

A. Only conversation (list of Content), ai_calls counter, and final results ✓ **Recommended**  
B. State plus a "decision" field the edge reads to choose the next step  
C. State plus separate lists for steps and tool_results as they happen  
D. Other (please describe)

**Why A:** LangGraph nodes mutate state; edges read it. The rule says "change state only inside the steps", so the edge reads the conversation and ai_calls to decide where to go, and nodes update state as they work.

[Answer]:Follow A.

---

## Question 4: When the agent stops at MAX_AI_CALLS
If the model wants more tools after the 4th AI call, the agent should:

A. Return with reply="" and the steps collected so far ✓ **Recommended**  
B. Return with reply="I could not complete this request" and the steps  
C. Make one more call without tools to force a final answer  
D. Other (please describe)

**Why A:** The success criteria say "reply: the model's final text ("" if it stopped at the limit without one)", which means no extra call, just an empty reply. The chat page will show it as "I couldn't answer that here. Please contact the Finance team."

[Answer]:Follow A.

---

## Question 5: Tool call errors
If a tool call fails (for example the MCP server returns an error), the agent should:

A. Pass the error back to the model in tool_reply(), let it decide what to do ✓ **Recommended**  
B. Stop immediately and return the error as the reply  
C. Retry the tool call once before passing the error to the model  
D. Other (please describe)

**Why A:** `model_tools.tool_reply()` already handles errors: `response = {"error": str(result)} if isinstance(result, Exception)`. The model can then answer "The tool failed, please try again" or similar.

[Answer]:Follow A.

---

## Question 6: Refusal message wording
When the guard refuses a message about another employee's claims, the title and reason should be:

A. Title: "Privacy guard", Reason: "You may only ask about your own expense claims." ✓ **Recommended**  
B. Title: "Access denied", Reason: "You cannot view another employee's claims."  
C. Title: "Not allowed", Reason: "Questions about other employees are refused."  
D. Other (please describe)

**Why A:** Plain, polite wording that tells the employee what they can do instead. "Privacy guard" explains why the rule exists.

[Answer]:Follow A.

---

## Assumptions

1. The MCP server's tools are already implemented and working (Module 3a).
2. `model_tools.call_model()` returns Gemini's Content object, which must be appended to the conversation unchanged for the next call (Gemini 3's requirement).
3. LangGraph 1.2.16 is the correct version (I will verify this if needed).
4. The agent does not need to handle conversation history from earlier messages; each message is independent.
5. The staff ID pattern is case-insensitive (E012 or e012).
