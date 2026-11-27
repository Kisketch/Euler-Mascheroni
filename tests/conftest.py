from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Callable

import pytest

# --------------------------------------------------------------------------- #
# Read-only repository & toolchain paths
# --------------------------------------------------------------------------- #
REPO_ROOT = Path(__file__).resolve().parent.parent
PLAN_LOG = REPO_ROOT / "PLAN_AND_LOG.md"
PAPER_DIR = REPO_ROOT / "paper"
PAPER_TEX = PAPER_DIR / "main.tex"
LEAN_DIR = REPO_ROOT / "lean"
LEAN_MAIN = LEAN_DIR / "EulerApproximants.lean"
SRC_DIR = REPO_ROOT / "src"
RESULTS_DIR = REPO_ROOT / "results"
FIGURES_DIR = REPO_ROOT / "figures"
DOCS_DIR = REPO_ROOT / "docs"

PYTHON_EXE = Path(r"C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe")
LEAN_EXE = Path(r"C:\Users\Lgnatius\.elan\bin\lean.exe")
PDFLATEX_EXE = Path(
    r"C:\Users\Lgnatius\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe"
)

ALLOWED_CORE_AXIOMS = frozenset({"propext", "Quot.sound", "Classical.choice"})

PRE_PLAN_FIELDS = (
    "Round/Step ID",
    "Role Attribution",
    "Hydrogen Task",
    "Skill",
    "Tool",
    "Purpose",
    "Approach",
    "Status",
)

POST_LOG_FIELDS = (
    "Completion Status",
    "Commands & Exit Codes",
    "Observed Outcome",
    "Verification Status",
    "Plan Revisions",
)

VALID_COMPLETION_STATUSES = (
    "COMPLETED",
    "BLOCKED / OBSTRUCTION",
    "BLOCKED",
    "OBSTRUCTION",
    "FAILED",
    "REVISED",
)


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "baseline: tests against existing frozen baseline artifacts, independent mathematical oracles, and synthetic tamper/negative fixtures.",
    )
    config.addinivalue_line(
        "markers",
        "live_gate: tests asserting final M1-M4 live deliverables (not skipped or weakened; expected to fail cleanly until M1-M4 complete).",
    )


# --------------------------------------------------------------------------- #
# PLAN_AND_LOG.md parser & validator (F1 / R1 / R2)
# --------------------------------------------------------------------------- #
_FIELD_LINE_RE = re.compile(
    r"^\s*(?:[-*+]|\d+[.)])?\s*(?:\*\*([^\*]+?):\*\*|__([^_]+?):__|(?:\*\*|__)?([A-Za-z0-9 /&_\-]+?(?:\s*\([^)]*\))?)(?:\*\*|__)?\s*:)\s*(.*)$"
)
_ROUND_HDR_RE = re.compile(
    r"(?im)^\s{0,3}#{1,4}\s*(?:Round|Milestone|M)\s*\d+\b.*$"
)
_ROUND_LABEL_RE = re.compile(r"(?im)\b(?:Round|Milestone)\s+(\d+)\b|\bM([1-9]\d*)\b")
_STEP_ID_MARKER_RE = re.compile(
    r"(?im)^\s*(?:[-*+]|\d+[.)])?\s*(?:\*\*|__)?(?:Round/Step ID|Step ID)(?:\*\*|__)?\s*(?::(?:\*\*|__)?|(?:\*\*|__)\s*:)"
)
_ISO_TS_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\b")


def _extract_field(line: str) -> tuple[str, str] | None:
    m = _FIELD_LINE_RE.match(line)
    if not m:
        return None
    raw_key = m.group(1) or m.group(2) or m.group(3)
    val = m.group(4)
    return raw_key, val


def _norm_field_name(raw: str) -> str:
    key = re.sub(r"\s*\([^)]*\)\s*$", "", raw.strip())
    key = re.sub(r"\s+", " ", key).lower()
    aliases = {
        "round/step id": "Round/Step ID",
        "step id": "Round/Step ID",
        "role attribution": "Role Attribution",
        "hydrogen task": "Hydrogen Task",
        "skill": "Skill",
        "tool": "Tool",
        "purpose": "Purpose",
        "approach": "Approach",
        "status": "Status",
        "completion status": "Completion Status",
        "commands & exit codes": "Commands & Exit Codes",
        "commands and exit codes": "Commands & Exit Codes",
        "observed outcome": "Observed Outcome",
        "verification status": "Verification Status",
        "plan revisions": "Plan Revisions",
    }
    return aliases.get(key, raw.strip())


def parse_plan_and_log(text: str) -> dict[str, Any]:
    lines = text.splitlines()
    round_matches = _ROUND_HDR_RE.findall(text)
    round_ids = set()
    for hdr in round_matches:
        m = _ROUND_LABEL_RE.search(hdr)
        if m:
            round_ids.add(m.group(1) or m.group(2))

    # Split into step blocks anchored on Round/Step ID lines
    step_starts = [idx for idx, ln in enumerate(lines) if _STEP_ID_MARKER_RE.match(ln)]
    steps: list[dict[str, Any]] = []
    for i, start_idx in enumerate(step_starts):
        end_idx = step_starts[i + 1] if i + 1 < len(step_starts) else len(lines)
        block_lines = lines[start_idx:end_idx]
        block_text = "\n".join(block_lines)
        fields: dict[str, str] = {}
        positions: dict[str, int] = {}
        current_key: str | None = None
        for rel_idx, line in enumerate(block_lines):
            # Stop collecting step fields if a new round heading begins
            if rel_idx > 0 and _ROUND_HDR_RE.match(line):
                break
            m = _extract_field(line)
            if m:
                norm = _norm_field_name(m[0])
                if norm in PRE_PLAN_FIELDS or norm in POST_LOG_FIELDS:
                    fields[norm] = m[1].strip()
                    positions[norm] = start_idx + rel_idx
                    current_key = norm
                    continue
            if current_key is not None and line.strip() and not line.lstrip().startswith("#"):
                fields[current_key] = (fields[current_key] + " " + line.strip()).strip()

        steps.append(
            {
                "step_id": fields.get("Round/Step ID", ""),
                "fields": fields,
                "positions": positions,
                "start_line": start_idx + 1,
                "raw_block": block_text,
                "timestamps": _ISO_TS_RE.findall(block_text),
            }
        )

    has_revision_mechanism = bool(
        re.search(r"(?i)plan\s+revision", text)
        or any("Plan Revisions" in s["fields"] for s in steps)
    )
    orphan_post_logs: list[int] = []
    # Detect any post-log markers appearing BEFORE the first step_start
    first_step = step_starts[0] if step_starts else len(lines)
    for idx in range(first_step):
        m = _extract_field(lines[idx])
        if m and _norm_field_name(m[0]) in POST_LOG_FIELDS:
            orphan_post_logs.append(idx + 1)

    return {
        "round_headers": round_matches,
        "round_count": max(len(round_matches), len(round_ids)),
        "has_revision_mechanism": has_revision_mechanism,
        "steps": steps,
        "orphan_post_logs": orphan_post_logs,
    }


def _check_role_separation(step: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    sid = step["step_id"] or f"line {step['start_line']}"
    role_attr = step["fields"].get("Role Attribution", "")
    block = step["raw_block"]

    if role_attr:
        if "neon" not in role_attr.lower() or "hydrogen" not in role_attr.lower():
            errors.append(
                f"{sid}: Role Attribution must explicitly name both Neon and Hydrogen (got {role_attr!r})"
            )
        # Split Role Attribution into Neon clause vs Hydrogen clause
        parts = re.split(r"\||;", role_attr)
        for part in parts:
            pl = part.lower()
            if "neon" in pl and "hydrogen" not in pl:
                if re.search(
                    r"\b(execut(?:e|es|ing|ion)|python|lean|pdflatex|edit_file|write_file|run_command|shell)\b",
                    pl,
                ):
                    errors.append(
                        f"{sid}: Neon attributed to execution in Role Attribution: {part!r}"
                    )
            if "hydrogen" in pl and "neon" not in pl:
                if re.search(
                    r"\b(plan(?:s|ning)?|architect(?:ure)?|format(?:ting)?|layout|invent(?:ing)?\s+rounds?)\b",
                    pl,
                ):
                    errors.append(
                        f"{sid}: Hydrogen attributed to planning/layout in Role Attribution: {part!r}"
                    )

    # Whole-block anti-pattern checks
    if re.search(
        r"(?im)\bneon\b[^.\n]{0,40}\b(?:executes?|runs?|invokes?|edits?)\b[^.\n]{0,40}\b(?:python|lean|pdflatex|edit_file|write_file|command)\b",
        block,
    ):
        errors.append(f"{sid}: Neon-executing anti-pattern detected in block")
    if re.search(
        r"(?im)\bhydrogen\b[^.\n]{0,40}\b(?:plans?|designs?|architects?|invents?\s+rounds?|sets?\s+layout)\b",
        block,
    ):
        errors.append(f"{sid}: Hydrogen-planning anti-pattern detected in block")
    return errors


def validate_plan_and_log(text: str) -> tuple[bool, list[str]]:
    parsed = parse_plan_and_log(text)
    errors: list[str] = []

    if parsed["round_count"] < 2:
        errors.append(
            f"Multi-round structure required (>= 2 rounds), found {parsed['round_count']}"
        )
    if not parsed["has_revision_mechanism"]:
        errors.append("No plan revision history or per-step Plan Revisions mechanism found")
    if parsed["orphan_post_logs"]:
        errors.append(
            f"Post-log field(s) found before any pre-plan block at lines {parsed['orphan_post_logs']}"
        )
    if not parsed["steps"]:
        errors.append("No Round/Step ID blocks found in PLAN_AND_LOG.md")
        return False, errors

    seen_ids: set[str] = set()
    prev_ts: str | None = None
    for step in parsed["steps"]:
        sid = step["step_id"]
        fields = step["fields"]
        pos = step["positions"]

        if not sid:
            errors.append(f"Step at line {step['start_line']} has empty Round/Step ID")
        elif sid in seen_ids:
            errors.append(f"Duplicate Round/Step ID: {sid}")
        else:
            seen_ids.add(sid)

        for req in PRE_PLAN_FIELDS:
            if req not in fields or not fields[req].strip():
                errors.append(f"{sid or step['start_line']}: missing pre-plan field '{req}'")

        present_post = [f for f in POST_LOG_FIELDS if f in fields]
        status_val = fields.get("Status", "").upper()
        if present_post:
            allowed_status = ("PLANNED",) + VALID_COMPLETION_STATUSES
            if status_val and not any(s in status_val for s in allowed_status):
                errors.append(
                    f"{sid}: pre-plan Status invalid (got {fields.get('Status')!r})"
                )
        else:
            if status_val and "PLANNED" not in status_val:
                errors.append(
                    f"{sid}: pre-plan Status must record 'PLANNED' before execution (got {fields.get('Status')!r})"
                )

        errors.extend(_check_role_separation(step))

        # Executed step check: any post-log field present triggers strict 5-field + causal order check
        if present_post:
            for req in POST_LOG_FIELDS:
                if req not in fields or not fields[req].strip():
                    errors.append(
                        f"{sid}: executed step missing post-log field '{req}'"
                    )
            comp = fields.get("Completion Status", "").upper()
            if comp and not any(comp.startswith(v) or v in comp for v in VALID_COMPLETION_STATUSES):
                errors.append(
                    f"{sid}: invalid Completion Status {fields.get('Completion Status')!r}"
                )
            # Causal order: pre-plan Status must precede post-log fields
            if "Status" in pos:
                min_post_pos = min(pos[f] for f in present_post)
                if pos["Status"] >= min_post_pos:
                    errors.append(
                        f"{sid}: causal violation — pre-plan Status (line {pos['Status']+1}) does not precede post-log (line {min_post_pos+1})"
                    )

        for ts in step["timestamps"]:
            if prev_ts is not None and ts < prev_ts:
                errors.append(f"{sid}: non-monotonic timestamp {ts} < {prev_ts}")
            prev_ts = ts

    return (len(errors) == 0), errors


# --------------------------------------------------------------------------- #
# Isolated Lean 4 runner & verifier (F10)
# --------------------------------------------------------------------------- #
def strip_lean_comments(text: str) -> str:
    out: list[str] = []
    i = 0
    n = len(text)
    block_depth = 0
    in_line_comment = False
    in_string = False
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append("\n")
            i += 1
            continue
        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                i += 2
            else:
                if ch == "\n":
                    out.append("\n")
                i += 1
            continue
        if in_string:
            out.append(" ")
            if ch == "\\" and i + 1 < n:
                out.append(" ")
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue
        if ch == "/" and nxt == "-":
            block_depth = 1
            i += 2
            continue
        if ch == "-" and nxt == "-":
            in_line_comment = True
            i += 2
            continue
        if ch == '"':
            in_string = True
            out.append(" ")
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def extract_lean_theorems(stripped_text: str) -> list[str]:
    ns_stack: list[str] = []
    theorems: list[str] = []
    for line in stripped_text.splitlines():
        m_ns = re.match(r"^\s*namespace\s+([A-Za-z0-9_.']+)", line)
        if m_ns:
            for part in m_ns.group(1).split("."):
                ns_stack.append(part)
            continue
        m_end = re.match(r"^\s*end(?:\s+([A-Za-z0-9_.']+))?\b", line)
        if m_end:
            target = m_end.group(1)
            if target:
                parts = target.split(".")
                for _ in parts:
                    if ns_stack:
                        ns_stack.pop()
            elif ns_stack:
                ns_stack.pop()
            continue
        m_thm = re.match(r"^\s*(?:private\s+|protected\s+)?theorem\s+([A-Za-z0-9_.']+)", line)
        if m_thm:
            name = m_thm.group(1)
            full_name = ".".join(ns_stack + [name]) if ns_stack else name
            if "private" not in line.split("theorem")[0]:
                theorems.append(full_name)
    return theorems


def run_lean_checked(
    lean_path: Path,
    tmp_path: Path,
    extra_snippet: str = "",
    timeout: float = 120.0,
) -> dict[str, Any]:
    raw_text = lean_path.read_text(encoding="utf-8") + ("\n" + extra_snippet if extra_snippet else "")
    stripped = strip_lean_comments(raw_text)

    sorry_tokens = re.findall(r"\bsorry\b", stripped)
    admit_tokens = re.findall(r"\badmit\b", stripped)
    custom_axiom_decls = re.findall(r"(?m)^\s*(?:private\s+|protected\s+)?axiom\s+([A-Za-z0-9_.']+)", stripped)

    theorems = extract_lean_theorems(stripped)
    existing_prints = set(
        re.findall(r"(?m)^\s*#print\s+axioms\s+([A-Za-z0-9_.']+)", stripped)
    )
    missing_prints = [t for t in theorems if t not in existing_prints]

    copy_path = tmp_path / lean_path.name
    augmented = raw_text
    if missing_prints:
        augmented += "\n\n-- E2E auto-injected #print axioms coverage\n" + "\n".join(
            f"#print axioms {t}" for t in missing_prints
        ) + "\n"
    copy_path.write_text(augmented, encoding="utf-8")

    proc = subprocess.run(
        [str(LEAN_EXE), str(copy_path)],
        cwd=str(tmp_path),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")

    axiom_reports: dict[str, list[str]] = {}
    for m in re.finditer(r"^'(.+?)'\s+depends on axioms:\s*\[([^\]]*)\]", combined, re.MULTILINE):
        axioms = [a.strip() for a in m.group(2).split(",") if a.strip()]
        axiom_reports[m.group(1)] = axioms
    for m in re.finditer(r"^'(.+?)'\s+does not depend on any axioms", combined, re.MULTILINE):
        axiom_reports[m.group(1)] = []

    bad_axioms = {
        thm: [ax for ax in axs if ax not in ALLOWED_CORE_AXIOMS]
        for thm, axs in axiom_reports.items()
        if any(ax not in ALLOWED_CORE_AXIOMS for ax in axs)
    }
    uses_sorry = bool(
        re.search(r"declaration uses 'sorry'|sorryAx", combined)
    )

    return {
        "returncode": proc.returncode,
        "output": combined,
        "sorry_tokens": sorry_tokens,
        "admit_tokens": admit_tokens,
        "custom_axiom_decls": custom_axiom_decls,
        "theorems_found": theorems,
        "axiom_reports": axiom_reports,
        "bad_axioms": bad_axioms,
        "uses_sorry": uses_sorry,
    }


def assert_lean_clean(res: dict[str, Any]) -> None:
    assert res["returncode"] == 0, f"lean.exe failed (rc={res['returncode']}):\n{res['output']}"
    assert not res["sorry_tokens"], f"Found 'sorry' token(s): {res['sorry_tokens']}"
    assert not res["admit_tokens"], f"Found 'admit' token(s): {res['admit_tokens']}"
    assert not res["custom_axiom_decls"], f"Found custom axiom decl(s): {res['custom_axiom_decls']}"
    assert not res["uses_sorry"], f"Lean output reports sorry/sorryAx:\n{res['output']}"
    assert not res["bad_axioms"], f"Non-Core axioms detected: {res['bad_axioms']}"
    missing_reports = [t for t in res["theorems_found"] if t not in res["axiom_reports"]]
    assert not missing_reports, f"Theorems missing #print axioms verification: {missing_reports}"


# --------------------------------------------------------------------------- #
# Isolated LaTeX compiler & log auditor (F11)
# --------------------------------------------------------------------------- #
RE_OVERFULL = re.compile(r"Overfull \\[hv]box")
RE_UNDERFULL = re.compile(r"Underfull \\[hv]box")
RE_HYPERREF_TOKENS = re.compile(r"Token not allowed in a PDF string")
RE_LATEX_WARNING = re.compile(r"LaTeX Warning:")
RE_TEX_ERROR = re.compile(r"(?:^|\n)! |^! ", re.MULTILINE)


def audit_tex_log_text(log_text: str) -> tuple[list[str], dict[str, int]]:
    counts = {
        "overfull": len(RE_OVERFULL.findall(log_text)),
        "underfull": len(RE_UNDERFULL.findall(log_text)),
        "hyperref": len(RE_HYPERREF_TOKENS.findall(log_text)),
        "latex_warnings": len(RE_LATEX_WARNING.findall(log_text)),
        "errors": len(RE_TEX_ERROR.findall(log_text)),
    }
    problems: list[str] = []
    if counts["overfull"]:
        problems.append(f"{counts['overfull']} x Overfull box")
    if counts["hyperref"]:
        problems.append(f"{counts['hyperref']} x hyperref PDF-string warning")
    if counts["latex_warnings"]:
        problems.append(f"{counts['latex_warnings']} x LaTeX Warning")
    if counts["errors"]:
        problems.append(f"{counts['errors']} x TeX error")
    return problems, counts


def compile_tex_isolated(
    tex_path: Path,
    figures_dir: Path | None,
    tmp_path: Path,
    passes: int = 3,
    mutator: Callable[[str], str] | None = None,
    timeout: float = 120.0,
) -> dict[str, Any]:
    paper_tmp = tmp_path / "paper"
    paper_tmp.mkdir(parents=True, exist_ok=True)
    for item in tex_path.parent.iterdir():
        if item.is_file() and item.suffix.lower() in {".tex", ".bib", ".cls", ".sty", ".bst"}:
            shutil.copy2(item, paper_tmp / item.name)

    if figures_dir and figures_dir.exists():
        fig_tmp = tmp_path / "figures"
        shutil.copytree(figures_dir, fig_tmp, dirs_exist_ok=True)

    target_tex = paper_tmp / tex_path.name
    if mutator is not None:
        target_tex.write_text(mutator(target_tex.read_text(encoding="utf-8")), encoding="utf-8")

    returncodes: list[int] = []
    log_text = ""
    passes_run = 0
    for p_idx in range(1, passes + 1):
        passes_run = p_idx
        proc = subprocess.run(
            [str(PDFLATEX_EXE), "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
            cwd=str(paper_tmp),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        returncodes.append(proc.returncode)
        log_file = paper_tmp / (tex_path.stem + ".log")
        log_text = log_file.read_text(encoding="utf-8", errors="replace") if log_file.exists() else proc.stdout
        if proc.returncode != 0:
            break
        if p_idx >= 2 and "Rerun" not in log_text and "Label(s) may have changed" not in log_text:
            break

    pdf_file = paper_tmp / (tex_path.stem + ".pdf")
    problems, counts = audit_tex_log_text(log_text)
    return {
        "passes_run": passes_run,
        "returncodes": returncodes,
        "pdf_exists": pdf_file.exists(),
        "pdf_size": pdf_file.stat().st_size if pdf_file.exists() else 0,
        "log_text": log_text,
        "counts": counts,
        "problems": problems,
        "paper_tmp": paper_tmp,
    }


# --------------------------------------------------------------------------- #
# Isolated script & gamma_approx_bench.py runners
# --------------------------------------------------------------------------- #
def run_bench_isolated(
    tmp_path: Path,
    paper_mutator: Callable[[str], str] | None = None,
    exp_mutators: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] | None = None,
    script_mutator: Callable[[str], str] | None = None,
) -> dict[str, Any]:
    src_tmp = tmp_path / "src"
    res_tmp = tmp_path / "results"
    paper_tmp = tmp_path / "paper"
    src_tmp.mkdir(parents=True, exist_ok=True)
    res_tmp.mkdir(parents=True, exist_ok=True)
    paper_tmp.mkdir(parents=True, exist_ok=True)

    bench_dst = src_tmp / "gamma_approx_bench.py"
    bench_text = (SRC_DIR / "gamma_approx_bench.py").read_text(encoding="utf-8")
    if script_mutator is not None:
        bench_text = script_mutator(bench_text)
    bench_dst.write_text(bench_text, encoding="utf-8")

    tex_text = PAPER_TEX.read_text(encoding="utf-8")
    if paper_mutator is not None:
        tex_text = paper_mutator(tex_text)
    (paper_tmp / "main.tex").write_text(tex_text, encoding="utf-8")

    for name in (
        "exp1_wva_correction.json",
        "exp2_polylog_scaling.json",
        "exp3_scaled_argument.json",
        "exp4_gaussian_peaked_record.json",
        "exp5_gompertz_barriers.json",
    ):
        data = json.loads((RESULTS_DIR / name).read_text(encoding="utf-8"))
        if exp_mutators and name in exp_mutators:
            data = exp_mutators[name](data)
        (res_tmp / name).write_text(json.dumps(data, indent=2), encoding="utf-8")

    proc = subprocess.run(
        [str(PYTHON_EXE), "-B", str(bench_dst)],
        cwd=str(tmp_path),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60.0,
    )
    out_json_path = res_tmp / "bench_self_audit.json"
    audit_json = (
        json.loads(out_json_path.read_text(encoding="utf-8"))
        if out_json_path.exists()
        else None
    )
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "audit_json": audit_json,
    }


def run_script_isolated(
    script_name: str,
    tmp_path: Path,
    args: list[str] | None = None,
    timeout: float = 120.0,
) -> subprocess.CompletedProcess[str]:
    src_tmp = tmp_path / "src"
    res_tmp = tmp_path / "results"
    src_tmp.mkdir(parents=True, exist_ok=True)
    res_tmp.mkdir(parents=True, exist_ok=True)
    script_dst = src_tmp / script_name
    shutil.copy2(SRC_DIR / script_name, script_dst)
    if (SRC_DIR / "common.py").exists():
        shutil.copy2(SRC_DIR / "common.py", src_tmp / "common.py")
    cmd = [str(PYTHON_EXE), "-B", str(script_dst)] + (args or [])
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        cmd,
        cwd=str(tmp_path),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )


# --------------------------------------------------------------------------- #
# Cached session-scoped baseline fixtures to keep suite runtime crisp
# --------------------------------------------------------------------------- #
@pytest.fixture(scope="session")
def baseline_paper_compile(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    tmp = tmp_path_factory.mktemp("baseline_pdflatex")
    return compile_tex_isolated(PAPER_TEX, FIGURES_DIR, tmp, passes=3)


@pytest.fixture(scope="session")
def baseline_lean_check(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    tmp = tmp_path_factory.mktemp("baseline_lean")
    return run_lean_checked(LEAN_MAIN, tmp)
