#!/usr/bin/env python3
"""Cross-platform zero-dependency PNG dimension, orphan-figure, and bold-caption verifier."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path


def read_png_dimensions(png_path: Path) -> tuple[int, int]:
    with png_path.open("rb") as fh:
        hdr = fh.read(24)
    if len(hdr) < 24 or hdr[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{png_path} is not a valid PNG file")
    return struct.unpack(">II", hdr[16:24])


def is_capstone_dir(dir_name: str, manifest: dict) -> bool:
    if "capstone_module_prefix" in manifest and str(manifest["capstone_module_prefix"]).strip():
        return dir_name.startswith(str(manifest["capstone_module_prefix"]).strip())
    return "capstone" in dir_name.lower()


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify lesson PNG widths, orphan PNGs, and bold 'How to read' captions.")
    parser.add_argument("--repo-root", default=".", help="Path to course repository root.")
    parser.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    parser.add_argument("--expected-width", type=int, default=None, help="Expected PNG width in pixels (default: 2992 or course_manifest.json).")
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    manifest_path = Path(args.manifest).resolve() if args.manifest else (root / "course_manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    expected_w = args.expected_width or int(manifest.get("figure_width_px", 2992))
    min_figs = int(manifest.get("min_figures_per_lesson", 3))
    max_figs = int(manifest.get("max_figures_per_lesson", 6))

    lessons = sorted(
        p for p in (root / "modules").glob("*/README.md")
        if not is_capstone_dir(p.parent.name, manifest)
    )
    if not lessons:
        raise SystemExit(f"No reading lessons found under {root / 'modules'}")

    errors: list[str] = []
    warnings: list[str] = []
    total_figs = 0

    for readme in lessons:
        rel = str(readme.relative_to(root))
        lines = readme.read_text(encoding="utf-8").splitlines()
        fig_dir = readme.parent / "figures"
        referenced: set[str] = set()

        in_fence = False
        for idx, line in enumerate(lines):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line.strip())
            if not m:
                continue
            total_figs += 1
            fig_rel = m.group(2)
            referenced.add(Path(fig_rel).name)
            fig_path = readme.parent / fig_rel
            if not fig_path.exists():
                errors.append(f"{rel}:{idx + 1}: missing referenced figure '{fig_rel}'")
                continue
            if fig_path.suffix.lower() == ".png":
                w, _ = read_png_dimensions(fig_path)
                if w != expected_w:
                    errors.append(f"{rel}:{idx + 1}: '{fig_rel}' width is {w} px (expected {expected_w} px)")

            j = idx + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j >= len(lines) or not lines[j].strip().startswith("**"):
                errors.append(f"{rel}:{idx + 1}: figure '{fig_rel}' is not followed immediately by a bold '**How to...**' caption")

        if "_Placeholder:" not in "\n".join(lines):
            if not (min_figs <= len(referenced) <= max_figs):
                warnings.append(f"{rel}: has {len(referenced)} figures (recommended range {min_figs}..{max_figs})")

        if fig_dir.exists():
            actual_pngs = {p.name for p in fig_dir.glob("*.png")}
            orphans = sorted(actual_pngs - referenced)
            if orphans:
                errors.append(f"{rel}: orphan PNG files in figures/: {orphans}")

        print(f"  {readme.parent.name}: {len(referenced)} figures verified ({expected_w} px)")

    print(f"Total verified figures across {len(lessons)} reading lessons: {total_figs}")
    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        for e in errors:
            print(f"  [ERR]  {e}")
        sys.exit(1)
    print("ALL FIGURE CHECKS PASSED!")


if __name__ == "__main__":
    main()
