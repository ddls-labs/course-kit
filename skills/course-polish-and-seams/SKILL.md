---
name: course-polish-and-seams
description: >-
  Polish a complete multi-lesson technical course into one seamless mechanism via two finishing workflows: (A) surgical bloat detection and interactive step-by-step CUT_CANDIDATES.md walkthrough with the author, and (B) 4-auditor forensic cross-lesson contradiction and shared-dataset seam closure ending in a decisive 3-form release readiness verdict. Use when all core reading lessons exist and need final streamlining, de-bloating, or cross-lesson consistency sign-off.
---

# Course Polish, Cut-Candidate Triage & Forensic Seam Closure (`course-polish-and-seams`)

Once individual lessons exist, two subtle dangers remain: **cumulative bloat** (each lesson added "just one extra 10-minute exercise or tool table") and **cross-floor seams** (Lesson 2 cites an all-rows mean while Lesson 4 cites a baseline-only mean; a figure still shows an older split label; a JSON record says `2024` while Lesson 7 says `2026`).

This skill closes both cleanly without guessing behind the author's back.

---

## Workflow A – Surgical Bloat Audit & Interactive `CUT_CANDIDATES.md` Walkthrough

1. **Hunt Systemic Repetition & Cognitive Weight (Do NOT Delete Yet):**
   - Repeated multi-paragraph `data/raw/` passports across Lessons `2..N-1` (compress to 1–2 sentences linking to Lesson 1's Data Dictionary).
   - High-friction `Mini-Exercise` blocks inside reading lessons when hands-on practice already lives in the Guided Capstone.
   - Duplicate checklists or redundant framework API tables that repeat prose right above them.
   - Secondary niche library detours that distract from a lesson's core mental model (while carefully preserving any intentional `author_signatures`).
   - Overlapping anti-patterns across adjacent lessons (e.g., teaching preprocessing leakage in Lesson 5 when Lesson 6 owns the full leakage taxonomy).
2. **Write a Compact `CUT_CANDIDATES.md` (`5–8` High-Leverage Items Max):**
   - Never dump a 40-item laundry list. Group findings into `5–8` crisp decision items at repo root.
3. **Walk the Human Author Through Item by Item ("By the Hand"):**
   - Present one candidate (or tightly coupled pair) at a time with:
     - **What is there right now** (clickable `file:///...#Lxx-Lyy` link)
     - **Options** (e.g., *Cut completely* vs. *Compress to 1 sentence*) + **Pros & Cons**
     - **Clear Principal L&D Recommendation**
   - Apply all approved trims in one clean pass, re-verify with `verify_course.py`, and remove temporary `CUT_CANDIDATES.md` during repo cleanup.

---

## Workflow B – 4-Auditor Forensic Cross-Lesson Seam Closure & 3-Form Verdict

When the author asks *"Are Lessons 1..N truly finished and contradiction-free?"*:

### Step 1 – Run the Deterministic Cross-Lesson Seam Scanner

Execute [scan_cross_lesson_seams.py](./scripts/scan_cross_lesson_seams.py) from the course root:

```bash
course-kit seams --repo-root .
```

Inspect its output for Capstone Task bridge continuity (`Task 1 .. Task N-1`), cross-lesson reference validity, `data/raw/` cleaning-idiom drift (such as dangerous table-wide `na_values=[-1.0]` vs. column-safe `na_values={"col": [-1.0]}`), backtick-around-number violations, acronym counts, and date/year mismatches.

### Step 2 – Spawn 4 Parallel Read-Only `forensic-seam-auditor` Subagents
Assign each subagent one dedicated forensic lens across all completed lessons:
1. **Lens 1 – Factual, Metric & Threshold Contradictions:** Hunts places where Lesson A and Lesson B state different numbers, definitions, target cutoffs, or record labels without explaining the cohort/threshold transition.
2. **Lens 2 – Shared-Dataset Flow & Cleaning-Recipe Streamlining:** Verifies every cohort denominator (`total entities -> active/completed -> analysis-eligible`), sentinel replacement, unit conversion, and date literal directly against `data/raw/*`.
3. **Lens 3 – Visual-to-Prose & Multi-Lesson PNG Parity:** Inspects all lesson `.png` files at high resolution via multimodal image inspection against updated column names, arrow directions, split budgets, and captions.
4. **Lens 4 – Syllabus, Root Docs & Capstone Bridge Sync:** Cross-checks `README.md`, `COURSE_VISION.md`, `STYLE_GUIDE.md`, `01_course_plan.md`, and every `Hands-on in Lesson M (Task K)` bridge.

### Step 3 – Deliver the Decisive 3-Form Readiness Verdict
Report in **strictly one** of three crisp forms:
1. **`1. Yes, ready`** – zero contradictions or broken seams remain.
2. **`2. Yes, ready – after closing these K minor seams`** – core content is complete; list the exact surgical 1-sentence sign-posts or figure tweaks required.
3. **`3. No, not ready, because...`** – reserve strictly for structural syllabus gaps or broken dataset math.

Once the author says *"Close those seams"*, apply all surgical fixes, regenerate any affected `2992 px` PNGs (re-inspecting at high resolution), run `verify_course.py` to exit code `0`, and clean out any temporary audit `.md` files from repo root so only production-ready course files remain.
