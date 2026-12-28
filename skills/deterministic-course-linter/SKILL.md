---
name: deterministic-course-linter
description: >-
  Run deterministic, cross-platform automated verification across a technical course repository – checking YAML frontmatter, README index sync, ATX heading hierarchy, 2992 px PNG dimensions and orphan figures, bold captions, 7-question quiz answer balance and option-length parity, AST micro-code statement/line/width budgets, live standalone code execution against data/raw/, Capstone .ipynb notebook hygiene, and banned/scoped tokens. Use after drafting or editing any lesson and before every blind audit or release sign-off.
---

# Deterministic Course Linter (`deterministic-course-linter`)

Never rely on LLM eyeballs alone for things a deterministic parser can prove in two seconds. Always pass [verify_course.py](./scripts/verify_course.py) with **zero errors** before launching blind subagent audits or handing work to a human reviewer.

---

## 1. What `verify_course.py` Enforces

1. **Frontmatter & Course Index Sync:**
   - Verifies `title`, `estimated_duration`, `prerequisites`, and `domain_focus` in every reading lesson's YAML frontmatter and checks that `domain_focus` matches the root `README.md` course index table.
2. **Blueprint Heading Sequence & Hierarchy:**
   - Enforces a single `#` H1, zero skipped ATX heading levels (`# -> ## -> ###`), the exact H2 sequence (`Learning Objectives` -> `Prerequisites` -> `Theoretical Foundations` -> `Practical / Code Implementation` -> `[Optional Real-World ... Case Study]` -> `Summary & Exercises`), required `Summary & Exercises` H3 subsections, and zero forbidden headings (e.g., `### Mini-Exercise`).
3. **Cross-Platform PNG Geometry & Captions:**
   - Reads PNG binary `IHDR` headers directly (no OS-specific `sips` or Pillow required) to assert uniform pixel width (`2992 px` default), zero missing/orphan PNGs in `figures/`, and a bold `**How to...**` caption immediately beneath every image.
4. **Zero-Tell Scenario Quiz Audit:**
   - Checks exact question count (default `7`), 4 options `A–D`, balanced `A/B/C/D` keys (`1–2` occurrences per letter), character-length parity spread across options (`WARN > 8`, `ERR > 12`), and zero `*`/`**` formatting tells inside option text.
5. **AST Micro-Code Budgets & Live `data/raw/` Execution:**
   - Parses Practical `python` blocks via Python's `ast` module to verify executable statement counts, physical line counts (automatically accounting for teaching docstrings), and max line width (`<= 100` chars).
   - Executes each snippet inside an isolated temporary working directory linked to `data/`, verifying that live `stdout`/`stderr` matches the lesson's ` ```text ` output blocks byte-for-byte.
6. **Capstone Module & Notebook Hygiene:**
   - Verifies Capstone `README.md` frontmatter and inspects any Capstone `*.ipynb` JSON to enforce `nbformat == 4`, clean stripped outputs (`"outputs": []`, `"execution_count": null`), and coaching `assert` cells.
7. **Terminology, Banned-Token & Scoped Word-Rule Hygiene:**
   - Scans reading lessons, Capstone files, scripts, and root docs against `banned_tokens` and `disallowed_word_rules` configured in `course_manifest.json`.

---

## 2. Usage

### Full Verification (With Live Python Execution on `data/raw/`)
Run inside the course's Python environment (e.g., `uv run` or a virtualenv containing the course's data libraries):

```bash
course-kit verify --repo-root .
```

For multi-repository setups where data, Capstone, or `course_manifest.json` live in sibling repositories:

```bash
course-kit verify \
  --repo-root ./theory \
  --data-dir ./practice/data \
  --capstone-dir ./practice/capstone \
  --manifest ./workspace/docs/course/course_manifest.json
```

### Structure-Only Check (During Early Scaffolding or Without Data Libraries)

```bash
course-kit verify --repo-root . --skip-exec --allow-placeholders
```
