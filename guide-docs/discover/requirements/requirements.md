# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only real sources that the search actually found, never hallucinated rule IDs.

## Functional requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules()` splits the handbook markdown into individual rules, each with its rule ID, title, text body, and full content for embedding.

**How it works:** The function uses the given `RULE_ID_PATTERN` regex to find rule headings like "### **FIN-001 Meals**". Each rule's text runs from after its heading to the start of the next heading (or end of document). Leading and trailing whitespace is stripped.

**Returns:** A list of dicts in handbook order, each with:
- `rule_id`: "FIN-001"
- `title`: "Meals"  
- `text`: the rule's body content (without the heading line)
- `full_content`: f"{rule_id} {title}\n\n{text}" (what gets embedded)

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass. The handbook has exactly 12 rules, and FIN-001's text contains "2,500" but not "FIN-003".

---

### FR2: Search handbook by semantic similarity
**What:** `search()` finds the TOP_K (5) handbook passages most relevant to a question, ranked by similarity.

**How it works:** 
1. Convert the question to a vector using the given `embed_question()` (Gemini embeddings with RETRIEVAL_QUERY task type)
2. Open the Chroma collection using the given `open_collection()`
3. Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
4. Calculate score = max(0, min(1, 1 - distance)) for each result
5. Return passages in best-first order

**Returns:** A list of dicts (up to TOP_K), each with `rule_id`, `title`, `text`, `source` (from metadata), and `score` (0 to 1, where 1 is perfect match).

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. The best match has score > 0.99, all scores are between 0 and 1, and passages are sorted best-first.

---

### FR3: Filter out hallucinated rule IDs
**What:** `found_rule_ids()` returns only the rule IDs that both (a) appear in Gemini's reply AND (b) were actually in the search results.

**How it works:**
1. Extract all rule IDs from the reply using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`)
2. Build a set of rule IDs that the search found (from passages list)
3. Keep only IDs that appear in both, preserving first-mention order from the reply
4. Remove duplicates (each ID appears once)

**Returns:** A list of rule ID strings in reply order, e.g. `["FIN-001", "FIN-003"]`. Returns empty list `[]` if no IDs match or if passages is empty.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass. FIN-099 (not in search results) is filtered out, while FIN-001 (in results) is kept.

---

## Guardrails

### G1: No rule text overlap
**Risk:** A rule's text extends past the next heading, swallowing another rule's content.

**Enforcement:** Each rule's text ends when the next `###` heading starts. The regex `finditer()` gives us heading positions; we slice text between consecutive positions.

**Test:** FIN-001's text must not contain "FIN-003" (which starts the next rule).

---

### G2: Only real sources shown
**Risk:** Gemini invents a rule ID like FIN-099 that doesn't exist. If shown as a source, the finance team can't verify it.

**Enforcement:** `found_rule_ids()` checks every ID against the passages list. IDs not in passages are silently dropped, never returned.

**Test:** When reply mentions FIN-099 but search only found FIN-001, the handler's citations list contains only FIN-001.

---

### G3: Score accuracy
**Risk:** Invalid scores (negative, or > 1) confuse the confidence logic in the handler.

**Enforcement:** Score = `max(0, min(1, 1 - distance))` clamps both ends. Cosine distance from Chroma is typically 0-2; we convert to similarity and ensure [0, 1] range.

**Test:** All passage scores satisfy `0.0 <= score <= 1.0`.

---

## Success criteria (from module prompt)

1. ✓ `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. ✓ `uv run build_index.py` - ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001, citations list only rules the reply names
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. ✓ `uv run check.py` - passes every line
