# The 6-Axis Golden Master Rubric (`0.0–10.0`, Zero Grade Inflation)

Reference specification for `blind-quality-audit` and the `blind-lesson-auditor` / `cross-course-architect` subagents.

---

## 1. Scoring Axes (`0.0–10.0` With One Decimal Place)

### Axis 1 – Beginner / Switcher Readability & Visual Calm (`X.X / 10`)
- Calm, authoritative, fear-removing onboarding voice ("demystify first, deepen on demand") without dumbing down engineering truth.
- **Cost before cure & term breathing:** Opens each concept with what breaks in practice; explains every unfamiliar term in plain language with a concrete `data/raw/` example before naming it formally (including terms appearing inside figures); `<= 2` new terms per paragraph; never stacks 2 new terms/acronyms in one sentence; spells out abbreviations used `< 3` times (`~4–6` recurring acronyms max per lesson; `<= 1` per Learning Objective).
- **Nothing appears "without hello":** Every table, figure, code snippet, callout, or bulleted list is introduced by a smooth connecting sentence.
- **Code-font diet & number density:** Backticks wrap ONLY code identifiers, library/function names in code context, file paths, column names, record IDs, and CLI commands – never plain numbers, percentages, intervals, p-values, group names, or acronyms. Prose sentences contain `<= 3` numeric facts.
- **Human-readable KaTeX math:** Display equations use `$$...$$` with human-word `\text{...}` labels paired immediately with real `data/raw/` numbers – never raw ` ```text ` formula boxes or intimidating multi-index Greek walls.

### Axis 2 – Editorial Visuals: 2-Second Clarity & Pixel Hygiene (`X.X / 10`)
- `3–6` synchronized high-resolution diagrams (`2992 px` wide by default) illuminating the lesson's hardest mental models.
- Zero text/line/curve collisions, zero wrong arrow directions, zero raw ASCII `->` arrows inside cards, zero squashed circles, zero orphan PNGs, and **100% of figures** immediately followed by a bold `**How to read...:**` paragraph matching every graphic number verbatim.

### Axis 3 – Practical Micro-Code ("The Lesson 1 Rule") & `data/raw/` Autonomy (`X.X / 10`)
- Complete synthetic dataset metadata on first mention (or 1–2 sentence link back to Lesson 1's Data Dictionary) + byte-accurate `4–5` row Markdown preview right above the code using canonical column names.
- Strictly **one** standalone poor-practice vs. improved-practice contrast solving **one** core task on `data/raw/` within AST statement, physical line, and `100`-char line-width budgets.
- Plain linear Python (`# Problem:` / `# Fix:` comments placed **above** lines, `seed=42`, zero `lambda`/walrus/ternaries/`> 2` chained methods, zero dependencies on nonexistent processed files), live-verified output, prose takeaways, and `> **Hands-on in Lesson M (Task N):**` (or `> **Hands-on in Capstone (Task N):**`) bridge.

### Axis 4 – Syllabus Fidelity, Scope Boundaries & Case-Study Rigor (`X.X / 10`)
- Covers every required topic in `01_course_plan.md` accurately with explicit failure boundaries and exceptions.
- `### Scope Boundary` states intentional syllabus exclusions in 1 clear sentence (paragraph 1) and maps specialist career tracks + bridges to `Lesson N+1` (paragraph 2), followed by `### Further Reading & Official Docs` and `### Where to Go Deeper` (3 free self-study links).
- `## Real-World Case Study` appears *only* where earned, cites verifiable real-world metrics, uses strictly role-based framing (zero invented brands or named personas), and closes with `**Engineering rule:**`.

### Axis 5 – Scenario Quiz Craft: Judgment, Key Balance & Zero Tells (`X.X / 10`)
- Configured number of scenario-based engineering-judgment questions (default `7`), each followed by `> **Answer: X.**` and a 1–2 sentence teaching rationale.
- Balanced `A / B / C / D` answer keys (`1–2` occurrences per letter across 7 questions, no `3+` streaks).
- Tight character-length parity across options A–D within every question (target `<= 8` chars, max `<= 12`; correct option is not systematically longest), parallel grammar, and zero `*`/`**`, lone backtick, or lone parenthetical tells.

### Axis 6 – Vertical Architecture ("One Multi-Story Building, Not N Bungalows") (`X.X / 10`)
- **Shared dataset invariants:** Uses identical canonical column names, cohort names, and invariant counts/metrics across all floors (or explicitly explains any filter/denominator shift in 1 sentence).
- **Floor stairwells:** `## Theoretical Foundations` explicitly picks up the baton from `Lesson N-1`; `### Scope Boundary` hands off smoothly to `Lesson N+1`; Capstone task bridge matches `COURSE_VISION.md`.
- **Two-Pass Spiral Recall:** Reuses concepts introduced on lower floors by their exact defined name with a brief parenthetical reminder on first reuse.

---

## 2. Scorecard Output Template (Adapt Language to User Preference: EN or RU)

```markdown
### Lesson N – `<Title>` ([README.md](file:///abs/path/to/modules/NN_slug/README.md))

- Beginner/Switcher Readability & Visual Calm: `X.X / 10`
- Editorial Visuals (2-Second Clarity & Pixel Hygiene): `X.X / 10`
- Practical Micro-Code & `data/raw/` Autonomy: `X.X / 10`
- Syllabus Fidelity, Scope Boundary & Case-Study Rigor: `X.X / 10`
- Scenario Quiz Craft (Key Balance & Zero Tells): `X.X / 10`
- Vertical Architecture ("One Multi-Story Building"): `X.X / 10`
- **Overall Lesson Mean: `X.XX / 10`**

**Exact Deductions Holding Back `10.0` (`file:line` / `figures/XX.png`):**
1. ...
```

When auditing `3+` lessons, conclude with:
1. **Summary Score Matrix** across all lessons and all 6 axes.
2. **Stairwell & Invariant Diagnostics:** Pass/Seam check on every transition (`L1->L2`, `L2->L3`, ..., `L(N-1)->LN->Capstone`), shared-dataset numbers, and terminology spiral.
