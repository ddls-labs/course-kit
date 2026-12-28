#!/usr/bin/env python3
"""Deterministic cross-lesson seam, Capstone-bridge, cleaning-idiom, and visual-calm scanner.

Zero external dependencies (standard-library Python 3.9+).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

COMMON_ACRONYMS = {
    "CSV", "SQL", "API", "JSON", "HTML", "CSS", "PDF", "URL", "URI",
    "ID", "IDS", "RAM", "CPU", "GPU", "AI", "ML", "LLM", "PR", "CLI",
    "IDE", "OS", "HTTP", "HTTPS", "UTC", "QA", "UI", "UX", "OK",
}

RECORD_ID_RE = re.compile(r"\b[A-Z]{2,6}-\d+\b")
ALL_CAPS_SHOUT_RE = re.compile(r"(?:\b[A-Z]{2,}\b[\s,:;!?.\"'()/-]+){2,}\b[A-Z]{2,}\b")
YEAR_RE = re.compile(r"\b(?:199\d|20[0-3]\d)\b")


def is_capstone_dir(dir_name: str, manifest: dict) -> bool:
    if "capstone_module_prefix" in manifest and str(manifest["capstone_module_prefix"]).strip():
        return dir_name.startswith(str(manifest["capstone_module_prefix"]).strip())
    return "capstone" in dir_name.lower()


def strip_code_fences(md_text: str) -> str:
    out_lines = []
    in_fence = False
    for ln in md_text.splitlines():
        if ln.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out_lines.append(ln)
    return "\n".join(out_lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan cross-lesson references, Capstone bridges, cleaning idioms, and prose hygiene.")
    parser.add_argument("--repo-root", default=".", help="Path to course repository root.")
    parser.add_argument("--data-dir", default=None, help="Optional external data/raw directory.")
    parser.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any structural bridge error is found.")
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    manifest_path = Path(args.manifest).resolve() if args.manifest else (root / "course_manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    id_prefixes = tuple(str(p).strip().upper() for p in manifest.get("id_prefixes", []) if str(p).strip())

    all_modules = sorted((root / "modules").glob("*/README.md"))
    total_modules = len(all_modules)
    lessons = [p for p in all_modules if not is_capstone_dir(p.parent.name, manifest)]
    if not lessons:
        raise SystemExit(f"No reading lessons found under {root / 'modules'}")

    issues: list[str] = []
    advisories: list[str] = []

    print(f"=== 1. CAPSTONE BRIDGES & CROSS-LESSON REFERENCES ({len(lessons)} READING LESSONS) ===")
    for idx, p in enumerate(lessons, 1):
        slug = p.parent.name
        num_m = re.match(r"^(\d+)_", slug)
        expected_num = int(num_m.group(1)) if num_m else idx
        txt = p.read_text(encoding="utf-8")
        if "_Placeholder:" in txt:
            print(f"  {slug}: placeholder scaffold")
            continue

        bridge_matches = re.findall(r"Hands-on in (?:Lesson\s+\d+|Capstone)[^\n]*?\(Task\s+(\d+)[^)]*\)", txt, re.I)
        if not bridge_matches:
            advisories.append(f"{slug}: missing 'Hands-on in Lesson M (Task N)' Capstone bridge")
        else:
            for t_str in bridge_matches:
                t_num = int(t_str)
                if t_num != expected_num:
                    advisories.append(f"{slug}: references Capstone Task {t_num} (expected Task {expected_num})")

        ref_nums = sorted({int(m) for m in re.findall(r"\bLesson\s+(\d+)\b", txt)})
        invalid_refs = [n for n in ref_nums if n < 1 or n > max(total_modules, len(lessons) + 1)]
        if invalid_refs:
            issues.append(f"{slug}: references nonexistent lesson number(s) {invalid_refs}")
        print(f"  {slug}: capstone_tasks={bridge_matches or ['NONE']}, cites_lessons={ref_nums}")

    print("\n=== 2. PRACTICAL CODE CLEANING-IDIOM CONSISTENCY ===")
    for p in lessons:
        slug = p.parent.name
        txt = p.read_text(encoding="utf-8")
        if "## Practical / Code Implementation" not in txt:
            continue
        prac = txt.split("## Practical / Code Implementation", 1)[1]
        prac = re.split(r"\n##\s+", prac)[0]
        py_blocks = re.findall(r"```python\n(.*?)```", prac, re.S)
        if not py_blocks:
            continue
        imp = py_blocks[-1]
        table_wide_na = bool(re.search(r"na_values\s*=\s*\[", imp))
        col_safe_na = bool(re.search(r"na_values\s*=\s*\{", imp))
        if table_wide_na:
            advisories.append(
                f"{slug}: improved snippet uses table-wide list `na_values=[...]` – prefer column-safe dict `na_values={{'col': [...]}}`"
            )
        flags = {
            "dedup": "drop_duplicates" in imp,
            "col_na_dict": col_safe_na,
            "seeded": ("default_rng" in imp) or ("random_state" in imp) or ("seed" in imp.lower()),
        }
        print(f"  {slug}: improved_block_idioms={flags}")

    print("\n=== 3. VISUAL CALM (BACKTICK DIET, ACRONYM COUNT & DATE LITERALS) ===")
    backtick_num_re = re.compile(r"`([+-]?\d+(?:\.\d+)?%?)`")
    for p in lessons:
        slug = p.parent.name
        prose = strip_code_fences(p.read_text(encoding="utf-8"))
        non_table_lines = [ln for ln in prose.splitlines() if not ln.strip().startswith("|")]
        non_table_prose = "\n".join(non_table_lines)

        bad_bt = backtick_num_re.findall(non_table_prose)
        if bad_bt:
            advisories.append(f"{slug}: {len(bad_bt)} bare number/percentage literal(s) wrapped in backticks (sample: {bad_bt[:5]})")

        cleaned_for_acronyms = ALL_CAPS_SHOUT_RE.sub(" ", RECORD_ID_RE.sub(" ", prose))
        tokens = re.findall(r"\b[A-Z]{2,8}\b", cleaned_for_acronyms)
        acronyms = Counter(
            t for t in tokens
            if t not in COMMON_ACRONYMS and (not id_prefixes or not t.startswith(id_prefixes))
        )
        single_use = sorted(k for k, v in acronyms.items() if v == 1)
        recurring = sorted(k for k, v in acronyms.items() if v >= 3)
        years = sorted(set(YEAR_RE.findall(prose)))
        print(
            f"  {slug}: recurring_acronyms({len(recurring)})={recurring[:8]}, "
            f"single_use_acronyms={len(single_use)}, years={years}"
        )

    canonical_rel = str(manifest.get("canonical_data_dir", "data/raw")).strip().strip("/")
    if args.data_dir:
        ext_d = Path(args.data_dir).resolve()
        raw_dir = (ext_d / "raw") if (ext_d / "raw").is_dir() else ext_d
    else:
        raw_dir = root / canonical_rel
    if raw_dir.exists():
        for jf in sorted(raw_dir.glob("*.json")):
            jtxt = jf.read_text(encoding="utf-8")
            jyears = sorted(set(YEAR_RE.findall(jtxt)))
            print(f"  [{canonical_rel}/{jf.name}] years={jyears}")

    print("\n=== SEAM SCANNER SUMMARY ===")
    for a in advisories:
        print(f"  [ADVISORY] {a}")
    for e in issues:
        print(f"  [ISSUE]    {e}")
    if issues and args.strict:
        sys.exit(1)
    print("CROSS-LESSON SEAM SCAN COMPLETE.")


if __name__ == "__main__":
    main()
