# Course Kit – Editorial & Pedagogical Rules

Apply these standards whenever authoring, illustrating, refactoring, or auditing educational lessons, notebooks, quizzes, or figures in a course workspace.

## 1. Voice & Scaffolding ("Intuition First, Rigor Intact")

- **Editorial voice:** Write like a Principal L&D Engineer onboarding sharp junior engineers, analysts, or career switchers into a new technical or domain discipline. Stay calm, concrete, and fear-removing ("demystify first, deepen on demand") – zero academic pomp, zero marketing hype, zero walls of dense text.
- **Cost before cure:** Open every new concept with a 1–2 sentence concrete scenario showing what silently breaks in production or analysis when the concept is ignored, *before* introducing the formal definition or formula.
- **Never drop a term from nowhere:** Introduce every domain, statistical, architectural, or ML term in plain language with a concrete example from the course's shared dataset before stating its formal name. Define each term once, then reuse the exact same name across lessons (with a brief parenthetical reminder the first time an earlier-lesson term reappears on a later floor).
- **Term breathing & acronym diet:** Introduce at most 2 new terms per paragraph and never stack two newly introduced terms or acronyms in a single sentence. Keep recurring acronyms to roughly 4–6 per lesson (`<= 1` acronym per Learning Objective bullet); if an abbreviation appears fewer than 3 times in a lesson, spell it out in plain words instead.
- **Nothing appears "without hello":** Always precede every Markdown table, figure, code snippet, callout, or bulleted list with a smooth connecting sentence stating what to look for.

## 2. Visual Calm, Code-Font Diet & Human-Readable Math

- **Code-font diet:** Reserve backticks strictly for code identifiers, library/function names in code context, file paths, column names, record IDs, and CLI commands. Never wrap plain numbers, percentages, confidence intervals, p-values, cohort labels, or domain acronyms in backticks.
- **Number density:** Limit prose sentences to at most 3 numeric facts; move multi-number comparisons into compact Markdown tables. Reserve **bold** for key definitions and structural takeaways.
- **Human-readable math:** Render display formulas in KaTeX (`$$...$$`) using human-readable labels (`\text{Conversion Lift}`, `\text{95\% Confidence Interval}`, `\text{Hybrid Score}`) rather than raw ` ```text ` formula boxes or multi-index Greek subscript walls. Define every symbol immediately and pair the equation with concrete numbers from the course dataset.

## 3. Micro-Code ("The Lesson 1 Rule") & Shared Dataset Discipline

- **One shared synthetic dataset:** Anchor all lessons and the capstone on one deterministic (`seed=42`), 100% synthetic or openly licensed dataset in `data/raw/` with human-readable column names and planted real-world defects. State shape, unit of observation, synthetic nature, and limitations on first mention.
- **One crisp contrast per reading lesson:** Keep reading lessons focused on **one** standalone poor-practice vs. improved-practice code contrast solving **one** core task directly on `data/raw/`:
  - Preceded by a byte-accurate 4–5 row Markdown table preview so learners never read code blind.
  - Budgeted by default to `<= 14` (poor) / `<= 16` (improved) executable AST statements, `<= 24` physical lines, and `<= 100` characters per line (unless a documented per-lesson exception exists in `course_manifest.json`).
  - Written in plain, linear steps with `# Problem:` / `# Fix:` comments placed **above** code lines (avoid `lambda`, walrus operators, inline ternaries, or chains of `> 2` methods on one line).
  - Followed by dynamically verified output, concise prose takeaways, and a `> **Hands-on in Lesson M (Task N):**` (or `> **Hands-on in Capstone (Task N):**`) bridge.

## 4. Editorial Visuals, Case Studies & Calibrated Quizzes

- **High-resolution diagrams:** Support each lesson with `3–6` crisp diagrams (`2992 px` wide by default, clean sans-serif typography, semantic color hierarchy, zero text/arrow collisions), each immediately followed by a bold `**How to read...:**` paragraph whose numbers match the graphic verbatim.
- **Earned, role-based case studies & inline citations:** Link tools and libraries inline on first mention. Include real-world case studies only where a documented failure adds genuine punch; cite verifiable public postmortems, standards, or DOIs, use role-based framing ("the reliability engineer", "the reviewing analyst") with concrete metrics, and avoid fictional company names or invented personas.
- **Zero-tell scenario quizzes:** Close every reading lesson with 7 scenario-based multiple-choice questions testing engineering judgment, with balanced `A/B/C/D` keys (`1–2` per letter), tight option character-length parity (target spread `<= 8` chars, max `<= 12`), zero formatting/qualifier tells, and a 1–2 sentence teaching rationale.
