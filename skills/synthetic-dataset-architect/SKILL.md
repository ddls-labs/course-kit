---
name: synthetic-dataset-architect
description: >-
  Design and generate one shared, deterministic (seed=42), 100% synthetic multi-table dataset in data/raw/ with human-readable columns and progressively planted real-world defects that weave across every lesson and the final Capstone. Use when creating a new course's dataset or auditing whether a course dataset creates genuine floor-to-floor continuity.
---

# Shared Synthetic Dataset Architect (`synthetic-dataset-architect`)

Great technical courses never bounce learners between unrelated `iris`, `titanic`, and `housing` toy files. Instead, they anchor **every lesson and the Capstone** on **one shared, deterministic (`seed=42`) synthetic multi-table dataset** (`data/raw/`) engineered with realistic planted defects that reveal themselves floor by floor.

---

## 1. Six Golden Rules for Pedagogical Datasets

1. **100% Synthetic & Deterministic (`seed=42`):**
   - Generate all files via a single standard-library Python script (`scripts/generate_data.py` using `random.Random(42)`). Zero privacy risk, zero external downloads, byte-identical regeneration on any OS.
2. **Compact, Laptop-Friendly Scale (`200–1,500` rows):**
   - Large enough for statistical confidence intervals, stratified splits, and rare-event traps to behave realistically (`n ~ 200–500` primary entities; `800–2,000` longitudinal events), yet small enough that every standalone lesson snippet runs in `< 0.5 seconds`.
3. **Human-Readable `snake_case` Column Names From Day 1:**
   - Name columns clearly (`account_id`, `group`, `event`, `latency_ms`, `amount_usd`) rather than cryptic legacy suffixes or opaque abbreviations (`val_x1_u_l`, `arm_cd_v2`). If one legacy unit suffix is kept intentionally for a teaching point, document it explicitly.
4. **Three Relational Grains (+ Optional Unstructured Fixture):**
   - **Entity table (`1 row per entity`, e.g., `accounts.csv`, `subjects.csv`, `services.csv`):** Cohort/treatment assignment, site/region, baseline attributes, completion/churn flag.
   - **Longitudinal measurement table (`up to K rows per entity`, e.g., `transactions.csv`, `visits.csv`, `metrics.csv`):** Timestamped observations across time windows (`Day0`/`Week4`.. or `T0`/`T1`..) with batch/region IDs.
   - **Sparse incident table (`0..M rows per entity`, e.g., `chargebacks.csv`, `adverse_events.csv`, `incidents.csv`):** Naturally sets up `many-to-one` row-multiplication join traps!
   - **Unstructured text fixture (`8–12 JSON records`, e.g., `reports.json`, `abstracts.json`, `postmortems.json`):** Includes 1 record where a tempting question has **zero supporting evidence** (abstention test) and 1 record containing an adversarial **prompt injection** payload.
5. **Planted Multi-Floor Defects (Never Random Noise):**
   - Every defect in `data/raw/` must exist to power a specific lesson contrast and a matching Capstone rescue task. Consult [planted_defects_catalog.md](./references/planted_defects_catalog.md) for ready-to-adapt defect recipes across FinTech, Cloud/SRE, Product/E-Commerce, and Life Sciences.
6. **Freeze Once Lesson 1 Ships:**
   - Verify all planted statistical effects, ML AUC deltas (e.g., leaked `0.95` vs. honest `0.70`), and cohort denominators **before** drafting prose. Once lessons and `2992 px` figures reference `data/raw/`, treat the raw CSV/JSON files as immutable ground truth.

---

## 2. Execution Workflow

1. Read `01_course_plan.md` and `COURSE_VISION.md` to list the exact failure modes taught in Lessons `1 .. N-1`.
2. Select 5–8 interconnected defects from [planted_defects_catalog.md](./references/planted_defects_catalog.md) so naïve analysis produces a dramatic wrong conclusion (e.g., *"the feature/treatment looks useless at `p = 0.93`, while a leaky ML model boasts `0.95 AUC`"*), whereas clean engineering rescues the true signal.
3. Write `scripts/generate_data.py` (stdlib `csv`, `json`, `random`, `math`, `datetime` only) and generate `data/raw/*`.
4. Run a verification script confirming every target metric, cohort denominator, edge case, and planted defect count, then record the canonical invariants in `COURSE_VISION.md` and Lesson 1's Data Dictionary.
