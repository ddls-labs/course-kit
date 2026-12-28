# Cell-by-Cell Architecture of a Guided "Audit & Rescue" Notebook

Reference pattern for `capstone-builder`.

---

## 1. Notebook Cell Cadence (Repeat for Each Station `Task 1 .. Task N-1`)

Keep the entire workbook under ~30–36 clean cells so a learner always sees where they are:

1. **Cell 0 (Markdown) – Mission Briefing & Contractor's Broken Baseline:**
   - 1-screen briefing presenting the outgoing contractor's broken headline table (`Broken Conclusion` vs. `Your Audit Mission`) and the `Tasks 1..N` progress map.
2. **Cell 1 (Code, Read-Only Boilerplate) – Environment & Raw Data Loader:**
   - Course-appropriate standard imports (e.g., `pathlib`, `json`, plus domain libraries such as `numpy`, `pandas`, `scipy`, `scikit-learn`, `pandera`, `pydantic` when applicable), deterministic seed (`seed=42`), and clean `DATA_DIR` resolution working whether Jupyter is launched from repo root or `modules/NN_end_to_end_capstone/`.

For each **`Task K` (`1 .. N-1`)**:

- **Station Header Cell (Markdown, ~100–160 words):**
  - **Context (`Lesson K` callback):** 2 sentences reminding what the contractor did wrong at this stage.
  - **Your 2-Line Rescue:** Exact variable name(s) to assign and 1 concise hint pointing to the right column or function.
- **Learner Rescue Cell (Code, `1–3` lines to fill – domain-neutral template):**
  ```python
  # === TASK 3: Deduplicate records, replace negative sentinels, and harmonize units ===
  events_clean = events_raw.drop_duplicates().copy()
  events_clean.loc[events_clean["timeout_code"] < 0, "timeout_code"] = np.nan

  # TODO (1-2 lines): Convert rows where latency_unit == "s" into milliseconds ("ms") by multiplying by 1000.0
  is_seconds = ...
  events_clean.loc[is_seconds, "latency_ms"] = ...
  ```
- **Coaching Self-Check Cell (Code, Read-Only):**
  ```python
  # --- Self-Check for Task 3 (Run without editing) ---
  assert is_seconds is not Ellipsis and not isinstance(is_seconds, type(Ellipsis)), (
      "Task 3 incomplete: replace `...` with a boolean mask selecting rows where `latency_unit == 's'`."
  )
  assert len(events_clean) == 940, f"Expected 940 deduplicated rows, got {len(events_clean)}."
  region_c_mean = events_clean.loc[events_clean["latency_unit"] == "s", "latency_ms"].mean()
  assert 120.0 < region_c_mean < 260.0, (
      f"Converted latency mean is {region_c_mean:.1f} ms – verify you multiplied `'s'` rows by 1000.0."
  )
  print(f"Task 3 rescued! Clean rows: {len(events_clean)}, harmonized mean: {region_c_mean:.1f} ms")
  ```

---

## 2. Final Station (`Task N`) – Executive Decision Sign-Off

Close the technical pipeline with an engineering communication synthesis:
1. **Auto-Generated Before vs. After Dashboard Cell (Code, Read-Only):**
   - Prints a crisp side-by-side summary table comparing the **Contractor's Broken Claims** against the **Learner's Rescued Pipeline Numbers** computed live from their upstream variables.
2. **Executive Sign-Off Cell (Code/Markdown Structured Dict + 1-Paragraph Summary):**
   - Learner fills in a 4-field `executive_signoff` dictionary (`primary_decision`, `rescued_effect_estimate`, `ml_deployment_guardrail`, `key_limitation`) and a 3–5 sentence executive memo verified for non-empty completeness by the final coaching check.

---

## 3. Notebook Hygiene Rules

- **nbformat v4 compliance:** `"nbformat": 4, "nbformat_minor": 5`, deterministic cell `"id"` strings (`"task-01-header"`, `"task-01-work"`, `"task-01-check"`), `"outputs": []`, `"execution_count": null` (equivalent to `nbstripout`).
- **Dual CWD Path Resolution:** Always resolve `DATA_DIR` safely:
  ```python
  DATA_DIR = Path("data/raw") if Path("data/raw").exists() else Path("../../data/raw")
  ```
- **Zero Paid Secrets:** Never call external paid LLM or cloud endpoints in any Capstone task; test retrieval, structured validation, abstention, and prompt-injection defenses deterministically on `data/raw/`.
