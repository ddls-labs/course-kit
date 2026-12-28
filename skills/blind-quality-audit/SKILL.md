---
name: blind-quality-audit
description: >-
  Run an independent, zero-inflation 6-axis blind QA audit across one or more technical course lessons against STYLE_GUIDE.md, 01_course_plan.md, COURSE_VISION.md, the designated Golden Master lesson, high-res PNG visuals, and data/raw/, including vertical multi-lesson cohesion ("one multi-story building"). Use whenever evaluating lesson quality, generating a 0-10 scorecard, or driving an iterative quality loop to >= 9.8 / 10.
---

# Blind 6-Axis Quality Audit (`blind-quality-audit`)

An agent that just drafted 5,000 words of prose is cognitively blind to its own subtle leaps, cramped diagrams, and quiz tells. Always evaluate lessons through **fresh, read-only subagents** scoring on a strict `0.0–10.0` zero-inflation scale.

---

## 1. Non-Negotiable Orchestration Rules

1. **Always Delegate to Fresh Read-Only Subagents:**
   - Invoke `blind-lesson-auditor` (or a fresh read-only research/explore subagent if running standalone), assigning **at most 2 lessons per subagent** (`L1–L2`, `L3–L4`, `L5–L6`, ...) so the auditor reads every single line and inspects every single `.png` at high resolution without context fatigue.
   - When auditing **3 or more lessons**, spawn one additional `cross-course-architect` (or read-only explore) subagent dedicated exclusively to **Axis 6 ("One Multi-Story Building")** and shared-dataset invariants across all floors.
2. **Run `deterministic-course-linter` First:**
   - Run `verify_course.py` before spawning blind auditors so subagents spend 100% of their attention on pedagogy, visual clarity, and conceptual seams rather than counting quiz keys or pixels.
3. **Read-Only Audit vs. `/goal` Convergence Loop:**
   - If asked to *audit/score* lessons, **never modify `modules/*`** – synthesize the subagent scorecards clearly.
   - If asked to *bring lessons to `>= 9.8`* (`/goal` mode), iterate: **Deterministic Linter -> Parallel Blind Audit -> Fix Every Flagged `file:line` & Regenerate PNGs -> Fresh Blind Re-Verification** until every lesson and every axis clears `>= 9.8 / 10`.
4. **Zero Grade Inflation & Author Signature Respect:**
   - `10.0` requires zero defects. Every deduction (`-0.1` to `-1.5`) must cite an exact `file:line` or `figures/XX.png`.
   - Check `author_signatures` in `course_manifest.json` (or user instructions): audit intentional author-mandated sections for clarity and technical validity, never penalizing their inclusion.

---

## 2. Mandatory Subagent Multi-Modal Procedure

Pass the full rubric and scorecard format from [six_axis_rubric.md](./references/six_axis_rubric.md) to every auditor subagent, requiring it to:
1. Read `STYLE_GUIDE.md`, `01_course_plan.md`, `COURSE_VISION.md`, `course_manifest.json` (if present), the designated Golden Master lesson, and the entry/exit sections of `Lesson N-1` and `Lesson N+1`.
2. Read the assigned `modules/NN_slug/README.md` end to end.
3. Visually inspect **every** `.png` in `modules/NN_slug/figures/` at high resolution using your environment's multimodal file reader.
4. Cross-check every preview row, cohort denominator, column name, and printed output against `data/raw/*`.
