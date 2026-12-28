---
name: golden-master-lesson
description: >-
  Author, refactor, or align technical course lessons using the "Golden Master First" workflow – enforcing intuition-first onboarding prose, term breathing, code-font diet, human-words KaTeX math, standalone micro-code contrasts on data/raw/, earned role-based case studies, career-compass scope boundaries, and zero-tell 7-question scenario quizzes. Use whenever drafting a new lesson or upgrading existing drafts to Golden Master quality.
---

# Golden Master Lesson Authoring (`golden-master-lesson`)

Never draft 10 mediocre lessons in parallel and try to fix systemic tone, code-length, and visual mistakes 10 times. Always **forge one flagship Golden Master lesson first**, align on its feel with the human author, and then hold every other floor of the course to that exact bar.

---

## 1. The "Golden Master First" Production Workflow

1. **Pick 1 representative lesson** (ideally one mixing domain intuition, a slight math/scoring idea, `3–5` diagrams, and Python pipeline code) and polish it with the human author until its rhythm feels effortless.
2. **Lock it as `golden_master_lesson` in `course_manifest.json`.**
3. **Scale floor by floor** (delegating to `lesson-author` + `editorial-figure-designer` subagents):
   - Before drafting `Lesson N`, read `STYLE_GUIDE.md`, `01_course_plan.md`, `COURSE_VISION.md`, the Golden Master lesson, `data/raw/*`, and the entry/exit sections of `Lesson N-1` and `Lesson N+1`.
   - Follow the exact Markdown structure in [lesson_blueprint.md](./references/lesson_blueprint.md).
   - Run `deterministic-course-linter` (`verify_course.py`) and `blind-quality-audit` (`>= 9.8 / 10` across all 6 axes) before moving to the next lesson.

---

## 2. Seven Non-Negotiable Pedagogical Craft Rules

1. **Cost Before Cure:**
   - Open every `###` concept subsection with 1–2 concrete sentences showing what silently breaks in real work when an engineer skips this idea – *before* stating the formal definition.
2. **Term Breathing & Spiral Recall:**
   - Explain every unfamiliar concept in plain everyday language paired with a concrete `data/raw/` example before naming the term formally.
   - Introduce `<= 2` new terms per paragraph and **never** put two newly introduced terms or acronyms in the same sentence.
   - Spell out abbreviations appearing `< 3` times; cap recurring acronyms at `~4–6` per lesson (`<= 1` per Learning Objective). When reusing a term defined in an earlier lesson, keep the identical name and add a 4–7 word parenthetical reminder on first reuse.
3. **Visual Calm & Code-Font Diet:**
   - Nothing appears "without hello": precede every table, diagram, code snippet, callout, or bulleted list with a connecting sentence.
   - Backticks strictly wrap code identifiers, library/function names in code context, file paths, column names, record IDs, and CLI commands – **never** plain numbers, percentages, confidence intervals, p-values, group labels, or acronyms.
   - Cap prose sentences at `<= 3` numeric facts (move stat comparisons into compact tables).
4. **Human-Words KaTeX Math (Never Raw Text Boxes or Greek Walls):**
   - When a formula clarifies a mechanism, write a readable display equation in `$$...$$` using `\text{Human Labels}` (e.g., `$$\text{Adjusted Lift} = \text{Treatment Mean} - \text{Control Mean}$$`), define every term right below, and plug in real numbers from `data/raw/`. If prose looks too naked without a formula or overwhelmed by subscripts, balance both with a single clean human-words KaTeX line + 1-row worked arithmetic example.
5. **Micro-Code ("The Lesson 1 Rule"):**
   - Precede code with dataset metadata (full passport in Lesson 1; 1–2 sentence link back to Lesson 1's Data Dictionary in Lessons `2..N-1`) and a real `4–5` row Markdown preview of `data/raw/`.
   - Include strictly **one** standalone poor-practice vs. improved-practice contrast solving **one** core task directly on `data/raw/` (`<= 14` poor / `<= 16` improved AST statements, `<= 24` physical lines, `<= 100` chars/line unless overridden in `course_manifest.json`).
   - Use plain linear Python (`seed=42`, `# Problem:` / `# Fix:` comments placed **above** lines; zero `lambda`, walrus, inline ternaries, or `> 2` chained methods), paste **live-executed** output, explain what changed in bulleted prose, and close with `> **Hands-on in Lesson M (Task N):**`.
6. **Selective, Role-Based Case Studies & Career-Compass Scope Boundaries:**
   - Add `## Real-World Case Study` *only* where a documented real failure adds punch beyond `data/raw/`; cite verifiable public postmortems, standards, or DOIs, link tools inline on first mention, use role-based framing ("the reviewing analyst", "the reliability lead") with zero invented company/persona names, and end with `**Engineering rule:**`.
   - Write `### Scope Boundary` in two short paragraphs: Paragraph 1 states explicit `01_course_plan.md` exclusions in one sentence; Paragraph 2 maps which real specialist career tracks own that deeper territory and hands off to `Lesson N+1`. Follow `### Further Reading & Official Docs` with a 3-link `### Where to Go Deeper` block.
7. **Zero-Tell 7-Question Scenario Quiz:**
   - Test engineering judgment on realistic failure scenarios (never rote definitions).
   - Balance `A / B / C / D` keys (`1–2` occurrences of every letter across 7 questions), match option character lengths tightly (`max - min <= 8` chars target, `<= 12` hard cap), avoid making the correct answer systematically longest, strip any `*`/`**` or lone parenthetical tells inside options, and follow each question with `> **Answer: X.**` + a 1–2 sentence rationale.
