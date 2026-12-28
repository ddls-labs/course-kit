---
name: course-architect
description: >-
  Distill stakeholder briefs or raw interview transcripts into a cohesive technical course architecture ("one multi-story building"), locking the syllabus, scope exclusions, realistic B1+/B2 study-hour budget, style bible, machine-readable course_manifest.json, and repository scaffold. Use when starting a new course, aligning on course vision after stakeholder discussions, or bootstrapping a fresh course repository.
---

# Course Architect (`course-architect`)

Turn an unstructured course idea, stakeholder brief, or raw conversation transcript into a **locked, zero-bloat engineering architecture** before writing a single lesson.

---

## 1. Stakeholder Brief & Transcript Distillation Protocol

When given raw notes or an unsplit stakeholder conversation transcript:
1. **Separate hard constraints from soft wishes** without immediately editing course files:
   - *Audience baseline:* What do learners genuinely know on Day 1 (e.g., basic Python/SQL/Git) vs. what is 0% unfamiliar territory? What is their realistic working English level (e.g., B1+/B2 non-native vs. native)?
   - *Core purpose:* Is this a hardcore specialist certification or an **orientation + fear-removal + career-compass** course proving *"this domain is logical and approachable, and here is which role you might fall in love with"*?
   - *Duration target:* Record both the organic lean budget and the stakeholder's target hour window (e.g., 12–15 hours). Never pad lessons with fluff to hit an hour target – remember that first-time B1+/B2 technical reading (~125 wpm) + diagram inspection + code tracing + scenario quizzes + a 2.5–3.5 hr Capstone naturally lands a 9+1 lesson course at ~11–14.5 hours.
   - *Deferred blocks:* Identify elements best built *post-factum* once core lessons stabilize (e.g., `Where to Go Deeper` navigation blocks or optional interactive review games).
2. **Present a crisp alignment memo first** and lock changes into `COURSE_VISION.md`, `01_course_plan.md`, and `STYLE_GUIDE.md` only after author confirmation.

---

## 2. The "One Multi-Story Building" Architectural Rules

Design every course as **one connected multi-story building** rather than $N$ disconnected blog posts:

1. **Explicit Scope Exclusions (§11 Rule):**
   - Every syllabus (`01_course_plan.md`) must declare **both** required per-lesson topics and an explicit **Excluded Topics** table. Saying *"no deep learning in Lesson 5"* or *"no formal regulatory certification in Lesson 8"* protects beginner cognitive load and prevents scope creep across subagents.
2. **1-to-1 Lesson-to-Capstone Spine:**
   - Map Lessons `1 .. N-1` directly to `Tasks 1 .. N-1` of the final Lesson `N` Guided "Audit & Rescue" Capstone (plus one final executive sign-off task) in `COURSE_VISION.md`.
3. **Two-Pass Spiral Recall Design:**
   - *First pass:* Fearless intuition, concrete failure stories, visual diagrams, and career-track orientation.
   - *Second pass:* Deepened professional mastery as foundational terms defined on Floors 1–3 reappear naturally (with brief parenthetical reminders) on upper floors.
4. **Machine-Readable Contract (`course_manifest.json`):**
   - Lock structural budgets (figure pixel width, quiz question count, option length spread, AST statement & line limits, banned legacy column names, domain friction lexicon, and intentional `author_signatures`) in `course_manifest.json` using [course_manifest.template.json](./templates/course_manifest.template.json).

---

## 3. Bootstrapping a Brand-New Course Repository

Run [bootstrap_course.py](./scripts/bootstrap_course.py) (standard-library Python 3.9+, zero external dependencies) to scaffold a clean repository from [STYLE_GUIDE.template.md](./templates/STYLE_GUIDE.template.md), [COURSE_VISION.template.md](./templates/COURSE_VISION.template.md), and [course_manifest.template.json](./templates/course_manifest.template.json):

```bash
course-kit init /path/to/new-course-repo \
  --title "Practical Cloud Reliability & Telemetry" \
  --lessons 8 \
  --hours "10-13" \
  --harness all
```

### Verification Step
Confirm that `<target-dir>` contains `README.md`, `01_course_plan.md`, `COURSE_VISION.md`, `STYLE_GUIDE.md`, `AGENTS.md`, `course_manifest.json`, `data/raw/`, and `modules/01_.../README.md` through `modules/0N_.../README.md`, and that `course_manifest.json` parses cleanly with `python3 -m json.tool`.
