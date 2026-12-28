---
name: capstone-builder
description: >-
  Design, author, and deterministically verify the final Guided "Audit & Rescue" 1-Notebook Capstone (modules/NN_end_to_end_capstone/README.md + capstone_audit_and_rescue.ipynb) uniting Tasks 1..N on data/raw/ with pre-written boilerplate, 1-3 line fill-in-the-blank (...) cells, friendly coaching assert self-checks, 100% local offline execution (zero paid API keys), and an automated reference-solution test. Use whenever building or auditing a course's final Capstone module.
---

# Guided "Audit & Rescue" Capstone Builder (`capstone-builder`)

Never finish an approachable, fear-removing course with an intimidating blank Jupyter notebook saying *"Now build an end-to-end pipeline from scratch!"* Blank-page projects cause 60%+ learner drop-off due to plumbing fatigue (`imports`, Matplotlib boilerplate, file path bugs) rather than conceptual difficulty.

Instead, ship **one Guided "Audit & Rescue" Workbook** (`capstone_audit_and_rescue.ipynb` + `README.md` guide, calibrated to **~2.5–3.5 hours**).

---

## 1. Why "Audit & Rescue" Works So Well

1. **Mirrors Real Engineering Onboarding:**
   - Framing story: *An outgoing contractor left behind an analysis notebook that reaches two alarming conclusions on `data/raw/` (e.g., claiming the primary intervention failed at `p = 0.93`, while boasting an unrealistic `0.95 AUC` ML model and an unguarded LLM summarizer). Before executive sign-off, you must audit and rescue the pipeline station by station.*
2. **Zero Plumbing Fatigue (`1–3` Lines Per Blank):**
   - All boilerplate (`imports`, file paths, plotting helpers, table formatting) is pre-written and clean.
   - Across **`8–10` guided stations** (`Tasks 1 .. N-1`, matching the exact `Hands-on in Lesson M (Task K)` bridges in every prior lesson, plus `Task N` executive sign-off), the learner replaces targeted `...` placeholders with **`1–3` lines of straightforward code**.
3. **Instant Coaching `assert` Self-Checks (100% Local, Zero Paid API Keys):**
   - Every task cell is followed immediately by a read-only **Self-Check Cell** containing friendly, diagnostic `assert` statements that coach the learner (*"Check `events['latency_unit']` – did you convert `'s'` rows to milliseconds before computing the regional mean?"*) without leaking the exact answer string.
   - Even the LLM / AI station (`Task 7` in AI-enabled courses) runs **100% locally offline** using deterministic hybrid retrieval, `Pydantic` schema & citation validation, abstention rules, and untrusted-context injection guards against `data/raw/*.json` (or optional local fixture responses).

---

## 2. Construction & Verification Procedure

1. **Audit All Upstream Bridges First:**
   - Run `scan_cross_lesson_seams.py` and read every `> **Hands-on in Lesson M (Task K):**` callout across Lessons `1 .. M-1` plus `COURSE_VISION.md` §2 so every promised tool, metric, and schema flag appears in its exact promised task cell!
2. **Build Two Synchronized Artifacts (Plus One Verification Script in `scratch/`):**
   - `modules/MM_end_to_end_capstone/README.md`: Concise briefing (scenario setup, `~2.5–3.5 hr` pacing, local `uv` / virtualenv launch command, `Tasks 1..M` station map, and definition of done).
   - `modules/MM_end_to_end_capstone/capstone_audit_and_rescue.ipynb`: Valid nbformat v4 JSON notebook following the cell-by-cell pattern in [audit_and_rescue_pattern.md](./references/audit_and_rescue_pattern.md), saved with **clean empty cell outputs** (`"outputs": []`, `"execution_count": null`) and canonical renamed columns only.
3. **Mandatory Deterministic Two-State Verification:**
   - Write a verification script in `<scratch_dir>/verify_capstone.py` that proves **both**:
     1. **Learner Starter State:** Every starter cell with `...` raises a clean prompt/assertion until filled (no hidden syntax errors in boilerplate!).
     2. **Reference Solution State:** Substituting the `1–3` line reference solutions executes all cells top-to-bottom on `data/raw/` in `< 10 seconds` and passes **100% of coaching `assert` cells** with exact ground-truth numbers!
4. **Final Quality Pass:**
   - Run `blind-quality-audit` and a `simulated-learner` (lightweight low-reasoning model) rubber-duck trace on the starter notebook to confirm every hint and coaching `assert` is crystal clear to a first-time junior.
