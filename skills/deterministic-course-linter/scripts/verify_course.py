#!/usr/bin/env python3
"""Config-driven, cross-platform deterministic course verifier and live snippet runner.

Reads optional configuration from <repo-root>/course_manifest.json and falls back to
sensible Golden Master defaults when no manifest is present.
"""

from __future__ import annotations

import argparse
import ast
import io
import json
import logging
import os
import re
import shutil
import struct
import sys
import tempfile
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any


def read_png_width(png_path: Path) -> int:
    with png_path.open("rb") as fh:
        hdr = fh.read(24)
    if len(hdr) < 24 or hdr[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{png_path} is not a valid PNG")
    width, _ = struct.unpack(">II", hdr[16:24])
    return width


def is_capstone_dir(dir_name: str, manifest: dict[str, Any]) -> bool:
    if "capstone_module_prefix" in manifest and str(manifest["capstone_module_prefix"]).strip():
        return dir_name.startswith(str(manifest["capstone_module_prefix"]).strip())
    return "capstone" in dir_name.lower()


def analyze_ast_budget(code: str) -> tuple[int, int, list[str]]:
    """Return (executable_ast_statements, non_blank_docstring_lines, banned_construct_names)."""
    tree = ast.parse(code)
    src_lines = code.splitlines()
    doc_lines = 0
    banned_constructs: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Lambda):
            banned_constructs.append("lambda")
        elif isinstance(node, ast.NamedExpr):
            banned_constructs.append("walrus (:=)")
        elif isinstance(node, ast.IfExp):
            banned_constructs.append("inline ternary (x if c else y)")

    def walk_stmts(stmts: list[ast.stmt]) -> int:
        nonlocal doc_lines
        total = 0
        for node in stmts:
            if (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                if node.lineno and node.end_lineno:
                    doc_lines += sum(1 for ln in src_lines[node.lineno - 1 : node.end_lineno] if ln.strip())
                continue
            total += 1
            for attr in ("body", "orelse", "finalbody"):
                sub = getattr(node, attr, None)
                if isinstance(sub, list) and sub:
                    total += walk_stmts(sub)
            for handler in getattr(node, "handlers", []):
                total += walk_stmts(handler.body)
        return total

    return walk_stmts(tree.body), doc_lines, sorted(set(banned_constructs))


def build_token_pattern(token: str, plural: bool = False) -> str:
    esc = re.escape(token) + ("s?" if plural else "")
    prefix = r"(?<!\w)" if (token and (token[0].isalnum() or token[0] == "_")) else ""
    suffix = r"(?!\w)" if (plural or (token and (token[-1].isalnum() or token[-1] == "_"))) else ""
    return prefix + esc + suffix


def load_manifest(root: Path, manifest_override: str | None = None) -> tuple[dict[str, Any], bool]:
    m_path = Path(manifest_override).resolve() if manifest_override else (root / "course_manifest.json")
    if m_path.exists():
        return json.loads(m_path.read_text(encoding="utf-8")), True
    return {}, False


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic course linter and live Practical snippet verifier.")
    parser.add_argument("--repo-root", default=".", help="Path to course repository root.")
    parser.add_argument("--data-dir", default=None, help="Optional external data directory (e.g. ../practice/data or ../practice/data/raw).")
    parser.add_argument("--capstone-dir", default=None, help="Optional external Capstone directory containing README.md / *.ipynb.")
    parser.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    parser.add_argument("--skip-exec", action="store_true", help="Skip live execution of Practical Python snippets.")
    parser.add_argument("--allow-placeholders", action="store_true", help="Allow '_Placeholder:' blocks in unfinished scaffolds.")
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    manifest, has_manifest = load_manifest(root, args.manifest)

    fig_width_expected = int(manifest.get("figure_width_px", 2992))
    min_figs = int(manifest.get("min_figures_per_lesson", 3))
    max_figs = int(manifest.get("max_figures_per_lesson", 6))
    quiz_q_expected = int(manifest.get("quiz_questions_per_lesson", 7))
    spread_warn = int(manifest.get("quiz_max_option_spread_warn", 8))
    spread_err = int(manifest.get("quiz_max_option_spread_error", 12))

    required_h3 = manifest.get(
        "required_h3_in_summary",
        [
            "### Summary Checklist",
            "### Scope Boundary",
            "### Further Reading & Official Docs",
            "### Where to Go Deeper",
            "### Knowledge Check",
        ],
    )
    forbidden_headings = manifest.get("forbidden_headings", ["### Mini-Exercise"])

    cb = manifest.get("code_budget", {})
    expected_py_blocks = int(cb.get("expected_python_blocks_in_practical", 2))
    default_poor_cap = int(cb.get("poor_max_ast_statements", 14 if has_manifest else 16))
    default_imp_cap = int(cb.get("improved_max_ast_statements", 16 if has_manifest else 20))
    default_phys_cap = int(cb.get("max_physical_lines", 24 if has_manifest else 28))
    max_line_w = int(cb.get("max_line_width", 100))
    lesson_overrides: dict[str, dict[str, int]] = cb.get("lesson_overrides", {})

    all_module_readmes = sorted((root / "modules").glob("*/README.md"))
    lessons = [p for p in all_module_readmes if not is_capstone_dir(p.parent.name, manifest)]
    capstone_readmes = [p for p in all_module_readmes if is_capstone_dir(p.parent.name, manifest)]
    if args.capstone_dir:
        ext_cap = Path(args.capstone_dir).resolve()
        if (ext_cap / "README.md").is_file():
            capstone_readmes.append(ext_cap / "README.md")
        elif ext_cap.is_file() and ext_cap.name == "README.md":
            capstone_readmes.append(ext_cap)
    if not lessons:
        raise SystemExit(f"No reading lessons found under {root / 'modules'}")

    index_focus: dict[str, str] = {}
    root_readme = root / "README.md"
    if root_readme.exists():
        for m in re.finditer(
            r"\|\s*\d+\s*\|\s*\[([^\]]+)\]\(((?:\./)?modules/[^)]+)\)\s*\|\s*([^|]+?)\s*\|",
            root_readme.read_text(encoding="utf-8"),
        ):
            _, rel_link, focus = m.groups()
            norm_link = rel_link.strip().removeprefix("./")
            index_focus[norm_link] = focus.strip()

    errors: list[str] = []
    warnings: list[str] = []

    print(f"=== 1. STRUCTURE, FRONTMATTER & FIGURES ({len(lessons)} READING LESSONS) ===")
    total_figs = 0
    for p in lessons:
        rel = str(p.relative_to(root)).replace("\\", "/")
        slug = p.parent.name
        txt = p.read_text(encoding="utf-8")
        lines = txt.splitlines()
        is_placeholder = "_Placeholder:" in txt

        if is_placeholder and not args.allow_placeholders:
            errors.append(f"{rel}: contains unfinished '_Placeholder:' marker")

        fm_match = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
        body_start_idx = 0
        if not fm_match:
            errors.append(f"{rel}: missing YAML frontmatter")
        else:
            body_start_idx = fm_match.group(0).count("\n")
            fm = fm_match.group(1)
            for key in ("title:", "estimated_duration:", "prerequisites:", "domain_focus:"):
                if key not in fm:
                    errors.append(f"{rel}: missing '{key}' in YAML frontmatter")
            df_m = re.search(r"^domain_focus:\s*(.+)$", fm, re.M)
            if df_m and rel in index_focus:
                df_val = df_m.group(1).strip().strip('"').strip("'")
                if df_val != index_focus[rel]:
                    errors.append(f"{rel}: domain_focus '{df_val}' != README.md index '{index_focus[rel]}'")

        in_fence = False
        h1_count = 0
        prev_lvl = 0
        h2_titles: list[str] = []
        non_fence_headings: list[str] = []
        summary_h3s: list[str] = []
        in_summary = False
        for ln in lines[body_start_idx:]:
            if ln.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            hm = re.match(r"^(#{1,6})\s+(.+)$", ln)
            if hm:
                lvl = len(hm.group(1))
                full_h = f"{hm.group(1)} {hm.group(2).strip()}"
                non_fence_headings.append(full_h)
                if lvl == 1:
                    h1_count += 1
                if prev_lvl and lvl > prev_lvl + 1:
                    errors.append(f"{rel}: skipped heading level H{prev_lvl} -> H{lvl} at '{ln}'")
                prev_lvl = lvl
                if lvl == 2:
                    h2_titles.append(hm.group(2).strip())
                    in_summary = hm.group(2).strip() == "Summary & Exercises"
                elif lvl == 3 and in_summary:
                    summary_h3s.append(full_h)

        if h1_count != 1:
            errors.append(f"{rel}: expected exactly 1 H1, found {h1_count}")

        valid_5 = [
            "Learning Objectives",
            "Prerequisites",
            "Theoretical Foundations",
            "Practical / Code Implementation",
            "Summary & Exercises",
        ]
        is_valid_6 = (
            len(h2_titles) == 6
            and h2_titles[:4] == valid_5[:4]
            and bool(re.match(r"^Real-World.*Case Study$", h2_titles[4]))
            and h2_titles[5] == "Summary & Exercises"
        )
        if h2_titles != valid_5 and not is_valid_6:
            errors.append(f"{rel}: unexpected H2 blueprint sequence {h2_titles}")

        last_pos = -1
        for req_h3 in required_h3:
            if req_h3 not in summary_h3s:
                errors.append(f"{rel}: missing required Summary subsection '{req_h3}'")
            else:
                pos = summary_h3s.index(req_h3)
                if pos < last_pos:
                    errors.append(f"{rel}: Summary subsection '{req_h3}' out of order ({summary_h3s})")
                last_pos = pos

        for bad_h in forbidden_headings:
            if any(h.startswith(bad_h) for h in non_fence_headings):
                errors.append(f"{rel}: contains forbidden heading '{bad_h}'")

        if "## Theoretical Foundations" in txt and "## Practical / Code Implementation" in txt:
            tf_sec = txt.split("## Theoretical Foundations", 1)[1].split("## Practical / Code Implementation", 1)[0]
            if "```text" in tf_sec:
                warnings.append(f"{rel}: contains ```text block in Theoretical Foundations (ensure formulas use KaTeX $$...$$)")

        fig_dir = p.parent / "figures"
        ref_figs: set[str] = set()
        in_fence = False
        for idx, ln in enumerate(lines):
            if ln.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            im = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", ln.strip())
            if not im:
                continue
            total_figs += 1
            fig_rel = im.group(2)
            ref_figs.add(Path(fig_rel).name)
            fp = p.parent / fig_rel
            if not fp.exists():
                errors.append(f"{rel}:{idx + 1}: missing referenced figure '{fig_rel}'")
            elif fp.suffix.lower() == ".png":
                w = read_png_width(fp)
                if w != fig_width_expected:
                    errors.append(f"{rel}:{idx + 1}: '{fig_rel}' width {w} px != {fig_width_expected} px")
            j = idx + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j >= len(lines) or not lines[j].strip().startswith("**"):
                errors.append(f"{rel}:{idx + 1}: figure '{fig_rel}' not followed immediately by bold '**How to...**' caption")

        if not is_placeholder and not (min_figs <= len(ref_figs) <= max_figs):
            warnings.append(f"{rel}: figure count {len(ref_figs)} outside recommended {min_figs}..{max_figs}")
        if fig_dir.exists():
            orphans = sorted({f.name for f in fig_dir.glob("*.png")} - ref_figs)
            if orphans:
                errors.append(f"{rel}: orphan PNGs in figures/: {orphans}")

        words = len(re.findall(r"\b\w+\b", txt))
        print(f"  {slug}: {words} words, {len(ref_figs)} figures")

    print(f"\n=== 2. QUIZ AUDIT (EXPECTED {quiz_q_expected} QUESTIONS/LESSON) ===")
    for p in lessons:
        slug = p.parent.name
        txt = p.read_text(encoding="utf-8")
        if "_Placeholder:" in txt and args.allow_placeholders:
            print(f"  {slug}: placeholder scaffold skipped")
            continue
        if "### Knowledge Check" not in txt:
            continue
        kc = txt.split("### Knowledge Check", 1)[1]
        q_blocks = re.split(r"\n\*\*(\d+)\.\s+", "\n" + kc.strip())[1:]
        qs = [(q_blocks[k], q_blocks[k + 1]) for k in range(0, len(q_blocks), 2)]
        if len(qs) != quiz_q_expected:
            errors.append(f"{slug}: expected {quiz_q_expected} quiz questions, found {len(qs)}")
            continue

        ans_keys: list[str] = []
        spreads: list[int] = []
        strictly_longest_correct = 0
        for qnum, qbody in qs:
            opts = re.findall(r"^- ([A-D])\.\s+(.+)$", qbody, re.M)
            if [letter for letter, _ in opts] != ["A", "B", "C", "D"]:
                errors.append(f"{slug} Q{qnum}: expected exact options A, B, C, D in order, found {[l for l, _ in opts]}")
                continue
            opt_map = {letter: otxt.strip() for letter, otxt in opts}
            lens = [len(opt_map[k]) for k in "ABCD" if k in opt_map]
            sp = max(lens) - min(lens)
            spreads.append(sp)
            if sp > spread_err:
                errors.append(f"{slug} Q{qnum}: option length spread {sp} exceeds hard cap {spread_err} ({lens})")
            elif sp > spread_warn:
                warnings.append(f"{slug} Q{qnum}: option length spread {sp} > target {spread_warn} ({lens})")
            for letter, otxt in opts:
                stripped = re.sub(r"`[^`]*`", "", otxt)
                if "**" in stripped or "*" in stripped:
                    errors.append(f"{slug} Q{qnum}{letter}: formatting tell (* or **) inside option")
            am = re.search(r"^>\s*\*\*Answer:\s*([A-D])\.\*\*", qbody, re.M)
            if not am:
                errors.append(f"{slug} Q{qnum}: missing '> **Answer: X.**'")
            else:
                correct_k = am.group(1)
                ans_keys.append(correct_k)
                if correct_k in opt_map:
                    c_len = len(opt_map[correct_k])
                    other_max = max(len(v) for k, v in opt_map.items() if k != correct_k)
                    if c_len > other_max:
                        strictly_longest_correct += 1
                    has_bt = {k: ("`" in v) for k, v in opt_map.items()}
                    if has_bt[correct_k] and not any(has_bt[k] for k in opt_map if k != correct_k):
                        warnings.append(f"{slug} Q{qnum}: lone-backtick tell (only correct option {correct_k} contains backticks)")

        counts = Counter(ans_keys)
        max_per_letter = max(2, (quiz_q_expected + 3) // 4)
        for k in "ABCD":
            if quiz_q_expected >= 4 and counts[k] == 0:
                errors.append(f"{slug}: answer letter '{k}' never used ({dict(counts)})")
            elif counts[k] > max_per_letter:
                errors.append(f"{slug}: answer letter '{k}' overused ({dict(counts)})")
        for i in range(len(ans_keys) - 2):
            if ans_keys[i] == ans_keys[i + 1] == ans_keys[i + 2]:
                errors.append(f"{slug}: 3+ identical consecutive answer keys at Q{i + 1}..Q{i + 3} ({ans_keys})")
                break
        if quiz_q_expected >= 5 and strictly_longest_correct >= quiz_q_expected - 2:
            warnings.append(f"{slug}: correct option is strictly longest in {strictly_longest_correct}/{quiz_q_expected} questions")
        print(f"  {slug}: keys={','.join(ans_keys)} ({dict(counts)}), max_spread={max(spreads, default=0)}")

    print("\n=== 3. PRACTICAL MICRO-CODE BUDGET & LIVE EXECUTION ===")
    for p in lessons:
        slug = p.parent.name
        txt = p.read_text(encoding="utf-8")
        if "_Placeholder:" in txt and args.allow_placeholders:
            print(f"  {slug}: placeholder scaffold skipped")
            continue
        if "## Practical / Code Implementation" not in txt:
            continue
        prac = txt.split("## Practical / Code Implementation", 1)[1]
        prac = re.split(r"\n##\s+", prac)[0]
        py_blocks = re.findall(r"```python\n(.*?)```", prac, re.S)
        txt_blocks = re.findall(r"```text\n(.*?)```", prac, re.S)
        if len(py_blocks) != expected_py_blocks:
            errors.append(f"{slug}: expected {expected_py_blocks} python blocks in Practical, found {len(py_blocks)}")
            continue
        if len(txt_blocks) != len(py_blocks):
            errors.append(
                f"{slug}: expected {len(py_blocks)} ```text output blocks matching python blocks in Practical, found {len(txt_blocks)}"
            )

        ov = lesson_overrides.get(slug, {})
        poor_cap = int(ov.get("poor_max_ast_statements", default_poor_cap))
        imp_cap = int(ov.get("improved_max_ast_statements", default_imp_cap))
        phys_cap = int(ov.get("max_physical_lines", default_phys_cap))

        stmts_pair = []
        phys_pair = []
        max_w = 0
        for idx, block in enumerate(py_blocks):
            blines = block.splitlines()
            phys_pair.append(len(blines))
            max_w = max(max_w, max((len(ln) for ln in blines), default=0))
            try:
                sc, doc_ln, banned_ast = analyze_ast_budget(block)
            except SyntaxError as exc:
                errors.append(f"{slug} block {idx + 1}: Python SyntaxError: {exc}")
                sc, doc_ln, banned_ast = 0, 0, []
            stmts_pair.append(sc)

            if banned_ast:
                errors.append(f"{slug} block {idx + 1}: contains disallowed beginner-hostile syntax: {banned_ast}")

            cap_s = poor_cap if idx == 0 else imp_cap
            eff_phys_cap = phys_cap + min(doc_ln, 10)
            if sc > cap_s:
                errors.append(f"{slug} block {idx + 1}: {sc} AST statements exceeds limit {cap_s}")
            if len(blines) > eff_phys_cap:
                errors.append(f"{slug} block {idx + 1}: {len(blines)} physical lines exceeds limit {eff_phys_cap}")
            for lno, ln in enumerate(blines, 1):
                if len(ln) > max_line_w:
                    errors.append(f"{slug} block {idx + 1} line {lno}: length {len(ln)} exceeds {max_line_w} chars")

        if not args.skip_exec:
            with tempfile.TemporaryDirectory() as tmpd:
                tmp_path = Path(tmpd)
                canonical_rel = str(manifest.get("canonical_data_dir", "data/raw")).strip().strip("/")
                top_data_seg = canonical_rel.split("/")[0] if canonical_rel else "data"
                if args.data_dir:
                    ext_data = Path(args.data_dir).resolve()
                    if ext_data.name == "raw" and canonical_rel.endswith("/raw"):
                        mount_src = ext_data.parent
                    else:
                        mount_src = ext_data
                    if mount_src.exists():
                        dest_mount = tmp_path / top_data_seg if mount_src.name != "raw" else (tmp_path / canonical_rel)
                        dest_mount.parent.mkdir(parents=True, exist_ok=True)
                        try:
                            os.symlink(mount_src, dest_mount, target_is_directory=True)
                        except OSError:
                            shutil.copytree(mount_src, dest_mount)
                else:
                    data_dir = root / top_data_seg
                    if data_dir.exists():
                        try:
                            os.symlink(data_dir, tmp_path / top_data_seg, target_is_directory=True)
                        except OSError:
                            shutil.copytree(data_dir, tmp_path / top_data_seg)
                old_cwd = os.getcwd()
                os.chdir(tmp_path)
                outputs: list[str] = []
                try:
                    for idx, block in enumerate(py_blocks):
                        ns = {"__name__": "__main__"}
                        root_logger = logging.getLogger()
                        for h in list(root_logger.handlers):
                            root_logger.removeHandler(h)
                        buf = io.StringIO()
                        with redirect_stdout(buf), redirect_stderr(buf):
                            exec(compile(block, f"{slug}_block_{idx + 1}.py", "exec"), ns)
                        outputs.append(buf.getvalue().strip())
                except Exception as exc:
                    errors.append(f"{slug}: live Practical execution failed: {exc}")
                finally:
                    os.chdir(old_cwd)

                if len(outputs) == len(py_blocks) and len(txt_blocks) == len(py_blocks):
                    for idx in range(len(py_blocks)):
                        exp = txt_blocks[idx].strip()
                        got = outputs[idx].strip()
                        if exp != got:
                            errors.append(
                                f"{slug} block {idx + 1} output mismatch!\n  Expected: {exp!r}\n  Actual:   {got!r}"
                            )
        print(f"  {slug}: ast_stmts={stmts_pair}, phys_lines={phys_pair}, max_width={max_w}")

    if capstone_readmes:
        print("\n=== 4. CAPSTONE MODULE & NOTEBOOK HYGIENE ===")
        for cp in capstone_readmes:
            try:
                crel = str(cp.relative_to(root)).replace("\\", "/")
            except ValueError:
                crel = str(cp)
            ctxt = cp.read_text(encoding="utf-8")
            if not re.match(r"^---\n(.*?)\n---\n", ctxt, re.S):
                errors.append(f"{crel}: missing YAML frontmatter")
            ipynbs = sorted(cp.parent.glob("*.ipynb"))
            for nb_path in ipynbs:
                try:
                    nbrel = str(nb_path.relative_to(root)).replace("\\", "/")
                except ValueError:
                    nbrel = str(nb_path)
                try:
                    nb = json.loads(nb_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    errors.append(f"{nbrel}: invalid JSON notebook: {exc}")
                    continue
                if nb.get("nbformat") != 4:
                    errors.append(f"{nbrel}: expected nbformat 4, got {nb.get('nbformat')}")
                dirty_cells = 0
                assert_cells = 0
                for cell in nb.get("cells", []):
                    if cell.get("cell_type") == "code":
                        if cell.get("outputs") or cell.get("execution_count") is not None:
                            dirty_cells += 1
                        src = "".join(cell.get("source", []))
                        if "assert " in src:
                            assert_cells += 1
                if dirty_cells:
                    errors.append(f"{nbrel}: {dirty_cells} code cell(s) have unstripped outputs or execution_count")
                if assert_cells == 0:
                    warnings.append(f"{nbrel}: contains 0 coaching `assert` cells")
                print(f"  {nbrel}: nbformat=4, dirty_cells={dirty_cells}, assert_cells={assert_cells}")
            if not ipynbs:
                print(f"  {cp.parent.name}: README frontmatter OK (no .ipynb built yet)")

    banned_tokens: list[str] = manifest.get("banned_tokens", [])
    disallowed_rules: list[dict[str, Any]] = manifest.get("disallowed_word_rules", [])
    if banned_tokens or disallowed_rules:
        print("\n=== 5. BANNED TOKENS & SCOPED WORD RULES ===")
        scan_targets = (
            list(lessons)
            + list(capstone_readmes)
            + [nb for cp in capstone_readmes for nb in cp.parent.glob("*.ipynb")]
            + [p for p in (root / "STYLE_GUIDE.md", root / "COURSE_VISION.md", root / "README.md", root / "01_course_plan.md") if p.exists()]
            + sorted((root / "scripts").glob("*.py"))
        )
        if banned_tokens:
            ban_re = re.compile("|".join(build_token_pattern(t) for t in banned_tokens), re.I)
            for f in scan_targets:
                for lno, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    m = ban_re.search(ln)
                    if m:
                        try:
                            frel = f.relative_to(root)
                        except ValueError:
                            frel = f
                        errors.append(f"{frel}:{lno}: contains banned token '{m.group(0)}'")

        for rule in disallowed_rules:
            tok = str(rule.get("token", "")).strip()
            if not tok:
                continue
            case_sens = bool(rule.get("case_sensitive", False))
            pat = build_token_pattern(tok, plural=bool(rule.get("match_plural", False)))
            flags = 0 if case_sens else re.I
            rule_re = re.compile(pat, flags)
            allowed_mods = tuple(rule.get("allowed_modules", []))
            allowed_subs = list(rule.get("allowed_substrings", []))
            rule_targets = list(lessons) + list(capstone_readmes) + [nb for cp in capstone_readmes for nb in cp.parent.glob("*.ipynb")]
            for p in rule_targets:
                mod_name = p.parent.name
                for lno, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                    if rule_re.search(ln):
                        in_allowed_mod = bool(allowed_mods) and mod_name.startswith(allowed_mods)
                        if case_sens:
                            has_allowed_sub = any(sub in ln for sub in allowed_subs)
                        else:
                            ln_low = ln.lower()
                            has_allowed_sub = any(sub.lower() in ln_low for sub in allowed_subs)
                        if in_allowed_mod and (not allowed_subs or has_allowed_sub):
                            continue
                        if not allowed_mods and has_allowed_sub:
                            continue
                        try:
                            prel = p.relative_to(root)
                        except ValueError:
                            prel = p
                        errors.append(f"{prel}:{lno}: disallowed word '{tok}' -> {ln.strip()[:90]}")

    print("\n=== VERIFICATION SUMMARY ===")
    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        for e in errors:
            print(f"  [ERR]  {e}")
        sys.exit(1)
    print("ALL DETERMINISTIC COURSE CHECKS PASSED WITH ZERO ERRORS!")


if __name__ == "__main__":
    main()
