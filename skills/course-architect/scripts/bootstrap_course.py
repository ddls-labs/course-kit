#!/usr/bin/env python3
"""Bootstrap a brand-new technical course repository using Course Kit templates.

Zero external dependencies (Python 3.9+ standard library).
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def render_template(raw: str, mapping: dict[str, str]) -> str:
    out = raw
    for key, val in mapping.items():
        out = out.replace(f"{{{{{key}}}}}", val)
    return out


def build_schedule_rows(reading_lessons: int) -> str:
    rows: list[str] = []
    block_idx = 1
    lesson_num = 1
    while lesson_num <= reading_lessons:
        if lesson_num + 1 <= reading_lessons:
            rows.append(
                f"| **Block {block_idx}** | Lessons {lesson_num}–{lesson_num + 1} | _Core Concepts & Guardrails ({lesson_num}–{lesson_num + 1})_ | ~1.6–2.0 hr |"
            )
            lesson_num += 2
        else:
            rows.append(
                f"| **Block {block_idx}** | Lesson {lesson_num} | _Core Concepts & Guardrails ({lesson_num})_ | ~50–60 min |"
            )
            lesson_num += 1
        block_idx += 1
    return "\n".join(rows)


def make_lesson_stub(num: int, total: int) -> str:
    is_capstone = num == total
    title = (
        f"Lesson {num}: End-to-End Guided Audit & Rescue Capstone"
        if is_capstone
        else f"Lesson {num}: Core Module {num}"
    )
    duration = "~2.5-3.5 hours" if is_capstone else "~45-60 min"
    prereq = "None" if num == 1 else f"Lesson {num - 1}"
    if is_capstone:
        return (
            f"---\n"
            f'title: "{title}"\n'
            f'estimated_duration: "{duration}"\n'
            f'prerequisites: "Lessons 1-{total - 1}"\n'
            f'domain_focus: "End-to-End Synthesis"\n'
            f"---\n\n"
            f"# {title}\n\n"
            f"_Placeholder: Build Guided 'Audit & Rescue' Capstone workbook using the `capstone-builder` skill._\n"
        )
    return (
        f"---\n"
        f'title: "{title}"\n'
        f'estimated_duration: "{duration}"\n'
        f'prerequisites: "{prereq}"\n'
        f'domain_focus: "Module {num} Focus"\n'
        f"---\n\n"
        f"# {title}\n\n"
        f"## Learning Objectives\n\n"
        f"- _Placeholder: Add 3-5 observable action-verb objectives (`<= 1` acronym each)._\n\n"
        f"## Prerequisites\n\n"
        f"- Completion of {prereq} and familiarity with basic Python and tabular data.\n\n"
        f"## Theoretical Foundations\n\n"
        f"### 1. Core Concept & Cost of Getting It Wrong\n\n"
        f"_Placeholder: Bridge from prior floor, state concrete failure mode, define concept cleanly._\n\n"
        f"## Practical / Code Implementation\n\n"
        f"_Placeholder: Add 4-5 row `data/raw/` preview + 1 poor vs. improved Python contrast + real output + Lesson {total} (Task {num}) bridge._\n\n"
        f"## Summary & Exercises\n\n"
        f"### Summary Checklist\n\n"
        f"- [ ] _Placeholder: Mirror Learning Objectives._\n\n"
        f"### Scope Boundary\n\n"
        f"_Placeholder: Paragraph 1 = 1-sentence scope exclusion. Paragraph 2 = specialist career-track orientation + bridge to Lesson {num + 1}._\n\n"
        f"### Further Reading & Official Docs\n\n"
        f"- _Placeholder: Add 4-6 official documentation and primary reference links._\n\n"
        f"### Where to Go Deeper\n\n"
        f"- _Placeholder: Add 3 free visual/interactive primers or open textbook chapters._\n\n"
        f"### Knowledge Check\n\n"
        f"_Placeholder: Add 7 scenario-based MCQs with balanced A/B/C/D keys and matched option lengths._\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a new technical course repository.")
    parser.add_argument("--target-dir", required=True, help="Directory to create/populate.")
    parser.add_argument("--title", required=True, help="Human-readable course title.")
    parser.add_argument("--lessons", type=int, default=10, help="Total lessons including Capstone (default: 10, min: 3).")
    parser.add_argument("--hours", default="11-14", help="Target total hours range (default: '11-14').")
    parser.add_argument(
        "--install-plugin",
        action="store_true",
        help="Copy course-kit into <target-dir>/.agents/plugins/course-kit for automatic workspace discovery.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing course governance files if target-dir is already initialized.",
    )
    args = parser.parse_args()

    if args.lessons < 3:
        raise SystemExit("--lessons must be at least 3 (2 reading lessons + 1 capstone).")

    target = Path(args.target_dir).resolve()
    existing_markers = [
        p for p in ("STYLE_GUIDE.md", "01_course_plan.md", "course_manifest.json") if (target / p).exists()
    ]
    if existing_markers and not args.force:
        raise SystemExit(
            f"Refusing to overwrite existing course files in {target} ({existing_markers}). Pass --force to overwrite."
        )
    target.mkdir(parents=True, exist_ok=True)

    skill_dir = Path(__file__).resolve().parent.parent
    kit_root = skill_dir.parent.parent
    tpl_dir = skill_dir / "templates"

    reading_lessons = args.lessons - 1
    capstone_prefix = f"{args.lessons:02d}"
    capstone_rows = "\n".join(
        f"| Task {i} | Lesson {i} | _Define specific defect audited and rescued from Lesson {i}_ |"
        for i in range(1, reading_lessons + 1)
    )
    schedule_rows = build_schedule_rows(reading_lessons)

    mapping = {
        "COURSE_TITLE": args.title,
        "TARGET_HOURS": args.hours,
        "LESSON_COUNT": str(args.lessons),
        "READING_LESSONS": str(reading_lessons),
        "CAPSTONE_PREFIX": capstone_prefix,
        "CAPSTONE_ROWS": capstone_rows,
        "SCHEDULE_ROWS": schedule_rows,
    }

    manifest_obj = json.loads((tpl_dir / "course_manifest.template.json").read_text(encoding="utf-8"))
    manifest_obj["course_title"] = args.title
    manifest_obj["target_hours"] = args.hours
    manifest_obj["capstone_module_prefix"] = f"{capstone_prefix}_"
    (target / "course_manifest.json").write_text(
        json.dumps(manifest_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (target / "STYLE_GUIDE.md").write_text(
        render_template((tpl_dir / "STYLE_GUIDE.template.md").read_text(encoding="utf-8"), mapping),
        encoding="utf-8",
    )
    (target / "COURSE_VISION.md").write_text(
        render_template((tpl_dir / "COURSE_VISION.template.md").read_text(encoding="utf-8"), mapping),
        encoding="utf-8",
    )

    agents_md = (
        f"# AGENTS.md – {args.title}\n\n"
        f"Read `STYLE_GUIDE.md`, `01_course_plan.md`, `COURSE_VISION.md`, and `course_manifest.json` before drafting or editing any lesson.\n\n"
        f"- Lessons live at `modules/NN_slug/README.md` (`01`–`{capstone_prefix}`). Keep YAML frontmatter (`title`, `estimated_duration`, `prerequisites`, `domain_focus`) and a single `#` H1 per file.\n"
        f"- Follow the `STYLE_GUIDE.md` blueprint in exact heading order. Keep Practical Python snippets standalone on `data/raw/`, inside AST/line/width budgets, and verified against live output.\n"
        f"- State scope exclusions explicitly in one sentence per lesson (`### Scope Boundary`) and never require real customer/patient/proprietary data.\n"
    )
    (target / "AGENTS.md").write_text(agents_md, encoding="utf-8")

    index_rows = []
    plan_sections = []
    for i in range(1, args.lessons + 1):
        slug = (
            f"{i:02d}_end_to_end_capstone"
            if i == args.lessons
            else ("01_problem_framing" if i == 1 else f"{i:02d}_module_{i:02d}")
        )
        mod_dir = target / "modules" / slug
        (mod_dir / "figures").mkdir(parents=True, exist_ok=True)
        stub = make_lesson_stub(i, args.lessons)
        (mod_dir / "README.md").write_text(stub, encoding="utf-8")
        focus = "End-to-End Synthesis" if i == args.lessons else f"Module {i} Focus"
        title_cell = (
            f"Lesson {i}: End-to-End Guided Audit & Rescue Capstone"
            if i == args.lessons
            else f"Lesson {i}: Core Module {i}"
        )
        index_rows.append(f"| {i} | [{title_cell}](modules/{slug}/README.md) | {focus} | Draft |")
        plan_sections.append(
            f"### Lesson {i} – {title_cell}\n- **Required topics:** _TBD_\n- **Key failure mode prevented:** _TBD_\n"
        )

    readme_md = (
        f"# {args.title}\n\n"
        f"Self-paced technical bootcamp (**~{args.hours} hours** across {args.lessons} connected modules built on one shared synthetic dataset in `data/raw/`).\n\n"
        f"## Course Index\n\n"
        f"| # | Lesson | Domain Focus | Status |\n"
        f"| --- | --- | --- | --- |\n"
        + "\n".join(index_rows)
        + "\n"
    )
    (target / "README.md").write_text(readme_md, encoding="utf-8")

    plan_md = (
        f"# Course Plan & Scope Boundaries – {args.title}\n\n"
        f"## 1. Per-Lesson Required Topics\n\n"
        + "\n".join(plan_sections)
        + "\n## 2. Explicit Scope Exclusions (Out of Scope by Design)\n\n"
        "| Lesson | Intentionally Excluded Topics | Neighboring Specialist Role That Owns Them |\n"
        "| :--- | :--- | :--- |\n"
        + "\n".join(f"| Lesson {i} | _Define out-of-scope depth_ | _Specialist track_ |" for i in range(1, reading_lessons + 1))
        + "\n"
    )
    (target / "01_course_plan.md").write_text(plan_md, encoding="utf-8")

    (target / "data" / "raw").mkdir(parents=True, exist_ok=True)
    (target / "data" / "raw" / ".gitkeep").write_text("", encoding="utf-8")
    (target / "scripts").mkdir(parents=True, exist_ok=True)

    if args.install_plugin:
        dest_plugin = target / ".agents" / "plugins" / "course-kit"
        if dest_plugin.exists():
            shutil.rmtree(dest_plugin)
        dest_plugin.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            kit_root,
            dest_plugin,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", ".git", ".venv", "*.egg-info"),
        )

    print(f"Bootstrapped '{args.title}' ({args.lessons} lessons) at {target}")
    if args.install_plugin:
        print(f"Installed workspace plugin at {target / '.agents/plugins/course-kit'}")


if __name__ == "__main__":
    main()
