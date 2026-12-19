# Requirement verification questions: Module 2

## Question 1: Rule text boundaries
When parsing the handbook, each rule's text should run from its heading to the next heading. Should the text include the heading line itself (e.g., "### FIN-001 Meals"), or only the content below it?

**A.** Include the heading line in the text field  
**B.** Only content below the heading (recommended) ✓  
**C.** Store both: text without heading, full_content with heading  
**D.** Other (please describe)

**Why B:** The `full_content` field already combines `rule_id + title + text`, so the heading is preserved there. The `text` field should be just the rule's body content.

[Answer]: Follow Option B

---

## Question 2: Score clamping
The score should be "1 minus cosine distance, kept between 0 and 1". Chroma's cosine distance is normally 0 to 2. Should we clamp negative results (which shouldn't happen with cosine) to 0?

**A.** Use `max(0, min(1, 1 - distance))` to clamp both ends (recommended) ✓  
**B.** Only clamp negative: `max(0, 1 - distance)`  
**C.** Trust Chroma's output: `1 - distance` with no check  
**D.** Other (please describe)

**Why A:** Defensive coding ensures scores stay in [0, 1] even with unexpected data, and matches the test's expectation "0.0 <= s <= 1.0".

[Answer]: Follow option A 

---

## Question 3: Rule ID extraction order
When finding rule IDs in Gemini's reply that match the search results, if a rule appears multiple times in the reply (e.g., "FIN-001 says X. Also see FIN-003 and FIN-001 again"), should we:

**A.** Return each ID only once, in first-mention order (recommended) ✓  
**B.** Return all mentions including duplicates  
**C.** Return in search result order (by score), not reply order  
**D.** Other (please describe)

**Why A:** The spec says "in the order the reply first names them", which means first mention, no duplicates.

[Answer]: Use Option A 

---

## Question 4: Empty search results
If the handbook search returns no passages (empty collection or no matches), should `found_rule_ids()`:

**A.** Return an empty list (recommended) ✓  
**B.** Return None  
**C.** This cannot happen with our setup  
**D.** Other (please describe)

**Why A:** An empty list is the natural result when passages is empty, and the handler already checks `if passages` before calling.

[Answer]: Send a message saying " The given question doesn't relate to any of our sources. " 

---

## Question 5: Whitespace in split rules
When splitting rules, should we strip leading/trailing whitespace from each rule's text?

**A.** Yes, strip all leading and trailing whitespace (recommended) ✓  
**B.** Only strip trailing whitespace  
**C.** Keep all whitespace as-is  
**D.** Other (please describe)

**Why A:** The docstring says "with spaces trimmed", and clean text without extra newlines is easier to work with.

[Answer]: Whitespaces should be removed from all places. 

---

## Assumptions

1. **Handbook structure is stable**: Each rule starts with `### **RULE-ID Title**` and continues until the next `###` heading. The given `RULE_ID_PATTERN` matches this format.

2. **Case sensitivity**: Rule IDs are uppercase (FIN-001, AUTO-001). The given `RULE_ID` regex in `handbook_search.py` already handles this: `\b[A-Z]+-\d{3}\b`.

3. **No nested sections**: Rules don't contain sub-headings that would match the rule pattern. Each `###` heading starts a new rule.

4. **Embedding model consistency**: Both `build_index.py` and `handbook_search.py` use `gemini-embedding-2` with appropriate task types (RETRIEVAL_DOCUMENT for indexing, RETRIEVAL_QUERY for search).

5. **Handler integration**: The handler is already written to call `search()` and `found_rule_ids()` correctly, so we only implement the functions as specified.
