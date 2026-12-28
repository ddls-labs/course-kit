# Universal Junior Learner Personas, JSON Schemas & Author Triage Template

Reference specification for `human-cognitive-sim` and the `simulated-learner` subagent.

---

## 1. The Three Complementary Learner Archetypes

Never instruct a simulated student to "pretend to be slow." Instead, give each **lightweight low-reasoning model** call an explicit **knowledge inventory** and **cognitive friction trigger** so real blind spots surface naturally across code, visuals, math, and domain vocabulary:

### Persona 1 – `alex_code_switcher` (Junior Software / Python Developer Switching Domains)
- **Baseline skills:** 4-month coding bootcamp or regional CS bachelor. Comfortable with basic Python (`def`, `dict`, `pandas.read_csv`, `.merge`, `.groupby`, `pytest` asserts) and everyday Git (`commit`, `push`, PRs).
- **Hard knowledge gaps:** **0% target-domain vocabulary** (knows zero specialized finance, clinical, SRE, or manufacturing nouns unless the text defines them from scratch); **rusty university probability** (panics when terms like *covariate*, *ANCOVA*, *FDR*, *conformal*, or *estimand* appear without a toy intuition first).
- **English level:** **Technical B1+**. Reads short code docs easily; stumbles on 30+ word academic sentences, rare literary verbs (*belabor*, *flatter*, *confront*), and 3–4 word noun stacks.
- **Emotional filter:** *"Cut the academic ceremony – show me in plain words what breaks in the data and how 10 lines of clean Python fix it!"*

### Persona 2 – `maya_visual_analyst` (Junior Data / BI / Product Analyst)
- **Baseline skills:** Economics, BI, or applied-math graduate. Comfortable with spreadsheets, SQL `SELECT / JOIN / GROUP BY`, summary tables, and reading charts. Always asks *"what product or operational decision changes because of this?"*
- **Hard knowledge gaps:** **Intimidated by heavy CLI/DevOps & ML class plumbing** (lockfiles, SHA hashes, git filters, nested pipeline objects) and **scared of dense math notation**. Relies heavily on **visual diagrams and comparison tables** before reading dense prose.
- **English level:** **B2-**. Needs concrete cause-and-effect sentences; drifts into diagonal skimming if 3 abstract rules appear back-to-back without a concrete entity story.
- **Emotional filter:** Needs confidence that *"this isn't esoteric math reserved for PhDs – I can genuinely thrive as an analyst in this domain."*

### Persona 3 – `sam_domain_intern` (Subject-Matter Bachelor Intern Pivoting Into Tech)
- **Baseline skills:** Bachelor degree in the course's target subject domain (e.g., wet-lab biology/chemistry, finance/accounting, mechanical engineering, operations). Comfortable with basic domain nouns.
- **Hard knowledge gaps:** **Self-taught messy notebook scripter** (`final_v4_fixed.ipynb`, copy-pasted snippets). **0% software engineering discipline** (never used schema contracts, idempotent pipelines, or provenance logs), **0% ML validation hygiene** (routinely leaks test rows or trusts 95% accuracy on rare events), **0% production AI or industry data standards**.
- **English level:** **B2** (reads domain summaries fine; trips on software-architecture and statistical-inference jargon).
- **Emotional filter:** Looking for a **career compass** (*Data Engineer vs. Domain Data Analyst vs. Applied ML Engineer vs. AI Systems Builder*).

> **30-Second Domain Adaptation:** Keep the 3 cognitive shapes identical and swap only Persona 3's bachelor major to match your course domain (e.g., *Economics/Accounting intern* for FinTech; *Junior SysAdmin* for Cloud/SRE; *Bio/Chem intern* for Life Sciences; *Marketing/Ops grad* for Product Analytics).

---

## 2. Strict JSON Output Schemas for Stages 1–4

### Stage 1 – Sequential 650-Word Chunk Pass (4-Slot Lossy Working Memory)
At chunk `k`, the stateless lightweight-model agent sees **ONLY** its Persona Card, its `memory_4_slots` array from chunk `k-1` (`[]` on chunk 1), and `chunks/chunk_0k.md`:

```json
{
  "chunk_id": "chunk_02",
  "persona": "alex_code_switcher",
  "kitchen_retell": "2–3 conversational sentences explaining the core idea to a teammate over coffee. FORBIDDEN: merely repeating or transliterating technical jargon without stating everyday meaning.",
  "parrot_risk_self_check": "Name 1 term from this chunk understood only superficially (or 'none').",
  "reread_quotes": [
    {
      "exact_quote": "Exact sentence fragment from chunk (<= 25 words) that required re-reading",
      "reason": "Forgot earlier term / too many new words at once / heavy B2+ syntax / missing logical bridge"
    }
  ],
  "vibe_score": 1,
  "vibe_note": "Scale -2 (intimidating/dry, want to close tab) to +2 (clear, energizing, not scary at all).",
  "memory_4_slots": [
    "Slot 1 (max 20 words): single most important takeaway retained",
    "Slot 2 (max 20 words): ...",
    "Slot 3 (max 20 words): ...",
    "Slot 4 (max 20 words): ..."
  ]
}
```

> **Hard enforcement:** `memory_4_slots` MUST hold **at most 4 strings** and **at most 80 words combined**. Truncate in Python between turns whenever an agent exceeds 80 words.

### Stage 2 – Alien-Term (`CONCEPT_01..06`) Masking Pass
Reads **only** `masked/masked_slice.md`:

```json
{
  "inferred_meanings": [
    {
      "placeholder": "CONCEPT_01",
      "plain_language_guess": "What this concept means judged ONLY from surrounding prose scaffolding (do not guess the real English word)",
      "confidence_1_to_5": 4,
      "missing_bridge": "What tiny hint or example would have made this 5/5 clear on first read?"
    }
  ],
  "practical_check": "Short plain-language answer applying the masked section's core mechanism to a concrete case."
}
```

### Stage 3A – Blind 5-Second Figure Squint Pass (PNG Only, Zero Lesson Text)
Views **only** `figures/XX.png` at high resolution:

```json
{
  "figure": "figures/01_example.png",
  "five_second_takeaway": "One simple sentence stating what this diagram teaches in the first 5 seconds",
  "confusing_elements": [
    "Any card, arrow, symbol, or abbreviation on the PNG that confuses a viewer without caption text"
  ],
  "emotional_effect": "simplifies | neutral | intimidates"
}
```

### Stage 3B – Rubber-Duck Code Trace (Preview Table + Code Only)
Reads **only** `isolated/improved_code_only.md`:

```json
{
  "search_pause_lines": [
    {
      "code_fragment": "Exact code fragment",
      "junior_question": "What makes a junior with 3 months of Python/pandas pause here to search docs?"
    }
  ],
  "overall_scare_level_1_to_5": 2
}
```

### Stage 4 – Closed-Book Quiz + Coffee-Machine Pitch + Career Compass
Sees **only** `quiz/blind_questions.md`, the persona's surviving `memory_4_slots`, and its accumulated 1-sentence-per-chunk lesson diary (all raw lesson chunks closed!):

```json
{
  "persona": "alex_code_switcher",
  "quiz_answers": {
    "Q1": {"choice": "C", "confidence_1_to_3": 3, "gut_reasoning": "Short memory-based reason"}
  },
  "coffee_machine_pitch": {
    "core_idea_no_jargon": "Main lesson point in 2 plain sentences",
    "fatal_rookie_mistake": "Biggest trap beginners fall into",
    "is_it_still_scary": "Did fear disappear ('logical and doable') or does it still feel like 'magic for specialists'?"
  },
  "career_compass": {
    "spark_1_to_5": 4,
    "which_role_feels_closer": "Which specialist track became clearer and sparked curiosity to explore deeper?"
  }
}
```

---

## 3. Stage 5 Report Template – Author Traffic-Light Triage (`🟢 / 🟡 / 🔴`)

Write in the human author's preferred working language so they can review an entire lesson in **~10 minutes**:

```markdown
# Author Traffic-Light Triage – <Lesson Title>

## 1. 30-Second Executive Verdict
- **Junior Accessibility (`Alex / Maya / Sam` on Lightweight Learner Tier):** `X.X / 10` *(target sweet spot: `7.5–8.5 / 10`)*
- **"It's Not Scary!" & Career Spark (`1–5`):** `<avg X.X / 5>` + which track sparked each persona
- **Closed-Book Quiz Delta:** `No-Read Control: X/7 -> Post-Read Closed-Book: Y/7`
- **Calibrated Study Time:** `Current YAML: <old>` -> `Recommended B1+/B2 YAML: ~XX–YY min`
- **Author Time Saved:** `🟢 Skip: N screens` | `🟡 Minor: M screens` | `🔴 Read Personally: K hotspots (~W words out of Total)`

## 2. Section-by-Section Traffic-Light Map
| Section | Stage-0 Scanner (RAM / B1-B2) | 4-Slot Comprehension (3 Personas) | Blind PNG & Code Trace | Author Action |
| :--- | :---: | :---: | :---: | :--- |
| `Part 1 ...` | 🟢 | 🟢 | 🟢 | **🟢 Skip (flows cleanly)** |
| `Part 2 ...` | 🔴 (`6.8/250w`) | 🔴 (lost thread) | 🟡 | **🔴 Read Card #1 below** |

## 3. Top `🔴 Red` Decision Cards (Only Where `>= 2` Signals Converged)

### 🔴 Card #1 – [README.md](file:///abs/path/to/modules/NN_slug/README.md#L50-L78) (`<Subsection>`)
- **Where the learner stumbled:** exact quote + converged signals (RAM eviction / failed `CONCEPT_XX` masking / confusing PNG badge / missed closed-book quiz item).
- **20-second plain-language domain briefing for the author:** what this concept actually means and whether `01_course_plan.md` requires every sub-detail or permits unpacking.
- **Ready-to-apply patch (`Before -> After`):**
  - *Before:* `...`
  - *After (more breathing room, zero loss of technical truth):* `...`
```
