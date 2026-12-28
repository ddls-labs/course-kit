---
name: human-cognitive-sim
description: >-
  Simulate how real junior engineers, analysts, and career switchers experience, understand, and retain technical course lessons under mechanically enforced human cognitive constraints (4-slot 80-word working memory on a lightweight low-reasoning model, B1+/B2 English friction telemetry, alien-term masking against pretraining bias, blind 5-second PNG squint tests, rubber-duck code trace, and closed-book quiz delta), producing a 90-minute Author Traffic-Light Triage (🟢 / 🟡 / 🔴) and honest YAML study-time calibration. Use whenever evaluating human readability ("human eyes", "junior simulation", "author traffic light") without spending weeks reading line by line.
---

# Human-Cognitive Learner Simulation (`human-cognitive-sim`)

Frontier reasoning models (Claude Opus / Sonnet, GPT-5 / o3, Gemini Pro) have 200k+ token recall and deep pretraining, so they effortlessly bridge 35-word academic sentences and 20 stacked jargon terms – grading a dense lesson `9.9 / 10` even when a real junior hire tunes out on paragraph three.

This skill replaces "LLM checklist roleplay" with **mechanically enforced human cognitive limits**, compressing a human course author's review from 2 weeks of exhausting reading down to **~10–15 minutes per lesson**.

---

## 1. Core Architectural Laws

1. **Two-Tier Model Split (Lightweight Learner Tier vs. Frontier Director Tier):**
   - **Simulated Learners (Stages 1–4) MUST run on a lightweight low-reasoning model** (such as Claude Haiku, GPT-4o-mini / GPT-5-mini low, or Gemini Flash-Lite). Disabling heavy chain-of-thought ensures elliptical leaps, noun stacks, and concept overload fail fast – matching real first-pass human reading.
   - **Course Director / Triage Synthesizer (Stage 5) runs on a frontier reasoning model**, turning raw stumbles into concise Author Decision Cards (`🟢 / 🟡 / 🔴`) with ready-to-apply `Before -> After` patches.
2. **Desirable Difficulty Sweet Spot (`7.5–8.5 / 10`, Never `10 / 10` Mush):**
   - On the lightweight learner tier, an accessibility score of **`7.5–8.5 / 10`** with **Career Spark `>= 4.0 / 5`** is the ideal target. Pushing a lightweight low-reasoning model all the way to `10 / 10` strips away healthy technical depth and over-chews the material.
3. **Physical Anti-Cheat Isolation:**
   - Always run `course-kit sim prepare` (or [prepare_sim_bundle.py](./scripts/prepare_sim_bundle.py)) into `<scratch_dir>/learner_sim/` first.
   - Forbid simulated learner subagents from reading `modules/*` or any `SECRET_*` file. Feed them **only** isolated chunks, masked slices, bare `.png` paths, isolated code, and answer-stripped quizzes.
4. **Two-Wave Calibration on Anchor Lessons:**
   - When calibrating on a new course, run **Wave 1 on 2 early lessons the author knows best** (e.g., `L1` and `L2`), then **Wave 2 on 1 mid-course modeling/architecture lesson** (e.g., `L5`) to lock thresholds with the author before fanning out across all remaining lessons in parallel.
5. **Read-Only by Default:**
   - Never edit `modules/*` during an evaluation run unless the author approves `🔴 Red` cards or explicitly instructs you to relieve all `🔴 Red` hotspots and re-verify.

---

## 2. Step-by-Step Execution Procedure

### Step 1 – Run Deterministic Stage-0 Scanner, Duration Estimator & Anti-Cheat Bundler

```bash
course-kit sim prepare \
  --repo-root . \
  --lesson 1 \
  --out-dir <scratch_dir>/learner_sim
```

Inspect `<out_dir>/<lesson_slug>/stage0_summary.md` and `stage0_telemetry.json` for:
- ~250-word LMS screen telemetry (`concept_velocity_per_250w`, `max_sentence_words`, `c1_c2_friction_terms`, `skim_warning`).
- AST Python API-surface load (`distinct_imports_count`, `distinct_methods_count`).
- **Calibrated B1+/B2 First-Pass Study Duration** (`recommended_yaml_duration`, e.g., `~45–55 min` or `~55–65 min` computed at ~125 wpm non-native technical reading + visual + code + quiz time).

### Step 2 – Run Constrained Lightweight-Model Passes (Stages 1–4)

Load the 3 learner personas (`alex_code_switcher`, `maya_visual_analyst`, `sam_domain_intern`) and exact JSON schemas from [personas_and_triage.md](./references/personas_and_triage.md):

1. **Stage 1 – 650-Word Sequential Chunk Reading with 4-Slot (80-Word) Lossy Memory:**
   - Step through `chunks/chunk_01.md .. chunk_0K.md` per persona. Each turn is a **fresh stateless lightweight-model call** receiving **only** the Persona Card + the previous turn's `memory_4_slots` (hard-truncated to `<= 4` items and `<= 80` words!) + `chunk_0k.md`.
   - Flag **"Parrot / Fake Understanding"** whenever the conversational retell merely repeats technical terms instead of stating everyday cause-and-effect meaning.
2. **Stage 2 – Alien-Term (`CONCEPT_01..06`) Nonce Masking Check:**
   - 1 fresh lightweight-model agent reads **only** `masked/masked_slice.md` (without `SECRET_nonce_map.json`) and infers what each masked concept means purely from surrounding scaffolding, exposing curse-of-knowledge shortcuts.
3. **Stage 3 – Blind 5-Second Figure Squint & Rubber-Duck Code Trace:**
   - *Figures:* 1 fresh lightweight-model agent views **only** each `.png` in `isolated/figures_manifest.json` at high resolution, reporting its 5-second takeaway and any confusing label/arrow.
   - *Code:* 1 fresh lightweight-model agent reads **only** `isolated/improved_code_only.md` and flags lines where a junior with 3 months of Python/pandas pauses to search; orchestrator checks `SECRET_post_code_prose.md` to confirm every flagged line is explained right beneath the code.
4. **Stage 4 – Pre-Read Control vs. Closed-Book Post-Read Quiz + Career Compass:**
   - *No-Read Control:* 1 fresh lightweight-model agent answers `quiz/blind_questions.md` cold (note: high common-sense score on early orientation lessons is acceptable if confidence-building is desired; flag only when mid/late-course technical traps are trivially guessable).
   - *Closed-Book Post-Read:* Each persona answers `quiz/blind_questions.md`, gives a 60-second coffee-machine pitch (*"is this actually approachable?"*), and scores Career Spark (`1–5`) using **only its surviving `memory_4_slots` notes plus a 1-sentence-per-chunk lesson diary** (so early-chunk core ideas are tested fairly while all raw lesson files stay closed).
   - Grade deterministically:
     ```bash
     course-kit sim grade-quiz \
       --key <out_dir>/<lesson_slug>/quiz/SECRET_answer_key.json \
       --attempts <out_dir>/<lesson_slug>/quiz_attempts.json
     ```

### Step 3 – Synthesize Stage 5 Author Traffic-Light Triage (`🟢 / 🟡 / 🔴`)

Compile the report using Section 3 of [personas_and_triage.md](./references/personas_and_triage.md):
- **`🟢 Green (Skip – flows smoothly)`**
- **`🟡 Yellow (Minor polish optional)`**
- **`🔴 Red (Read personally – 2+ signals converged)`**: Cap at the Top 2–4 hotspots per lesson. Every `🔴 Red` card includes: (1) clickable `file:///...#Lxx-Lyy` link + exact learner stumble, (2) a **20-second plain-language domain explainer for the author** + `01_course_plan.md` scope check, and (3) a ready-to-apply **`Before -> After`** patch.
