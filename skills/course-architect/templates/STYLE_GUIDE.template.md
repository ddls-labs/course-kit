# Course Style Guide – {{COURSE_TITLE}}

Every lesson, diagram, code contrast, and capstone exercise in this repository should read as if crafted by one Principal L&D Engineering team: calm, visually effortless, technically rigorous, and free of academic bloat.

## 1. Core Pedagogical Principles

- **Voice & craft bar:** Write like a Lead L&D Engineer onboarding sharp junior developers, analysts, or career switchers into a new technical domain. Demystify first; never intimidate.
- **Cost before cure:** Open every new concept with 1–2 concrete sentences showing what breaks in real work when the concept is ignored, *before* giving the formal definition.
- **Never drop a term from nowhere:** Introduce every unfamiliar domain, statistical, ML, or architectural term in plain words with a concrete example from `data/raw/` before naming it formally. Define once; reuse identically across lessons (adding a short parenthetical reminder on first reuse in later lessons).
- **Academic & engineering honesty:** Never simplify a concept into something false. State assumptions, trade-offs, and failure boundaries explicitly.

## 2. Pacing, Visual Calm & Micro-Code Standards

- **Realistic study time:** Target **~45–65 minutes** per reading lesson for a first-time B1+/B2 technical English reader (~4,500–5,600 words including tables, visuals, code trace, and 7-question quiz), landing the full program cleanly inside **{{TARGET_HOURS}} hours** including the Capstone.
- **Term breathing & acronym diet:** At most 2 new terms per paragraph; never stack two newly introduced terms or acronyms in one sentence. Spell out abbreviations used `< 3` times and cap recurring acronyms at ~4–6 per lesson (`<= 1` per Learning Objective bullet).
- **Nothing appears "without hello":** Every table, figure, code block, callout, or bulleted list must be preceded by a smooth connecting sentence.
- **Code-font diet & number density:** Use backticks strictly for code identifiers, library/function names in code context, file paths, column names, record IDs, and CLI commands – never for plain numbers, percentages, intervals, cohort labels, or acronyms. Cap prose sentences at `<= 3` numeric facts.
- **Human-readable KaTeX math:** Render display equations in `$$...$$` using human words (`\text{Predicted Value}`, `\text{95\% Confidence Interval}`) paired immediately with real numbers from `data/raw/`.
- **Micro-Code ("The Lesson 1 Rule"):**
  - Show a byte-accurate `4–5` row Markdown preview of `data/raw/` right above the Practical code.
  - Keep strictly **one** standalone poor-practice vs. improved-practice contrast solving **one** core task on `data/raw/` (`<= 14` poor / `<= 16` improved AST statements, `<= 24` physical lines, `<= 100` chars/line).
  - Use plain linear Python with `# Problem:` / `# Fix:` comments placed **above** code lines, `seed=42`, live-verified output, and a closing `> **Hands-on in Lesson {{LESSON_COUNT}} (Task N):**` bridge.
- **Editorial visuals (`2992 px`):** Include `3–6` crisp diagrams (`figsize=(13.6, H)`, `dpi=220` -> `2992 px` wide) per lesson, each followed immediately by a bold `**How to read...:**` guide matching every graphic number verbatim.

## 3. Standard Lesson Blueprint

1. `## Learning Objectives` (3–6 observable action-verb bullets)
2. `## Prerequisites` (concrete prior lessons or baseline skills)
3. `## Theoretical Foundations` (opens with bridge from `Lesson N-1`; numbered `###` subsections)
4. `## Practical / Code Implementation` (4–5 row preview + 1 poor vs. improved contrast on `data/raw/` + real output + Capstone bridge)
5. `## Real-World Case Study` *(selective – include ONLY when a documented real failure adds distinct punch; cite verifiable public postmortems, standards, or DOIs, link tools inline on first mention, use strictly role-based framing with zero invented companies/personas, and close with `**Engineering rule:**`)*
6. `## Summary & Exercises`:
   - `### Summary Checklist`
   - `### Scope Boundary` (paragraph 1: 1-sentence explicit exclusions; paragraph 2: specialist career-track map + bridge to `Lesson N+1`)
   - `### Further Reading & Official Docs` (4–6 authoritative docs/papers; also link tools inline on first mention)
   - `### Where to Go Deeper` (3 free self-study primers)
   - `### Knowledge Check` (7 scenario-based MCQs, balanced `A/B/C/D` keys `1–2` per letter, option length spread `<= 8` chars, zero formatting tells, `> **Answer: X.**` + rationale)
