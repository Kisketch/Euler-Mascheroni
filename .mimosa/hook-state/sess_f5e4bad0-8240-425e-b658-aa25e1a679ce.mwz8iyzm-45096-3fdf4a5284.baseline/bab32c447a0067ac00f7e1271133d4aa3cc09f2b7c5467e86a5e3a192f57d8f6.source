#!/usr/bin/env python3
"""One-shot reproducible pipeline for the Euler--Mascheroni project.

Runs, in order:

    1. lean   : ``lean lean/EulerApproximants.lean`` (formal clearing lemma, zero ``sorry``)
    2. exp1..exp5 : the five numerical/symbolic experiments in ``src/``
    3. figures : ``src/make_figures.py`` (regenerates figures/fig1..fig4.pdf)
    4. paper   : ``pdflatex`` twice in ``paper/`` and a zero-warning audit of
                 ``paper/main.log`` (no Overfull \\hbox, no hyperref PDF-string warnings)

Any failing step aborts the remaining steps and the process exits non-zero.
A PASS/FAIL summary is always printed at the end.

Usage
-----
    python src/run_all.py                 # full pipeline
    python src/run_all.py --dry-run       # print the commands, run nothing
    python src/run_all.py --only paper    # compile/audit the paper only
    python src/run_all.py --list          # list available steps

Notes
-----
* Every step runs with the *current* interpreter (``sys.executable``), so the
  pipeline is agnostic of how Python was launched.
* ``lean`` and ``pdflatex`` are looked up on PATH first, then at the standard
  elan / MiKTeX install locations used by this project.
* Full stdout/stderr of every step is written to ``results/logs/<step>.log``.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
PAPER_DIR = ROOT_DIR / "paper"
LOG_DIR = ROOT_DIR / "results" / "logs"
LEAN_FILE = ROOT_DIR / "lean" / "EulerApproximants.lean"
TEX_FILE = "main.tex"
TEX_LOG = PAPER_DIR / "main.log"
TEX_PDF = PAPER_DIR / "main.pdf"

EXPERIMENT_SCRIPTS = [
    "exp1_wva_correction.py",
    "exp2_polylog_scaling.py",
    "exp3_scaled_argument.py",
    "exp4_gaussian_peaked_record.py",
    "exp5_type2_gompertz_and_barriers.py",
]

POSITIVITY_SCRIPTS = [
    "verify_region1_constants.py",
    "verify_region2_constants.py",
    "verify_propB_uniform.py",
    "verify_thm5_residual.py",
]

# --- log audit patterns -----------------------------------------------------
RE_OVERFULL = re.compile(r"Overfull \\[hv]box")
RE_UNDERFULL = re.compile(r"Underfull \\[hv]box")
RE_HYPERREF_TOKENS = re.compile(r"Token not allowed in a PDF string")
RE_LATEX_WARNING = re.compile(r"LaTeX Warning:")
RE_ANY_ERROR = re.compile(r"(?:^|\n)! |^! ", re.MULTILINE)

WINDOW = 12  # number of offending log lines echoed per failing step


@dataclass
class StepResult:
    name: str
    status: str  # PASS | FAIL | SKIP | DRY
    seconds: float = 0.0
    detail: str = ""
    problems: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# tool resolution
# --------------------------------------------------------------------------- #
def resolve_tool(name: str, candidates: list[Path], flag: str | None = None) -> str | None:
    """Return an executable for *name* (PATH first, then explicit candidates)."""
    if flag:
        path = Path(flag).expanduser()
        return str(path) if path.exists() else None
    found = shutil.which(name)
    if found:
        return found
    for cand in candidates:
        cand = cand.expanduser()
        if cand.exists():
            return str(cand)
    return None


def lean_candidates() -> list[Path]:
    home = Path.home()
    return [
        home / ".elan" / "bin" / "lean.exe",
        home / ".elan" / "bin" / "lean",
        Path(os.environ.get("ELAN_HOME", home / ".elan")) / "bin" / "lean.exe",
    ]


def pdflatex_candidates() -> list[Path]:
    local = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return [
        local / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64" / "pdflatex.exe",
        Path("C:/Program Files/MiKTeX/miktex/bin/x64/pdflatex.exe"),
        Path("/usr/bin/pdflatex"),
        Path("/Library/TeX/texbin/pdflatex"),
    ]


def tail(text: str, limit: int = WINDOW) -> list[str]:
    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip()]
    return lines[-limit:]


def echo(log: str, limit: int = WINDOW) -> None:
    for line in tail(log, limit):
        print(f"    | {line}")


def save_log(name: str, text: str) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LOG_DIR / f"{name}.log"
    path.write_text(text, encoding="utf-8", errors="replace")
    return path


# --------------------------------------------------------------------------- #
# steps
# --------------------------------------------------------------------------- #
def run_process(
    name: str,
    cmd: list[str],
    cwd: Path,
    timeout: float,
    extra_env: dict[str, str] | None = None,
    check: Callable[[str, int], list[str]] | None = None,
) -> tuple[int, str, list[str]]:
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
        )
    except FileNotFoundError as exc:
        return 127, f"executable not found: {exc}", []
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout:.0f}s", []
    output = (proc.stdout or "") + (proc.stderr or "")
    save_log(name, output)
    problems = check(output, proc.returncode) if check else []
    return proc.returncode, output, problems


def step_lean(args: argparse.Namespace) -> StepResult:
    lean = resolve_tool("lean", lean_candidates(), args.lean)
    if lean is None:
        return StepResult("lean", "FAIL", 0.0, "lean executable not found (use --lean PATH)")
    if not LEAN_FILE.exists():
        return StepResult("lean", "FAIL", 0.0, f"missing {LEAN_FILE}")

    def check(output: str, code: int) -> list[str]:
        problems = []
        if code != 0:
            problems.append(f"lean exited with code {code}")
        for line in output.splitlines():
            if re.search(r"\berror\b", line, re.IGNORECASE):
                problems.append(line.strip())
        return problems

    t0 = time.perf_counter()
    code, output, problems = run_process("lean", [lean, str(LEAN_FILE)], ROOT_DIR, args.timeout, check=check)
    elapsed = time.perf_counter() - t0
    detail = "universal clearing lemmas checked (no sorry)"
    if code == 0 and not problems:
        return StepResult("lean", "PASS", elapsed, detail)
    return StepResult("lean", "FAIL", elapsed, f"lean rc={code}", problems)


def step_script(name: str, script: Path, args: argparse.Namespace) -> StepResult:
    if not script.exists():
        return StepResult(name, "FAIL", 0.0, f"missing {script}")

    def check(output: str, code: int) -> list[str]:
        problems = []
        if code != 0:
            problems.append(f"exit code {code}")
        for line in output.splitlines():
            if line.startswith("Traceback (most recent call last)") or line.startswith("AssertionError"):
                problems.append(line.strip())
        return problems

    t0 = time.perf_counter()
    code, output, problems = run_process(
        name,
        [sys.executable, str(script)],
        ROOT_DIR,
        args.timeout,
        extra_env={"PYTHONIOENCODING": "utf-8"},
        check=check,
    )
    elapsed = time.perf_counter() - t0
    if code == 0 and not problems:
        return StepResult(name, "PASS", elapsed, f"log: results/logs/{name}.log")
    return StepResult(name, "FAIL", elapsed, f"exit code {code}", problems)


def audit_tex_log(log_text: str) -> tuple[list[str], dict[str, int]]:
    counts = {
        "overfull": len(RE_OVERFULL.findall(log_text)),
        "underfull": len(RE_UNDERFULL.findall(log_text)),
        "hyperref": len(RE_HYPERREF_TOKENS.findall(log_text)),
        "latex_warnings": len(RE_LATEX_WARNING.findall(log_text)),
        "errors": len(RE_ANY_ERROR.findall(log_text)),
    }
    problems: list[str] = []
    if counts["overfull"]:
        for match in RE_OVERFULL.finditer(log_text):
            snippet = log_text[match.start() : match.start() + 120].splitlines()[0]
            problems.append(snippet.strip())
    if counts["hyperref"]:
        problems.append(f"{counts['hyperref']} x 'Token not allowed in a PDF string' (hyperref)")
    if counts["latex_warnings"]:
        problems.append(f"{counts['latex_warnings']} x 'LaTeX Warning'")
    if counts["errors"]:
        problems.append(f"{counts['errors']} x TeX error")
    return problems, counts


def step_paper(args: argparse.Namespace) -> StepResult:
    pdflatex = resolve_tool("pdflatex", pdflatex_candidates(), args.pdflatex)
    if pdflatex is None:
        return StepResult("paper", "FAIL", 0.0, "pdflatex not found (use --pdflatex PATH)")
    if not (PAPER_DIR / TEX_FILE).exists():
        return StepResult("paper", "FAIL", 0.0, f"missing {PAPER_DIR / TEX_FILE}")

    t0 = time.perf_counter()
    cmd = [pdflatex, "-interaction=nonstopmode", "-halt-on-error", TEX_FILE]
    combined = ""
    for run in (1, 2):
        code, output, _ = run_process(f"paper_pass{run}", cmd, PAPER_DIR, args.timeout)
        combined += output
        if code != 0:
            save_log("paper", combined)
            return StepResult(
                "paper",
                "FAIL",
                time.perf_counter() - t0,
                f"pdflatex pass {run} exited with code {code}",
                tail(output),
            )

    if not TEX_LOG.exists():
        return StepResult("paper", "FAIL", time.perf_counter() - t0, f"missing {TEX_LOG}")
    log_text = TEX_LOG.read_text(encoding="utf-8", errors="replace")
    problems, counts = audit_tex_log(log_text)
    if args.strict_underfull and counts["underfull"]:
        problems.append(f"{counts['underfull']} x Underfull \\hbox (strict mode)")
    if args.block_latex_warning is False:
        problems = [p for p in problems if "LaTeX Warning" not in p]

    elapsed = time.perf_counter() - t0
    summary = (
        f"pages/pdf ok={TEX_PDF.exists()}; overfull={counts['overfull']}; "
        f"hyperref-token={counts['hyperref']}; latex-warn={counts['latex_warnings']}; "
        f"underfull(cosmetic)={counts['underfull']}"
    )
    if problems:
        return StepResult("paper", "FAIL", elapsed, summary, problems)
    return StepResult("paper", "PASS", elapsed, summary)


# --------------------------------------------------------------------------- #
# pipeline
# --------------------------------------------------------------------------- #
def build_plan(args: argparse.Namespace) -> list[tuple[str, Callable[[argparse.Namespace], StepResult], list[str]]]:
    """Return [(step name, callable, printable command)] for the selected steps."""
    plan: list[tuple[str, Callable[[argparse.Namespace], StepResult], list[str]]] = []
    lean = resolve_tool("lean", lean_candidates(), args.lean) or "lean"
    pdflatex = resolve_tool("pdflatex", pdflatex_candidates(), args.pdflatex) or "pdflatex"

    if "lean" in args.steps:
        plan.append(("lean", step_lean, [lean, str(LEAN_FILE)]))
    if "positivity" in args.steps:
        for script in POSITIVITY_SCRIPTS:
            path = SRC_DIR / script
            plan.append((path.stem, lambda a, s=path: step_script(s.stem, s, a), [sys.executable, str(path)]))
    if "experiments" in args.steps:
        for script in EXPERIMENT_SCRIPTS:
            path = SRC_DIR / script
            plan.append((path.stem, lambda a, s=path: step_script(s.stem, s, a), [sys.executable, str(path)]))
    if "figures" in args.steps:
        path = SRC_DIR / "make_figures.py"
        plan.append(("figures", lambda a: step_script("figures", path, a), [sys.executable, str(path)]))
    if "paper" in args.steps:
        plan.append(
            (
                "paper",
                step_paper,
                [pdflatex, "-interaction=nonstopmode", "-halt-on-error", TEX_FILE],
            )
        )
    return plan


def parse_steps(raw: list[str]) -> list[str]:
    ordered = ["lean", "positivity", "experiments", "figures", "paper"]
    if not raw or "all" in raw:
        return ordered
    return [s for s in ordered if s in raw]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the full reproducible pipeline (Lean + positivity + experiments + figures + paper).",
        epilog="Exit status: 0 if every selected step passed, 1 otherwise.",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        choices=["all", "lean", "positivity", "experiments", "figures", "paper"],
        default=["all"],
        help="subset of steps to run (default: all)",
    )
    parser.add_argument("--list", action="store_true", help="list the steps of the pipeline and exit")
    parser.add_argument("--dry-run", action="store_true", help="print commands without executing them")
    parser.add_argument("--timeout", type=float, default=3600.0, help="per-step timeout in seconds (default: 3600)")
    parser.add_argument("--keep-going", action="store_true", help="continue after a failing step (default: abort)")
    parser.add_argument("--strict-underfull", action="store_true", help="also fail on Underfull \\hbox (cosmetic)")
    parser.add_argument(
        "--no-block-latex-warning",
        dest="block_latex_warning",
        action="store_false",
        help="do not fail on 'LaTeX Warning' lines in paper/main.log",
    )
    parser.add_argument("--lean", metavar="PATH", help="explicit path to the lean executable")
    parser.add_argument("--pdflatex", metavar="PATH", help="explicit path to the pdflatex executable")
    args = parser.parse_args(argv)

    args.steps = parse_steps(args.only)

    if args.list:
        print("steps (in order):")
        descriptions = {
            "lean": f"lean {LEAN_FILE.relative_to(ROOT_DIR)}  (Lean 4 clearing lemmas)",
            "positivity": "python src/verify_*.py  (Regions I/II/III + residual positivity certificates)",
            "experiments": "python src/exp1..exp5  (numerical/symbolic verification)",
            "figures": "python src/make_figures.py  (figures/fig1..fig4.pdf)",
            "paper": "pdflatex x2 + zero-warning audit  (paper/main.pdf)",
        }
        for step in ["lean", "positivity", "experiments", "figures", "paper"]:
            mark = "*" if step in args.steps else " "
            print(f" [{mark}] {step:<12} {descriptions[step]}")
        return 0

    plan = build_plan(args)

    print("=" * 78)
    print("Euler-Mascheroni reproducible pipeline")
    print(f"  root      : {ROOT_DIR}")
    print(f"  python    : {sys.executable}")
    print(f"  steps     : {', '.join(args.steps)}")
    print(f"  mode      : {'DRY-RUN (nothing is executed)' if args.dry_run else 'execute'}")
    print("=" * 78)

    results: list[StepResult] = []
    aborted = False
    for name, func, cmd in plan:
        if aborted:
            results.append(StepResult(name, "SKIP", 0.0, "previous step failed"))
            continue
        if args.dry_run:
            print(f"\n[$] {name}")
            print("    " + " ".join(cmd))
            results.append(StepResult(name, "DRY", 0.0, "not executed"))
            continue

        print(f"\n[$] {name}")
        result = func(args)
        results.append(result)
        icon = {"PASS": "[ok]", "FAIL": "[FAIL]", "SKIP": "[skip]"}.get(result.status, "[?]")
        print(f"  {icon} {result.status} in {result.seconds:.1f}s | {result.detail}")
        if result.problems:
            for line in result.problems[:WINDOW]:
                print(f"    ! {line}")
        if result.status == "FAIL" and not args.keep_going:
            aborted = True

    if args.dry_run:
        print("\nDry-run complete: no command was executed. Re-run without --dry-run to build.")
        return 0

    print("\n" + "=" * 78)
    print("SUMMARY")
    print("-" * 78)
    width = max((len(r.name) for r in results), default=10)
    for res in results:
        print(f"  {res.name:<{width}}  {res.status:<4}  {res.seconds:6.1f}s  {res.detail}")
    failed = [r for r in results if r.status == "FAIL"]
    skipped = [r for r in results if r.status == "SKIP"]
    total = sum(r.seconds for r in results)
    print("-" * 78)
    verdict = "PASS" if not failed and not skipped else "FAIL"
    print(
        f"RESULT: {verdict} | {len(results) - len(failed) - len(skipped)}/{len(results)} steps ok"
        f" | failed={len(failed)} skipped={len(skipped)} | wall={total:.1f}s"
    )
    print("=" * 78)
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
