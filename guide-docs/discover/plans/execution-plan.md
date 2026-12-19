# Execution Plan: Module 2

## Files to change

### 1. `build_index.py` - fill `split_into_rules()`
**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the cleaned markdown text
- Extract rule_id and title from each match (groups 1 and 2)
- Slice text between consecutive heading positions to get each rule's body
- Strip leading/trailing whitespace from each rule's text
- Build dict with `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`
- Return list of dicts in handbook order

**Why:** This parses the markdown structure into individual searchable passages. Each rule becomes one vector in the index.

---

### 2. `handbook_search.py` - fill `search()`
**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to convert question to vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from Chroma's response (ids, distances, metadatas)
- For each result, build dict with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return list of passage dicts, already sorted best-first by Chroma

**Why:** This performs semantic search using the same embedding model as the index. The score tells the handler how confident to be.

---

### 3. `handbook_search.py` - fill `found_rule_ids()`
**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from Gemini's reply
- Build set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter reply IDs to keep only those in the passages set
- Use dict or seen-set to preserve first-mention order and remove duplicates
- Return list of filtered IDs in reply order

**Why:** This prevents hallucinated rule IDs from appearing as sources. Only rules the search actually found are shown.

---

## Tests to run

All tests use the existing locked test file `tests/test_module2.py`:

1. **Unit tests (no API key needed):**
   - `test_the_handbook_splits_into_its_12_rules` - verifies 12 rules with valid IDs
   - `test_each_rule_has_its_id_title_and_text` - checks FIN-001 structure and boundaries
   - `test_the_closest_rule_comes_first` - fake index, checks best match and score > 0.99
   - `test_passages_are_best_first_with_all_their_fields` - checks sorting and score range
   - `test_only_rule_ids_the_search_found_are_kept` - filters FIN-099
   - `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end with handler mock

2. **Build script:**
   - `uv run build_index.py` - should end with "Rules indexed: 12"

3. **Integration tests (API key required):**
   - `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099

4. **Code quality:**
   - `uv run check.py` - all checks pass

---

## What we will NOT do

- **No changes to given helpers:** Keep `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py` as-is
- **No changes to given search helpers:** Keep `open_collection()` and `embed_question()` in `handbook_search.py` as-is  
- **No handler changes:** `handler.py` already integrates the three functions correctly
- **No test changes:** `tests/test_module2.py` is locked
- **No UI changes:** Web interface in `ui/` works as-is
- **No dependency changes:** Keep `chromadb==1.5.9` and all other pinned versions
- **No .env changes:** Keys stay in environment file

This is a focused delivery: three functions, thoroughly tested.
