#!/usr/bin/env python3
"""Generalized Stage-0 Cognitive Load Scanner, Duration Estimator & Anti-Cheat Bundler.

Zero third-party dependencies (standard-library Python 3.9+).
Supports any technical course organized under modules/NN_slug/README.md and merges optional
custom friction words ("friction_lexicon_extra") and record ID prefixes ("id_prefixes")
from <repo-root>/course_manifest.json.
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import re
from pathlib import Path
from typing import Any

# Domain-neutral C1/C2 academic, statistical, ML, data-engineering, security & systems vocabulary
# that creates B1+/B2 reading friction when clustered (>=4) inside a single 250-word screen.
DEFAULT_C1_C2_FRICTION_LEXICON = {
    "adjudicated",
    "amortized",
    "ancova",
    "applicability",
    "asymptotic",
    "attestation",
    "automorphism",
    "backpressure",
    "belabor",
    "bonferroni",
    "byzantine",
    "calibration",
    "cardinality",
    "censoring",
    "collinearity",
    "commutative",
    "concordance",
    "confirmatory",
    "confounder",
    "confounding",
    "conformal",
    "confront",
    "consensus",
    "contravariant",
    "counterfactual",
    "covariate",
    "covariates",
    "cryptographic",
    "deadlock",
    "de-identified",
    "denormalized",
    "dereference",
    "deterministic",
    "disintermediation",
    "eigenvalue",
    "ephemeral",
    "equivocation",
    "estimand",
    "estimands",
    "exfiltration",
    "extrapolate",
    "extrapolation",
    "faithfulness",
    "flatter",
    "gatekeeping",
    "granularity",
    "heterogeneity",
    "heteroscedastic",
    "heuristic",
    "homoscedasticity",
    "hyperparameter",
    "hyperparameters",
    "idempotency",
    "idempotent",
    "imputation",
    "imputed",
    "inferiority",
    "interquartile",
    "invariant",
    "isomorphic",
    "kurtosis",
    "linearizability",
    "longitudinal",
    "martingale",
    "memoization",
    "monomorphic",
    "monotonic",
    "multiplicity",
    "multitenancy",
    "nonrepudiation",
    "observational",
    "operationalize",
    "operationalizing",
    "orthogonality",
    "parameterized",
    "polymorphic",
    "prespecified",
    "proportional",
    "provenance",
    "pseudonymization",
    "pseudonymized",
    "quarantine",
    "quorum",
    "reconciliation",
    "regularization",
    "regularized",
    "reproducibility",
    "sentinel",
    "sentinels",
    "serializability",
    "skewness",
    "stratified",
    "superiority",
    "telemetry",
    "traceability",
    "unconstrained",
    "unpartitioned",
}

COMMON_ACRONYM_ALLOWLIST = {
    "CSV", "SQL", "API", "JSON", "HTML", "CSS", "PDF", "URL", "URI",
    "ID", "IDS", "RAM", "CPU", "GPU", "AI", "ML", "LLM", "PR", "CLI",
    "IDE", "OS", "HTTP", "HTTPS", "SSH", "UTC", "QA", "UI", "UX", "OK",
}

BOLD_META_PREFIXES = (
    "how to read",
    "hands-on",
    "engineering rule",
    "pacing note",
    "bonus",
    "two golden",
    "example",
    "panel ",
    "note",
    "problem",
    "fix",
    "answer:",
)

# Regexes to strip hyphenated record IDs (e.g. TXN-042, INC-008) and >=3-word ALL-CAPS shouting/injection strings
RECORD_ID_RE = re.compile(r"\b[A-Z]{2,6}-\d+\b")
ALL_CAPS_SHOUT_RE = re.compile(r"(?:\b[A-Z]{2,}\b[\s,:;!?.\"'()/-]+){2,}\b[A-Z]{2,}\b")


def resolve_lesson_dir(repo_root: Path, lesson_arg: str) -> Path:
    modules_dir = repo_root / "modules"
    if lesson_arg.isdigit():
        prefix = f"{int(lesson_arg):02d}_"
        matches = sorted(modules_dir.glob(f"{prefix}*"))
    else:
        matches = sorted(modules_dir.glob(f"*{lesson_arg}*"))
    if not matches:
        raise FileNotFoundError(f"Could not find lesson matching '{lesson_arg}' under {modules_dir}")
    return matches[0]


def load_manifest_config(repo_root: Path, extra_csv: str | None, manifest_override: str | None = None) -> tuple[set[str], tuple[str, ...]]:
    lex = set(DEFAULT_C1_C2_FRICTION_LEXICON)
    id_prefixes: list[str] = []
    manifest_path = Path(manifest_override).resolve() if manifest_override else (repo_root / "course_manifest.json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for w in manifest.get("friction_lexicon_extra", []):
            if str(w).strip():
                lex.add(str(w).strip().lower())
        for pref in manifest.get("id_prefixes", []):
            if str(pref).strip():
                id_prefixes.append(str(pref).strip().upper())
    if extra_csv:
        for w in extra_csv.split(","):
            if w.strip():
                lex.add(w.strip().lower())
    return lex, tuple(id_prefixes)


def strip_frontmatter(md_text: str) -> tuple[dict[str, str], str, int]:
    lines = md_text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, md_text, 1
    fm: dict[str, str] = {}
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            body = "\n".join(lines[idx + 1 :])
            return fm, body, idx + 2
        if not lines[idx].startswith((" ", "\t", "-")) and ":" in lines[idx]:
            k, v = lines[idx].split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return {}, md_text, 1


def split_body_and_quiz(body: str, body_start_line: int) -> tuple[str, str, int]:
    marker = "### Knowledge Check"
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(marker):
            return "\n".join(lines[:i]), "\n".join(lines[i:]), body_start_line + i
    return body, "", body_start_line + len(lines)


def parse_quiz(quiz_md: str) -> tuple[str, dict[str, dict[str, str]]]:
    blind_lines: list[str] = []
    answer_key: dict[str, dict[str, str]] = {}
    current_q: str | None = None

    q_header_re = re.compile(r"^\*\*(\d+)\.\s+|^\*\*Question\s+(\d+)\.\*\*|^####\s*Question\s+(\d+)|^(\d+)\.\s+\*\*")
    ans_re = re.compile(r"^>\s*\*\*Answer:\s*([A-D])\.\*\*\s*(.*)$")

    for line in quiz_md.splitlines():
        qm = q_header_re.match(line.strip())
        if qm:
            q_num = next(g for g in qm.groups() if g is not None)
            current_q = f"Q{q_num}"
            blind_lines.append(line)
            continue

        am = ans_re.match(line.strip())
        if am and current_q:
            answer_key[current_q] = {"correct": am.group(1), "rationale": am.group(2).strip()}
            continue

        if line.strip().startswith(">") and current_q and current_q in answer_key:
            answer_key[current_q]["rationale"] += " " + line.strip().lstrip(">").strip()
            continue

        blind_lines.append(line)

    return "\n".join(blind_lines).strip() + "\n", answer_key


def extract_blocks_with_lines(text: str, start_line: int) -> list[dict[str, Any]]:
    lines = text.splitlines()
    blocks: list[dict[str, Any]] = []
    i = 0
    n = len(lines)

    while i < n:
        if not lines[i].strip():
            i += 1
            continue
        b_start = i
        line = lines[i]
        if line.strip().startswith("```"):
            b_type = "code"
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                i += 1
            if i < n:
                i += 1
        elif line.strip().startswith("|"):
            b_type = "table"
            while i < n and lines[i].strip().startswith("|"):
                i += 1
        elif line.strip().startswith("!["):
            b_type = "figure"
            i += 1
        elif line.strip().startswith("#"):
            b_type = "heading"
            i += 1
        elif line.strip().startswith(">"):
            b_type = "callout"
            while i < n and lines[i].strip().startswith(">"):
                i += 1
        else:
            b_type = "prose"
            while i < n and lines[i].strip() and not lines[i].strip().startswith(("```", "|", "![", "#")):
                i += 1

        raw = "\n".join(lines[b_start:i])
        words = len(re.findall(r"\b\w+\b", raw))
        blocks.append(
            {
                "type": b_type,
                "text": raw,
                "words": words,
                "line_start": start_line + b_start,
                "line_end": start_line + i - 1,
            }
        )
    return blocks


def extract_domain_acronyms(text: str, id_prefixes: tuple[str, ...]) -> set[str]:
    cleaned = RECORD_ID_RE.sub(" ", text)
    cleaned = ALL_CAPS_SHOUT_RE.sub(" ", cleaned)
    tokens = re.findall(r"\b[A-Z]{2,8}\b", cleaned)
    return {
        tok
        for tok in tokens
        if tok not in COMMON_ACRONYM_ALLOWLIST and (not id_prefixes or not tok.startswith(id_prefixes))
    }


def analyze_screen(
    blocks: list[dict[str, Any]],
    screen_idx: int,
    current_heading: str,
    current_h2: str,
    seen_concepts: set[str],
    friction_lexicon: set[str],
    id_prefixes: tuple[str, ...],
) -> dict[str, Any]:
    non_code_text = "\n".join(b["text"] for b in blocks if b["type"] != "code")
    prose_only = "\n".join(b["text"] for b in blocks if b["type"] in ("prose", "callout"))
    word_tokens = re.findall(r"[A-Za-z][A-Za-z0-9_-]*", non_code_text)
    word_count = max(len(word_tokens), 1)

    raw_bold = [
        m.strip(" :–-")
        for m in re.findall(r"\*\*([^*]{2,55})\*\*", prose_only)
        if not m.strip().lower().startswith(BOLD_META_PREFIXES)
    ]
    new_bold = []
    for b_term in raw_bold:
        key = b_term.lower()
        if key and key not in seen_concepts:
            seen_concepts.add(key)
            new_bold.append(b_term)

    display_equations = len(re.findall(r"\$\$[\s\S]*?\$\$", non_code_text))
    acronyms = extract_domain_acronyms(non_code_text, id_prefixes)
    new_acronyms = sorted(a for a in acronyms if a.lower() not in seen_concepts)
    for a in new_acronyms:
        seen_concepts.add(a.lower())

    friction_hits = sorted({w.lower() for w in word_tokens if w.lower() in friction_lexicon})
    raw_concept_load = len(new_bold) + display_equations * 1.5 + len(new_acronyms) * 0.75
    velocity_per_250w = round(raw_concept_load * (250.0 / max(word_count, 120)), 2)

    sentences: list[str] = []
    for b in blocks:
        if b["type"] not in ("prose", "callout"):
            continue
        for raw_ln in b["text"].splitlines():
            ln = re.sub(r"^[>\-\*\s\d\.]+", "", raw_ln).strip()
            ln = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", ln)
            ln = re.sub(r"`[^`]+`", "CODE", ln)
            for s in re.split(r"(?<=[.!?])\s+", ln):
                if len(s.split()) >= 5:
                    sentences.append(s.strip())
    sent_lengths = [len(re.findall(r"\b\w+\b", s)) for s in sentences]
    max_sent_words = max(sent_lengths, default=0)
    long_sentences_30plus = sum(1 for L in sent_lengths if L >= 30)

    block_types = [b["type"] for b in blocks]
    table_count = block_types.count("table")
    has_visual_anchor = any(t in ("figure", "table", "code", "callout") for t in block_types)
    skim_warning = (word_count > 340 and not has_visual_anchor) or (table_count >= 2 and word_count < 320)

    reasons: list[str] = []
    if velocity_per_250w >= 5.5:
        reasons.append(
            f"High NEW concept velocity ({velocity_per_250w}/250w: {len(new_bold)} new bold concepts, {len(new_acronyms)} new acronyms)"
        )
    if len(friction_hits) >= 4:
        reasons.append(f"Heavy C1/C2/domain lexical cluster ({len(friction_hits)} terms: {', '.join(friction_hits[:6])})")
    if max_sent_words >= 36 or long_sentences_30plus >= 2:
        reasons.append(f"Long B2+ sentences (max={max_sent_words}w, >=30w count={long_sentences_30plus})")
    if skim_warning:
        reasons.append("Visual monotony or back-to-back table wall")

    if (velocity_per_250w >= 6.5 and (len(friction_hits) >= 2 or long_sentences_30plus >= 2)) or len(reasons) >= 3:
        status = "RED"
    elif reasons or velocity_per_250w >= 4.5 or len(friction_hits) >= 3:
        status = "YELLOW"
    else:
        status = "GREEN"

    return {
        "screen_id": f"screen_{screen_idx:02d}",
        "h2": current_h2,
        "heading": current_heading,
        "line_start": blocks[0]["line_start"],
        "line_end": blocks[-1]["line_end"],
        "words": word_count,
        "status": status,
        "concept_velocity_per_250w": velocity_per_250w,
        "new_bold_terms_sample": new_bold[:8],
        "new_domain_acronyms": new_acronyms,
        "c1_c2_friction_terms": friction_hits,
        "max_sentence_words": max_sent_words,
        "reasons": reasons,
    }


def analyze_python_snippets(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    py_blocks = [b for b in blocks if b["type"] == "code" and b["text"].lstrip().startswith("```python")]
    for idx, b in enumerate(py_blocks, 1):
        code_lines = b["text"].splitlines()[1:-1]
        code_src = "\n".join(code_lines)
        try:
            tree = ast.parse(code_src)
        except SyntaxError as exc:
            results.append({"snippet_index": idx, "line_start": b["line_start"], "syntax_error": str(exc)})
            continue

        imports: set[str] = set()
        attr_calls: set[str] = set()
        subscripts = 0
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                for alias in node.names:
                    imports.add(f"{mod}.{alias.name}".strip("."))
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                attr_calls.add(node.func.attr)
            elif isinstance(node, ast.Subscript):
                subscripts += 1

        results.append(
            {
                "snippet_index": idx,
                "role_guess": "poor_practice" if idx == 1 else "improved_practice",
                "line_start": b["line_start"],
                "line_end": b["line_end"],
                "physical_lines": len(code_lines),
                "distinct_imports_count": len(imports),
                "distinct_imports": sorted(imports),
                "distinct_methods_count": len(attr_calls),
                "distinct_methods": sorted(attr_calls),
                "subscript_operations": subscripts,
                "junior_api_load": "YELLOW" if (len(attr_calls) >= 10 or len(imports) >= 6) else "GREEN",
            }
        )
    return results


def estimate_b1_b2_duration(total_words: int, num_figures: int, num_py_blocks: int, num_quiz_qs: int) -> dict[str, Any]:
    reading_min = total_words / 125.0
    visual_min = num_figures * 1.4
    code_min = num_py_blocks * 2.2
    quiz_min = num_quiz_qs * 1.2
    center = reading_min + visual_min + code_min + quiz_min
    low = int(5 * round(max(center * 0.90, 15) / 5))
    high = max(low + 10, int(5 * math.ceil((center * 1.08) / 5)))
    return {
        "total_words": total_words,
        "estimated_center_minutes": round(center, 1),
        "recommended_yaml_duration": f"~{low}–{high} min",
    }


def build_masked_slice(screens: list[dict[str, Any]], all_lines: list[str]) -> tuple[str, dict[str, str]]:
    candidates = [s for s in screens if s.get("h2") == "Theoretical Foundations"] or screens
    top = max(candidates, key=lambda s: (s["concept_velocity_per_250w"], len(s["c1_c2_friction_terms"])))
    l_start = max(1, top["line_start"] - 3)
    l_end = min(len(all_lines), top["line_end"] + 12)
    raw_slice = "\n".join(all_lines[l_start - 1 : l_end])

    # Include ':' inside bold spans so '> **Unit of Analysis:**' definitions are captured cleanly
    raw_terms = re.findall(r"\*\*([A-Za-z][A-Za-z0-9 /––():-]{2,48})\*\*", raw_slice)
    cleaned_terms: list[str] = []
    for t in raw_terms:
        if t.strip().lower().startswith(BOLD_META_PREFIXES):
            continue
        base = re.sub(r"\s*\([^)]*\)", "", t).strip(" :-–")
        if 3 <= len(base) <= 38 and not base.lower().startswith(BOLD_META_PREFIXES):
            if base.lower() not in {c.lower() for c in cleaned_terms}:
                cleaned_terms.append(base)

    selected = cleaned_terms[:6]
    ordered_pairs = [(f"CONCEPT_{idx:02d}", term) for idx, term in enumerate(selected, 1)]

    # Replace longest terms first so shorter substrings never corrupt multi-word concepts
    masked_text = raw_slice
    for placeholder, term in sorted(ordered_pairs, key=lambda item: len(item[1]), reverse=True):
        masked_text = re.sub(rf"\b{re.escape(term)}\b", placeholder, masked_text, flags=re.IGNORECASE)

    nonce_map = {ph: term for ph, term in ordered_pairs if ph in masked_text}

    header = (
        f"<!-- Masked theory slice from lines {l_start}-{l_end} ({top['heading']}) -->\n"
        f"<!-- Explain CONCEPT_XX purely from surrounding scaffolding without guessing real English words. -->\n\n"
    )
    return header + masked_text + "\n", nonce_map


def cmd_prepare(args: argparse.Namespace) -> None:
    repo_root = Path(args.repo_root).resolve()
    friction_lexicon, id_prefixes = load_manifest_config(repo_root, args.extra_lexicon, args.manifest)
    lesson_dir = resolve_lesson_dir(repo_root, args.lesson)
    readme_path = lesson_dir / "README.md"
    out_dir = Path(args.out_dir).resolve() / lesson_dir.name
    for sub in ("chunks", "masked", "isolated", "quiz"):
        (out_dir / sub).mkdir(parents=True, exist_ok=True)

    full_text = readme_path.read_text(encoding="utf-8")
    all_lines = full_text.splitlines()
    fm, body, body_start_line = strip_frontmatter(full_text)
    pre_quiz_body, quiz_md, _ = split_body_and_quiz(body, body_start_line)

    blocks = extract_blocks_with_lines(pre_quiz_body, body_start_line)
    screens: list[dict[str, Any]] = []
    seen_concepts: set[str] = set()
    cur_blocks: list[dict[str, Any]] = []
    cur_words = 0
    cur_heading = fm.get("title", lesson_dir.name)
    cur_h2 = ""

    for b in blocks:
        if b["type"] == "heading":
            if cur_blocks and cur_words >= 140:
                screens.append(
                    analyze_screen(cur_blocks, len(screens) + 1, cur_heading, cur_h2, seen_concepts, friction_lexicon, id_prefixes)
                )
                cur_blocks = []
                cur_words = 0
            raw_h = b["text"].strip()
            if raw_h.startswith("## ") and not raw_h.startswith("###"):
                cur_h2 = raw_h[3:].strip()
            cur_heading = raw_h.lstrip("#").strip()
        cur_blocks.append(b)
        cur_words += b["words"]
        if cur_words >= 240:
            screens.append(
                analyze_screen(cur_blocks, len(screens) + 1, cur_heading, cur_h2, seen_concepts, friction_lexicon, id_prefixes)
            )
            cur_blocks = []
            cur_words = 0
    if cur_blocks:
        screens.append(
            analyze_screen(cur_blocks, len(screens) + 1, cur_heading, cur_h2, seen_concepts, friction_lexicon, id_prefixes)
        )

    code_metrics = analyze_python_snippets(blocks)

    chunk_files: list[dict[str, Any]] = []
    c_blocks: list[dict[str, Any]] = []
    c_words = 0
    for b in blocks:
        b_copy = dict(b)
        if b["type"] == "figure":
            m = re.search(r"\((figures/[^)]+)\)", b["text"])
            fig_rel = m.group(1) if m else "figure"
            b_copy["text"] = f"[Visual Diagram Shown on Screen: `{fig_rel}`]"
        c_blocks.append(b_copy)
        c_words += b["words"]
        if c_words >= 620:
            c_idx = len(chunk_files) + 1
            c_path = out_dir / "chunks" / f"chunk_{c_idx:02d}.md"
            c_path.write_text("\n\n".join(x["text"] for x in c_blocks) + "\n", encoding="utf-8")
            chunk_files.append(
                {
                    "chunk_id": f"chunk_{c_idx:02d}",
                    "path": str(c_path),
                    "words": c_words,
                    "line_start": c_blocks[0]["line_start"],
                    "line_end": c_blocks[-1]["line_end"],
                }
            )
            c_blocks = []
            c_words = 0
    if c_blocks:
        c_idx = len(chunk_files) + 1
        c_path = out_dir / "chunks" / f"chunk_{c_idx:02d}.md"
        c_path.write_text("\n\n".join(x["text"] for x in c_blocks) + "\n", encoding="utf-8")
        chunk_files.append(
            {
                "chunk_id": f"chunk_{c_idx:02d}",
                "path": str(c_path),
                "words": c_words,
                "line_start": c_blocks[0]["line_start"],
                "line_end": c_blocks[-1]["line_end"],
            }
        )

    masked_md, nonce_map = build_masked_slice(screens, all_lines)
    (out_dir / "masked" / "masked_slice.md").write_text(masked_md, encoding="utf-8")
    (out_dir / "masked" / "SECRET_nonce_map.json").write_text(json.dumps(nonce_map, indent=2, ensure_ascii=False), encoding="utf-8")

    fig_dir = lesson_dir / "figures"
    figures = [str(p.resolve()) for p in sorted(fig_dir.glob("*.png"))] if fig_dir.exists() else []
    (out_dir / "isolated" / "figures_manifest.json").write_text(json.dumps({"figures": figures}, indent=2), encoding="utf-8")

    py_indices = [idx for idx, b in enumerate(blocks) if b["type"] == "code" and b["text"].lstrip().startswith("```python")]
    if py_indices:
        imp_idx = py_indices[-1]
        preview_tables = [b["text"] for b in blocks[:imp_idx] if b["type"] == "table"][-1:]
        isolated_code_md = "## Data Preview & Code Snippet (Read Without Prose Explanation)\n\n"
        if preview_tables:
            isolated_code_md += preview_tables[0] + "\n\n"
        isolated_code_md += blocks[imp_idx]["text"] + "\n"
        (out_dir / "isolated" / "improved_code_only.md").write_text(isolated_code_md, encoding="utf-8")

        post_blocks = []
        for b in blocks[imp_idx + 1 :]:
            if b["type"] == "heading" and b["text"].startswith("## "):
                break
            post_blocks.append(b["text"])
        (out_dir / "isolated" / "SECRET_post_code_prose.md").write_text("\n\n".join(post_blocks) + "\n", encoding="utf-8")

    blind_quiz_md, answer_key = parse_quiz(quiz_md)
    (out_dir / "quiz" / "blind_questions.md").write_text(blind_quiz_md, encoding="utf-8")
    (out_dir / "quiz" / "SECRET_answer_key.json").write_text(json.dumps(answer_key, indent=2, ensure_ascii=False), encoding="utf-8")

    total_words = len(re.findall(r"\b\w+\b", body))
    duration_est = estimate_b1_b2_duration(total_words, len(figures), len(py_indices), len(answer_key))
    status_counts = {k: sum(1 for s in screens if s["status"] == k) for k in ("GREEN", "YELLOW", "RED")}

    telemetry = {
        "lesson_slug": lesson_dir.name,
        "lesson_readme": str(readme_path),
        "title": fm.get("title", lesson_dir.name),
        "current_yaml_duration": fm.get("estimated_duration", ""),
        "b1_b2_duration_estimate": duration_est,
        "total_screens_250w": len(screens),
        "screen_status_counts": status_counts,
        "total_reading_chunks_650w": len(chunk_files),
        "figures_count": len(figures),
        "quiz_questions_count": len(answer_key),
        "code_cognitive_metrics": code_metrics,
        "chunks": chunk_files,
        "screens": screens,
    }
    (out_dir / "stage0_telemetry.json").write_text(json.dumps(telemetry, indent=2, ensure_ascii=False), encoding="utf-8")

    md_lines = [
        f"# Stage 0 Cognitive Telemetry – `{lesson_dir.name}`",
        "",
        f"- **LMS 250-word screens:** `{len(screens)}` (`GREEN`: {status_counts['GREEN']}, `YELLOW`: {status_counts['YELLOW']}, `RED`: {status_counts['RED']})",
        f"- **650-word 4-slot RAM chunks:** `{len(chunk_files)}`",
        f"- **Figures isolated:** `{len(figures)}` | **Blind quiz questions:** `{len(answer_key)}`",
        f"- **Current YAML duration:** `{fm.get('estimated_duration', 'unset')}` | **Calibrated B1+/B2 estimate:** `{duration_est['recommended_yaml_duration']}` (`{duration_est['estimated_center_minutes']} min` at ~125 wpm)",
        "",
        "## Flagged Screens (`RED` & `YELLOW`)",
        "",
    ]
    flagged = [s for s in screens if s["status"] in ("RED", "YELLOW")]
    if not flagged:
        md_lines.append("All screens scored `GREEN` on deterministic telemetry.")
    else:
        for s in flagged:
            md_lines.append(
                f"- **[{s['status']}] `{s['screen_id']}` (L{s['line_start']}–L{s['line_end']}, `{s['heading']}`):** "
                f"velocity=`{s['concept_velocity_per_250w']}/250w`, max_sent=`{s['max_sentence_words']}w`, "
                f"friction_terms=`{len(s['c1_c2_friction_terms'])}` – {'; '.join(s['reasons']) or 'moderate density'}"
            )
    (out_dir / "stage0_summary.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Prepared anti-cheat bundle for {lesson_dir.name} -> {out_dir}")
    print(
        f"Screens: GREEN={status_counts['GREEN']} YELLOW={status_counts['YELLOW']} RED={status_counts['RED']} "
        f"| Chunks={len(chunk_files)} | Masked={len(nonce_map)} | Quiz={len(answer_key)} | Calibrated={duration_est['recommended_yaml_duration']}"
    )


def extract_choice_letter(answers_obj: Any, q_id: str) -> str:
    """Support flat {'Q1': 'C'}, Stage-4 nested {'Q1': {'choice': 'C'}}, and wrapped {'quiz_answers': {...}}."""
    if isinstance(answers_obj, dict) and "quiz_answers" in answers_obj and isinstance(answers_obj["quiz_answers"], dict):
        answers_obj = answers_obj["quiz_answers"]
    if not isinstance(answers_obj, dict):
        return ""
    raw = answers_obj.get(q_id, "")
    if isinstance(raw, dict):
        raw = raw.get("choice", "")
    return str(raw).strip().upper()[:1]


def cmd_grade_quiz(args: argparse.Namespace) -> None:
    key: dict[str, dict[str, str]] = json.loads(Path(args.key).read_text(encoding="utf-8"))
    attempts: dict[str, Any] = json.loads(Path(args.attempts).read_text(encoding="utf-8"))
    report: dict[str, Any] = {"total_questions": len(key), "scores": {}, "question_breakdown": {}}

    for profile, answers in attempts.items():
        correct = 0
        missed: list[str] = []
        for q_id, meta in key.items():
            pick = extract_choice_letter(answers, q_id)
            if pick == meta["correct"]:
                correct += 1
            else:
                missed.append(f"{q_id} (picked {pick or '?'}, truth {meta['correct']})")
        report["scores"][profile] = {"correct": correct, "total": len(key), "missed": missed}

    for q_id, meta in key.items():
        picks = {p: extract_choice_letter(a, q_id) for p, a in attempts.items()}
        report["question_breakdown"][q_id] = {"truth": meta["correct"], "picks": picks}

    print(json.dumps(report, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage-0 cognitive scanner, duration estimator & anti-cheat bundler.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prep = sub.add_parser("prepare", help="Scan cognitive load and emit isolated learner bundle.")
    p_prep.add_argument("--repo-root", default=".", help="Path to course repository root.")
    p_prep.add_argument("--manifest", default=None, help="Optional path to course_manifest.json.")
    p_prep.add_argument("--lesson", required=True, help="Lesson number (e.g. 1, 2, 5) or slug.")
    p_prep.add_argument("--out-dir", required=True, help="Scratch directory to write isolated bundle.")
    p_prep.add_argument("--extra-lexicon", default=None, help="Optional comma-separated extra domain friction words.")
    p_prep.set_defaults(func=cmd_prepare)

    p_grade = sub.add_parser("grade-quiz", help="Grade blind quiz attempts against SECRET_answer_key.json.")
    p_grade.add_argument("--key", required=True, help="Path to SECRET_answer_key.json.")
    p_grade.add_argument("--attempts", required=True, help="Path to JSON mapping persona -> answers (flat or Stage-4 dict).")
    p_grade.set_defaults(func=cmd_grade_quiz)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
