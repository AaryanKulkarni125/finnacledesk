# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Import `re` if not already imported (already present)
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
- [x] Convert matches to list to access positions
- [x] Loop through matches with index to get current and next positions
- [x] For each rule:
  - Extract `rule_id` from match.group(1)
  - Extract `title` from match.group(2)
  - Slice `text` from end of current heading to start of next (or EOF)
  - Strip leading/trailing whitespace from text
  - Build `full_content = f"{rule_id} {title}\n\n{text}"`
  - Append dict to results list
- [x] Return list of rule dicts

**Why this order:** Parsing is the foundation. The index builder needs this to work before it can embed and store passages.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `vector = embed_question(question)` to get question embedding
- [x] Call `collection = open_collection()` to get Chroma collection
- [x] Query Chroma: `results = collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract parallel lists from results: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Loop through results with `zip(ids, distances, metadatas)`
- [x] For each result:
  - Calculate `score = max(0, min(1, 1 - distance))`
  - Build passage dict: spread metadata fields, add score
  - Append to passages list
- [x] Return passages list (already best-first from Chroma)

**Why this order:** Search is needed before we can test the full pipeline. It depends on the index from Step 1.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply
- [x] Build set of found IDs: `found_ids = {p["rule_id"] for p in passages}`
- [x] Filter reply IDs: keep only those in `found_ids`
- [x] Remove duplicates while preserving order:
  - Option A: use dict as ordered set (Python 3.7+)
  - Option B: use seen-set and list comprehension
- [x] Return list of unique IDs in reply order

**Why this order:** This completes the RAG pipeline. It depends on search results from Step 2.

---

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass
- [x] If failures, debug and fix before proceeding

**Expected output:** 6 passed, 1 skipped (the live test)

---

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

**Why:** This creates the real index for integration testing.

---

## Step 6: Run integration tests
- [x] Test 1: `uv run ask.py "What is my meal limit?" --as E012`
  - Verify reply mentions FIN-001
  - Verify citations list contains FIN-001
  - Verify no hallucinated IDs in citations
- [x] Test 2: `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Verify FIN-099 does NOT appear in citations (it's made up)
  - Verify reply says handbook doesn't cover it or similar

**Why:** These test the full pipeline with real Gemini calls and the real index.

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or formatting issues

**Why:** Ensures code meets project standards before finishing.

---

## Step 8: Verify against checklist
- [x] Check all items in `checklists/module-2.md` Code and test run section
- [x] Prepare PASS/FAIL list with real output quotes
- [x] Present to student for approval

**Why:** Final verification that all requirements are met with evidence.
