"""Unified CLI for Course Kit: scaffolding, multi-agent installation, and deterministic QA.

Works standalone with zero third-party dependencies (standard-library Python 3.9+)
and installs skills, subagents, and editorial rules natively across:
  - Claude Code (.claude/skills, .claude/agents, CLAUDE.md)
  - OpenAI Codex / Gemini CLI / Universal Agent Skills (.agents/skills, AGENTS.md)
  - Cursor (.cursor/rules/course-kit.mdc, .agents/skills, AGENTS.md)
  - GitHub Copilot (.github/copilot-instructions.md, .github/agents, .agents/skills)
  - Antigravity (.agents/plugins/course-kit or ~/.gemini/config/plugins/course-kit)
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from course_kit import __version__

HARNESS_CHOICES = ("all", "claude", "codex", "cursor", "copilot", "antigravity")


def resolve_kit_root() -> Path:
    """Locate bundled skills/agents/rules in either a git checkout or an installed wheel."""
    pkg_dir = Path(__file__).resolve().parent
    bundled = pkg_dir / "_bundled"
    if (bundled / "skills").is_dir():
        return bundled
    repo_root = pkg_dir.parent.parent
    if (repo_root / "skills").is_dir():
        return repo_root
    raise RuntimeError(f"Could not locate Course Kit skills directory near {pkg_dir}")


def parse_agent_markdown(md_path: Path) -> tuple[dict[str, str], str]:
    """Extract YAML frontmatter fields and body from an agent definition file."""
    txt = md_path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", txt, re.S)
    if not m:
        return {"name": md_path.stem, "description": ""}, txt
    fm_raw, body = m.group(1), m.group(2).lstrip("\n")
    meta: dict[str, str] = {"name": md_path.stem, "description": "", "tools": ""}
    name_m = re.search(r"^name:\s*(.+)$", fm_raw, re.M)
    if name_m:
        meta["name"] = name_m.group(1).strip()
    tools_m = re.search(r"^tools:\s*\[([^\]]*)\]", fm_raw, re.M)
    if tools_m:
        meta["tools"] = tools_m.group(1).strip()
    desc_m = re.search(r"^description:\s*>-\n((?:  .+\n?)+)", fm_raw, re.M)
    if desc_m:
        meta["description"] = " ".join(ln.strip() for ln in desc_m.group(1).splitlines())
    else:
        desc_inline = re.search(r"^description:\s*(.+)$", fm_raw, re.M)
        if desc_inline:
            meta["description"] = desc_inline.group(1).strip().strip('"').strip("'")
    return meta, body


def copy_clean_tree(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", ".git", ".venv", "*.egg-info"),
    )


def write_rules_file(dest: Path, rules_text: str) -> None:
    marker = "<!-- course-kit:rules -->"
    block = f"{marker}\n{rules_text.strip()}\n"
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(block, encoding="utf-8")
        return
    existing = dest.read_text(encoding="utf-8")
    if marker in existing:
        prefix = existing.split(marker, 1)[0].rstrip()
        merged = f"{prefix}\n\n{block}" if prefix else block
        dest.write_text(merged, encoding="utf-8")
    elif "Course Kit – Editorial & Pedagogical Rules" not in existing:
        dest.write_text(existing.rstrip() + "\n\n" + block, encoding="utf-8")


def install_for_target(kit_root: Path, target: str, dest_dir: Path, is_global: bool) -> list[str]:
    installed: list[str] = []
    rules_text = (kit_root / "rules" / "AGENTS.md").read_text(encoding="utf-8")
    skills_src = kit_root / "skills"
    agents_src = kit_root / "agents"
    home = Path.home()

    targets = ("claude", "codex", "cursor", "copilot", "antigravity") if target == "all" else (target,)

    for tgt in targets:
        if tgt == "claude":
            base = (home / ".claude") if is_global else (dest_dir / ".claude")
            for sk in sorted(skills_src.iterdir()):
                if sk.is_dir() and (sk / "SKILL.md").exists():
                    copy_clean_tree(sk, base / "skills" / sk.name)
            (base / "agents").mkdir(parents=True, exist_ok=True)
            for ag in sorted(agents_src.glob("*.md")):
                meta, body = parse_agent_markdown(ag)
                is_readonly = "write_file" not in meta.get("tools", "")
                claude_tools = "Read, Grep, Glob" if is_readonly else "Read, Edit, Write, Bash, Grep, Glob"
                claude_model = "haiku" if meta["name"] == "simulated-learner" else "sonnet"
                claude_md = (
                    f"---\n"
                    f"name: {meta['name']}\n"
                    f"description: {meta['description']}\n"
                    f"tools: {claude_tools}\n"
                    f"model: {claude_model}\n"
                    f"---\n\n"
                    f"{body}"
                )
                (base / "agents" / ag.name).write_text(claude_md, encoding="utf-8")
            claude_rules_dest = (base / "CLAUDE.md") if is_global else (dest_dir / "CLAUDE.md")
            write_rules_file(claude_rules_dest, rules_text)
            installed.append(f"claude -> {base} (+ {claude_rules_dest.name})")

        elif tgt == "codex":
            base = (home / ".agents") if is_global else (dest_dir / ".agents")
            for sk in sorted(skills_src.iterdir()):
                if sk.is_dir() and (sk / "SKILL.md").exists():
                    copy_clean_tree(sk, base / "skills" / sk.name)
            if not is_global:
                write_rules_file(dest_dir / "AGENTS.md", rules_text)
            installed.append(f"codex/universal -> {base / 'skills'}")

        elif tgt == "cursor":
            base = (home / ".cursor") if is_global else (dest_dir / ".cursor")
            (base / "rules").mkdir(parents=True, exist_ok=True)
            mdc = (
                "---\n"
                "description: Course Kit pedagogical, visual, micro-code, and scenario-quiz standards\n"
                "globs: [\"modules/**/*.md\", \"**/*.ipynb\", \"STYLE_GUIDE.md\", \"01_course_plan.md\", \"COURSE_VISION.md\"]\n"
                "alwaysApply: true\n"
                "---\n\n"
                f"{rules_text.strip()}\n"
            )
            (base / "rules" / "course-kit.mdc").write_text(mdc, encoding="utf-8")
            if not is_global:
                for sk in sorted(skills_src.iterdir()):
                    if sk.is_dir() and (sk / "SKILL.md").exists():
                        copy_clean_tree(sk, dest_dir / ".agents" / "skills" / sk.name)
                write_rules_file(dest_dir / "AGENTS.md", rules_text)
            installed.append(f"cursor -> {base / 'rules/course-kit.mdc'}")

        elif tgt == "copilot":
            if is_global:
                installed.append("copilot -> skipped (GitHub Copilot instructions are per-repository under .github/)")
                continue
            gh_dir = dest_dir / ".github"
            write_rules_file(gh_dir / "copilot-instructions.md", rules_text)
            (gh_dir / "agents").mkdir(parents=True, exist_ok=True)
            for ag in sorted(agents_src.glob("*.md")):
                meta, body = parse_agent_markdown(ag)
                is_readonly = "write_file" not in meta.get("tools", "")
                cp_tools = '["read", "search"]' if is_readonly else '["read", "search", "edit", "execute"]'
                cp_md = (
                    f"---\n"
                    f"name: {meta['name']}\n"
                    f"description: {meta['description']}\n"
                    f"tools: {cp_tools}\n"
                    f"---\n\n"
                    f"{body}"
                )
                (gh_dir / "agents" / f"{meta['name']}.agent.md").write_text(cp_md, encoding="utf-8")
            for sk in sorted(skills_src.iterdir()):
                if sk.is_dir() and (sk / "SKILL.md").exists():
                    copy_clean_tree(sk, dest_dir / ".agents" / "skills" / sk.name)
            installed.append(f"copilot -> {gh_dir / 'copilot-instructions.md'} & {gh_dir / 'agents'}")

        elif tgt == "antigravity":
            plug_dest = (
                (home / ".gemini" / "config" / "plugins" / "course-kit")
                if is_global
                else (dest_dir / ".agents" / "plugins" / "course-kit")
            )
            if plug_dest.exists():
                shutil.rmtree(plug_dest)
            plug_dest.mkdir(parents=True, exist_ok=True)
            for item_name in ("agents", "skills", "rules", "assets", "plugin.json"):
                src_item = kit_root / item_name
                if src_item.is_dir():
                    copy_clean_tree(src_item, plug_dest / item_name)
                elif src_item.is_file():
                    shutil.copy2(src_item, plug_dest / item_name)
            installed.append(f"antigravity -> {plug_dest}")

    return installed


def run_script(script_path: Path, extra_args: list[str]) -> int:
    cmd = [sys.executable, str(script_path), *extra_args]
    return subprocess.call(cmd)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="course-kit",
        description="Course Kit – Universal L&D engineering CLI and multi-agent skill toolkit.",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. init
    p_init = sub.add_parser("init", help="Scaffold a new technical course repository.")
    p_init.add_argument("target_dir", help="Directory to create or populate.")
    p_init.add_argument("--title", required=True, help="Human-readable course title.")
    p_init.add_argument("--lessons", type=int, default=10, help="Total modules including Capstone (default: 10).")
    p_init.add_argument("--hours", default="11-14", help="Target study hours range (default: '11-14').")
    p_init.add_argument(
        "--harness",
        choices=HARNESS_CHOICES,
        default="codex",
        help="AI coding harness adapters to install into the scaffolded repo (default: codex).",
    )
    p_init.add_argument("--force", action="store_true", help="Overwrite existing governance files.")

    # 2. install
    p_inst = sub.add_parser("install", help="Install Course Kit skills, subagents, and rules for any AI harness.")
    p_inst.add_argument(
        "--target",
        choices=HARNESS_CHOICES,
        default="all",
        help="Target AI coding harness (claude, codex, cursor, copilot, antigravity, or all).",
    )
    p_inst.add_argument("--dir", default=".", help="Target workspace directory (default: current directory).")
    p_inst.add_argument("--global", dest="is_global", action="store_true", help="Install into user home config.")

    # 3. verify
    p_ver = sub.add_parser("verify", help="Run deterministic AST, figure, quiz, and live-code verification.")
    p_ver.add_argument("--repo-root", default=".", help="Path to course repository root.")
    p_ver.add_argument("--data-dir", default=None, help="Optional external data directory (e.g. ../practice/data).")
    p_ver.add_argument("--capstone-dir", default=None, help="Optional external Capstone directory.")
    p_ver.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    p_ver.add_argument("--skip-exec", action="store_true", help="Skip live execution of Practical Python blocks.")
    p_ver.add_argument("--allow-placeholders", action="store_true", help="Allow '_Placeholder:' markers in drafts.")

    # 4. figures
    p_fig = sub.add_parser("figures", help="Verify lesson PNG widths, zero orphan figures, and bold captions.")
    p_fig.add_argument("--repo-root", default=".", help="Path to course repository root.")
    p_fig.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    p_fig.add_argument("--expected-width", type=int, default=None, help="Expected PNG width in pixels (default: 2992).")

    # 5. seams
    p_seams = sub.add_parser("seams", help="Scan cross-lesson bridges, cleaning idioms, and visual calm.")
    p_seams.add_argument("--repo-root", default=".", help="Path to course repository root.")
    p_seams.add_argument("--data-dir", default=None, help="Optional external data/raw directory.")
    p_seams.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    p_seams.add_argument("--strict", action="store_true", help="Exit non-zero on structural bridge issues.")

    # 6. sim
    p_sim = sub.add_parser("sim", help="Stage-0 cognitive load scanner & anti-cheat learner simulation bundler.")
    sim_sub = p_sim.add_subparsers(dest="sim_cmd", required=True)
    p_sp = sim_sub.add_parser("prepare", help="Emit Stage-0 telemetry and isolated learner simulation bundle.")
    p_sp.add_argument("--repo-root", default=".", help="Path to course repository root.")
    p_sp.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    p_sp.add_argument("--lesson", required=True, help="Lesson number (e.g. 1, 5) or directory slug.")
    p_sp.add_argument("--out-dir", required=True, help="Output directory for isolated learner bundle.")
    p_sp.add_argument("--extra-lexicon", default=None, help="Comma-separated extra domain friction words.")

    p_sg = sim_sub.add_parser("grade-quiz", help="Grade closed-book quiz attempts against SECRET_answer_key.json.")
    p_sg.add_argument("--key", required=True, help="Path to SECRET_answer_key.json.")
    p_sg.add_argument("--attempts", required=True, help="Path to learner quiz attempts JSON.")

    args = parser.parse_args(argv)
    kit_root = resolve_kit_root()

    if args.command == "init":
        script = kit_root / "skills" / "course-architect" / "scripts" / "bootstrap_course.py"
        cmd_args = [
            "--target-dir",
            args.target_dir,
            "--title",
            args.title,
            "--lessons",
            str(args.lessons),
            "--hours",
            args.hours,
        ]
        if args.force:
            cmd_args.append("--force")
        rc = run_script(script, cmd_args)
        if rc != 0:
            raise SystemExit(rc)
        dest = Path(args.target_dir).resolve()
        installed = install_for_target(kit_root, args.harness, dest, is_global=False)
        for line in installed:
            print(f"Installed adapter: {line}")
        return

    if args.command == "install":
        dest = Path(args.dir).resolve()
        if not args.is_global:
            dest.mkdir(parents=True, exist_ok=True)
        installed = install_for_target(kit_root, args.target, dest, is_global=args.is_global)
        for line in installed:
            print(f"Installed adapter: {line}")
        return

    if args.command == "verify":
        script = kit_root / "skills" / "deterministic-course-linter" / "scripts" / "verify_course.py"
        cmd_args = ["--repo-root", args.repo_root]
        if args.data_dir:
            cmd_args.extend(["--data-dir", args.data_dir])
        if args.capstone_dir:
            cmd_args.extend(["--capstone-dir", args.capstone_dir])
        if args.manifest:
            cmd_args.extend(["--manifest", args.manifest])
        if args.skip_exec:
            cmd_args.append("--skip-exec")
        if args.allow_placeholders:
            cmd_args.append("--allow-placeholders")
        raise SystemExit(run_script(script, cmd_args))

    if args.command == "figures":
        script = kit_root / "skills" / "editorial-visuals" / "scripts" / "check_figures.py"
        cmd_args = ["--repo-root", args.repo_root]
        if args.manifest:
            cmd_args.extend(["--manifest", args.manifest])
        if args.expected_width is not None:
            cmd_args.extend(["--expected-width", str(args.expected_width)])
        raise SystemExit(run_script(script, cmd_args))

    if args.command == "seams":
        script = kit_root / "skills" / "course-polish-and-seams" / "scripts" / "scan_cross_lesson_seams.py"
        cmd_args = ["--repo-root", args.repo_root]
        if args.data_dir:
            cmd_args.extend(["--data-dir", args.data_dir])
        if args.manifest:
            cmd_args.extend(["--manifest", args.manifest])
        if args.strict:
            cmd_args.append("--strict")
        raise SystemExit(run_script(script, cmd_args))

    if args.command == "sim":
        script = kit_root / "skills" / "human-cognitive-sim" / "scripts" / "prepare_sim_bundle.py"
        if args.sim_cmd == "prepare":
            cmd_args = [
                "prepare",
                "--repo-root",
                args.repo_root,
                "--lesson",
                args.lesson,
                "--out-dir",
                args.out_dir,
            ]
            if args.manifest:
                cmd_args.extend(["--manifest", args.manifest])
            if args.extra_lexicon:
                cmd_args.extend(["--extra-lexicon", args.extra_lexicon])
            raise SystemExit(run_script(script, cmd_args))
        else:
            cmd_args = ["grade-quiz", "--key", args.key, "--attempts", args.attempts]
            raise SystemExit(run_script(script, cmd_args))
