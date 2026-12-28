# Course Kit

**Universal L&D engineering CLI and multi-agent skill system for designing, writing, linting, illustrating, and cognitive-testing technical courses.**

Course Kit brings software-engineering rigor to technical education. It ships a **zero-dependency Python 3.9+ CLI** (`course-kit`) that runs standalone in any terminal or CI pipeline, paired with **9 portable `SKILL.md` workflows** and **6 specialist subagents** that install natively into **Claude Code**, **OpenAI Codex**, **Cursor**, **GitHub Copilot**, **Gemini CLI**, and **Antigravity**.

---

## Core Design Philosophy

1. **Demystify without dumbing down:** Turn intimidating technical topics into calm, intuition-first lessons for junior engineers, analysts, and career switchers while keeping every scientific and engineering claim rigorous.
2. **One multi-story building, not ten separate bungalows:** Bind every lesson and the final Capstone to **one shared, deterministic (`seed=42`) synthetic dataset** with realistic planted defects that unfold floor by floor.
3. **Two-pass spiral mastery:** Pass 1 removes fear and builds a clear mental map and career compass; Pass 2 locks in production judgment through deliberate **Two-Pass Spiral Recall**.
4. **Deterministic linting + cognitive simulation:** Combine fast AST, PNG-header, quiz-parity, and live-code linters with a **two-tier human-cognitive learner simulation** (`🟢 / 🟡 / 🔴` Author Traffic-Light Triage) that compresses two weeks of line-by-line proofreading into ~90 minutes.

---

## Quickstart

### 1. Run Directly via `uvx`, `pipx`, or Local Clone (Zero Dependencies)

```bash
# Run without installing via uvx
uvx --from git+https://github.com/ddls-labs/course-kit course-kit --help

# Or install globally via pipx / uv tool
uv tool install git+https://github.com/ddls-labs/course-kit

# Or run straight from a git clone (standard-library Python 3.9+ only)
git clone https://github.com/ddls-labs/course-kit.git
./course-kit/course-kit --help
```

### 2. Scaffold a Brand-New Course Repository

```bash
course-kit init ./my-new-course \
  --title "Production Data Engineering for FinTech" \
  --lessons 8 \
  --hours "10-12" \
  --harness all
```

Generates `01_course_plan.md`, `COURSE_VISION.md`, `STYLE_GUIDE.md`, `course_manifest.json`, `modules/01_.../README.md` through `modules/08_.../README.md`, `data/raw/`, and ready-to-use AI harness configs.

### 3. Install Adapters into Any AI Coding Harness

```bash
# Install for all major AI coding harnesses in an existing repo
course-kit install --target all --dir ./my-course

# Or target a single tool (workspace or --global)
course-kit install --target claude --dir ./my-course
course-kit install --target cursor --dir ./my-course
course-kit install --target codex --dir ./my-course
course-kit install --target copilot --dir ./my-course
course-kit install --target antigravity --global
```

| Target (`--target`) | What Gets Installed |
| :--- | :--- |
| **`claude`** (Claude Code) | `.claude/skills/*`, `.claude/agents/*.md` (mapped to `sonnet` / `haiku` + read-only tool guards), and `CLAUDE.md` |
| **`codex`** (Codex / Gemini CLI) | Open Agent Skills layout under `.agents/skills/*` and `AGENTS.md` |
| **`cursor`** (Cursor) | `.cursor/rules/course-kit.mdc` (glob-scoped MDC rule), `.agents/skills/*`, and `AGENTS.md` |
| **`copilot`** (GitHub Copilot) | `.github/copilot-instructions.md`, `.github/agents/*.agent.md`, and `.agents/skills/*` |
| **`antigravity`** (Antigravity) | `.agents/plugins/course-kit/` (or `~/.gemini/config/plugins/course-kit` with `--global`) |

### 4. Standalone CLI & CI Verification (No AI Harness Required)

```bash
# Full deterministic verification (frontmatter, headings, 2992 px PNGs, 7-Q quiz parity, AST budgets & live code execution)
course-kit verify --repo-root .

# Multi-repo course support (when theory, data, Capstone, and manifest live in separate repositories)
course-kit verify \
  --repo-root ./theory \
  --data-dir ./practice/data \
  --capstone-dir ./practice/capstone \
  --manifest ./workspace/docs/course/course_manifest.json

# Verify PNG dimensions (2992 px), orphan images, and bold "How to read" captions
course-kit figures --repo-root .

# Scan cross-lesson bridges, cleaning idioms, backtick diet, and acronym load
course-kit seams --repo-root . --strict

# Build Stage-0 cognitive friction telemetry & isolated learner simulation bundle
course-kit sim prepare --repo-root . --lesson 1 --out-dir /tmp/learner_sim
```

---

## The 7-Stage Course Production Pipeline

```mermaid
flowchart LR
    S1["1. Architecture & Manifest<br/>(course-architect)"] --> S2["2. Shared Synthetic Data<br/>(synthetic-dataset-architect)"]
    S2 --> S3["3. Golden Master & 2992px Visuals<br/>(golden-master-lesson + editorial-visuals)"]
    S3 --> S4["4. Deterministic Linter & Blind 6-Axis QA<br/>(course-kit verify + blind-quality-audit)"]
    S4 --> S5["5. Human-Cognitive Learner Sim<br/>(human-cognitive-sim -> 🟢/🟡/🔴 Triage)"]
    S5 --> S6["6. Cut-Candidate Triage & Forensic Seams<br/>(course-kit seams + course-polish-and-seams)"]
    S6 --> S7["7. Guided 'Audit & Rescue' Capstone<br/>(capstone-builder)"]
```

| Stage | Goal | CLI / Skill | Specialist Subagents |
| :--- | :--- | :--- | :--- |
| **1. Architecture** | Distill stakeholder brief into locked syllabus, scope exclusions, vision, style guide & `course_manifest.json` | `course-kit init`, `course-architect` | – |
| **2. Shared Dataset** | Build one deterministic (`seed=42`) multi-table dataset with progressive planted defects | `synthetic-dataset-architect` | – |
| **3. Golden Master & Visuals** | Craft 1 reference lesson to perfection first (`2992 px` visuals, micro-code, 7-Q quiz), then scale across floors | `course-kit figures`, `golden-master-lesson`, `editorial-visuals` | `lesson-author`, `editorial-figure-designer` |
| **4. Linter & Blind 6-Axis QA** | Execute all snippets live on `data/raw/`, enforce AST/quiz/PNG budgets, then run blind `0–10` audits to `>= 9.8` | `course-kit verify`, `blind-quality-audit` | `blind-lesson-auditor`, `cross-course-architect` |
| **5. Human-Cognitive Sim** | Test beginner comprehension via 4-slot lossy RAM, nonce-term masking, blind PNG squint & closed-book quiz | `course-kit sim`, `human-cognitive-sim` | `simulated-learner` *(lightweight model tier)* |
| **6. Bloat Triage & Seams** | Walk author through `CUT_CANDIDATES.md`, eliminate cross-lesson contradictions, and calibrate study durations | `course-kit seams`, `course-polish-and-seams` | `forensic-seam-auditor` |
| **7. Guided Capstone** | Ship a 1-notebook "Audit & Rescue" Capstone (`8–10` guided `...` cells, `1–3` lines each, coaching `assert` checks) | `capstone-builder` | `lesson-author` |

---

## Bundled Subagents & Skills

### 6 Specialist Subagents (`agents/`)

| Subagent | Access Mode | Model Tier | Responsibility |
| :--- | :--- | :--- | :--- |
| `lesson-author` | Read / Write / Run | **Frontier** (Opus / Sonnet / GPT-5 / Gemini Pro) | Drafts and refactors lessons, micro-code contrasts, data previews, and calibrated 7-question scenario quizzes. |
| `editorial-figure-designer` | Read / Write / Run | **Frontier** (Multimodal) | Generates `2992 px` Matplotlib diagrams using `figure_theme.py` and performs high-res visual collision checks. |
| `blind-lesson-auditor` | **Read-Only** | **Frontier** (Multimodal) | Grades at most 2 lessons per run with zero inflation (`0.0–10.0`) across all 6 Golden Master axes + PNG inspection. |
| `cross-course-architect` | **Read-Only** | **Frontier** | Audits vertical floor-to-floor continuity ("one multi-story building"), Two-Pass Spiral Recall, and shared-dataset invariants. |
| `simulated-learner` | **Read-Only** | **Lightweight** (Haiku / GPT-4o-mini / Flash-Lite) | Experiences isolated chunks/PNGs/code/quizzes under a 4-slot (80-word) working-memory cap and B1+/B2 English constraints. |
| `forensic-seam-auditor` | **Read-Only** | **Frontier** | Hunts cross-lesson contradictions, cleaning-recipe drift, visual-to-prose mismatches, and broken Capstone bridges. |

### 9 Progressive-Disclosure Skills (`skills/`)

1. **`course-architect`** – Stakeholder brief extraction, syllabus scope exclusions, bootcamp hour budgeting, and repository scaffolding.
2. **`synthetic-dataset-architect`** – Multi-table `seed=42` synthetic dataset engineering with cross-domain planted-defect blueprints.
3. **`golden-master-lesson`** – Golden Master lesson structure, term breathing, code-font diet, human-words KaTeX, Micro-Code ("Lesson 1 Rule"), and anti-tell quiz craft.
4. **`editorial-visuals`** – `2992 px` diagram design system (`figure_theme.py`), 2-second visual hierarchy rules, `**How to read...:**` captions, and cross-platform PNG verifier.
5. **`deterministic-course-linter`** – Config-driven `verify_course.py` validating YAML frontmatter, ATX headings, PNG widths, quiz balance/length parity, AST code budgets, live code execution, Capstone `.ipynb` hygiene, and scoped word rules.
6. **`blind-quality-audit`** – Parallel blind subagent audit orchestration and the 6-axis `0.0–10.0` rubric (`>= 9.8` convergence loop).
7. **`human-cognitive-sim`** – Stage-0 RAM/CEFR scanner, anti-cheat bundler, 3 learner archetypes, and Stage-5 Author Traffic-Light Triage (`🟢 / 🟡 / 🔴`).
8. **`course-polish-and-seams`** – Interactive `CUT_CANDIDATES.md` walkthrough protocol and 4-auditor forensic seam closure.
9. **`capstone-builder`** – Guided "Audit & Rescue" Jupyter notebook architecture (`8–10` fill-in-the-blank stations, coaching `assert` checks, 100% local offline execution).

---

## Configuration via `course_manifest.json` (Optional)

Every `course-kit` command runs **out of the box with zero configuration** on any course structured as `modules/NN_slug/README.md`. To enforce custom project budgets or scoped vocabulary rules, place a `course_manifest.json` in your repo (generated automatically by `course-kit init`):

```json
{
  "course_title": "Your Course Title",
  "target_hours": "11-14",
  "golden_master_lesson": "modules/01_problem_framing/README.md",
  "capstone_module_prefix": "10_",
  "canonical_data_dir": "data/raw",
  "figure_width_px": 2992,
  "min_figures_per_lesson": 3,
  "max_figures_per_lesson": 6,
  "quiz_questions_per_lesson": 7,
  "quiz_max_option_spread_warn": 8,
  "quiz_max_option_spread_error": 12,
  "code_budget": {
    "expected_python_blocks_in_practical": 2,
    "poor_max_ast_statements": 14,
    "improved_max_ast_statements": 16,
    "max_physical_lines": 24,
    "max_line_width": 100,
    "lesson_overrides": {}
  },
  "banned_tokens": [],
  "id_prefixes": ["TXN", "ACCT"],
  "disallowed_word_rules": [],
  "friction_lexicon_extra": [],
  "author_signatures": []
}
```

## License

MIT – see [LICENSE](LICENSE).
