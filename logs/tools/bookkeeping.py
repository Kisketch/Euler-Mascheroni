# LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE
"""Bookkeeping script for the P1 / Paper Two siege campaign (stdlib only).

Commands (run from the project root):
  python logs/tools/bookkeeping.py check [--round R]
  python logs/tools/bookkeeping.py snapshot --round R [--post]
  python logs/tools/bookkeeping.py verify-canonical --round R

The Orchestrator acts only on the mechanical verdict printed by `check`.
Rules enforced (see logs/SKILL.md sections 3-7):
  * ledger lines: required keys, status vocabulary, failure-class vocabulary;
  * PROVED / REFUTED require checker_1_result == checker_2_result == "PASS";
  * a status-change line must carry old_status equal to the previous current status;
  * registry: exact column header, status vocabulary, unique IDs, and Default-FAIL:
    statuses LEAN_VERIFIED / EVALUATED / MERGED_P2 / P1_LEMMA require
    logs/verification/LEAN-<ID>.log and an evaluation file with "VERDICT: PASS";
  * TASKS.csv header;
  * every logs/**/*.md and logs/verification/*.log starts with the LOG-ONLY header.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

HEADER = "LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE"

LEDGER_KEYS = [
    "Q-ID", "statement", "round", "worker", "status", "evidence_path",
    "checker_1", "checker_1_result", "checker_2", "checker_2_result",
    "failure_class", "next_action",
]
LEDGER_STATUSES = {"PROVED", "REFUTED", "OPEN", "PARTIAL", "NEEDS-LEAN"}
FAILURE_CLASSES = {
    "route error", "granularity error", "interface error", "missing literature",
    "missing certificate", "context drift", "premature convergence", "Lean unreachable",
}
REGISTRY_COLUMNS = [
    "ID", "type", "title", "summary", "status", "belongs_to", "file_location",
    "file_structure", "method", "theorem_statement", "lean_module",
    "verification_status", "value_assessment", "submission_assessment",
    "future_work", "limitations", "dependencies", "judge_worker", "round",
    "ledger_link", "handoff_link", "failure_class", "strategist_decision", "next_step",
]
REGISTRY_STATUSES = {
    "IDEA", "SCOPED", "IN-SIEGE", "NEEDS-LEAN", "LEAN_VERIFIED", "PAPER_DRAFT",
    "EVALUATED", "MERGED_P2", "P1_LEMMA", "FAILED", "BLOCKED", "NEEDS_RETRY",
}
GATED_STATUSES = {"LEAN_VERIFIED", "EVALUATED", "MERGED_P2", "P1_LEMMA"}
TASK_COLUMNS = [
    "task_id", "title", "owner_role", "status", "depends_on", "round",
    "gate", "evidence_path", "needs_approval", "notes",
]
TASK_STATUSES = {"TODO", "IN-PROGRESS", "DONE", "BLOCKED", "AWAITING-DECISION", "CANCELLED"}

CANONICAL_GLOBS = [
    "paper/*.tex", "paper1/**/*.tex", "paper2/**/*.tex",
    "lean/**/*.lean", "lean/lakefile.lean", "lean/lakefile.toml", "lean/lean-toolchain",
    "lean-toolchain", "registry/results.csv", "registry/TASKS.csv",
]


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _first_line(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            s = line.strip()
            if s:
                return s.lstrip("#").strip()
    return ""


def check_ledger(root, violations):
    current = {}
    files = sorted((root / "logs" / "ledger").glob("ledger-*.jsonl"))
    n_lines = 0
    for fp in files:
        with open(fp, encoding="utf-8") as f:
            for i, raw in enumerate(f, 1):
                if not raw.strip():
                    continue
                n_lines += 1
                where = f"{fp.name}:{i}"
                try:
                    obj = json.loads(raw)
                except json.JSONDecodeError as e:
                    violations.append(f"{where}: invalid JSON ({e})")
                    continue
                missing = [k for k in LEDGER_KEYS if k not in obj]
                if missing:
                    violations.append(f"{where}: missing keys {missing}")
                    continue
                st = obj["status"]
                if st not in LEDGER_STATUSES:
                    violations.append(f"{where}: bad status {st!r}")
                fc = obj["failure_class"]
                if fc is not None and fc not in FAILURE_CLASSES:
                    violations.append(f"{where}: bad failure_class {fc!r}")
                if st in ("PROVED", "REFUTED") and not (
                    obj["checker_1_result"] == "PASS" and obj["checker_2_result"] == "PASS"
                ):
                    violations.append(f"{where}: {st} without two PASS checkers (double-check gate)")
                qid = obj["Q-ID"]
                if qid in current:
                    old = obj.get("old_status")
                    if old != current[qid]:
                        violations.append(
                            f"{where}: status change for {qid} must carry old_status={current[qid]!r} (got {old!r})"
                        )
                    if not obj.get("reason"):
                        violations.append(f"{where}: status change for {qid} without reason")
                current[qid] = st
    return current, n_lines, [p.name for p in files]


def check_registry(root, violations):
    fp = root / "registry" / "results.csv"
    rows = []
    if not fp.exists():
        violations.append("registry/results.csv missing")
        return rows
    with open(fp, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        header = next(r, [])
        if header != REGISTRY_COLUMNS:
            violations.append(f"registry/results.csv header mismatch: {header}")
            return rows
        seen = set()
        for i, row in enumerate(r, 2):
            if not any(row):
                continue
            d = dict(zip(REGISTRY_COLUMNS, row))
            rows.append(d)
            if d["ID"] in seen:
                violations.append(f"results.csv:{i}: duplicate ID {d['ID']}")
            seen.add(d["ID"])
            if d["status"] not in REGISTRY_STATUSES:
                violations.append(f"results.csv:{i}: bad status {d['status']!r}")
            if d["failure_class"] and d["failure_class"] not in FAILURE_CLASSES:
                violations.append(f"results.csv:{i}: bad failure_class {d['failure_class']!r}")
            if d["status"] in GATED_STATUSES:
                lean_log = root / "logs" / "verification" / f"LEAN-{d['ID']}.log"
                evals = list((root / "logs" / "evaluations").glob(f"EVAL-{d['ID']}-*.md"))
                ok_eval = any("VERDICT: PASS" in e.read_text(encoding="utf-8", errors="replace") for e in evals)
                if not lean_log.exists():
                    violations.append(f"results.csv:{i}: {d['ID']} status {d['status']} without {lean_log.name} (Default-FAIL)")
                if not ok_eval:
                    violations.append(f"results.csv:{i}: {d['ID']} status {d['status']} without fresh-evaluator PASS (Default-FAIL)")
    return rows


def check_tasks(root, violations):
    fp = root / "registry" / "TASKS.csv"
    if not fp.exists():
        violations.append("registry/TASKS.csv missing")
        return 0
    with open(fp, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        header = next(r, [])
        if header != TASK_COLUMNS:
            violations.append(f"registry/TASKS.csv header mismatch: {header}")
            return 0
        n = 0
        for i, row in enumerate(r, 2):
            if not any(row):
                continue
            n += 1
            d = dict(zip(TASK_COLUMNS, row))
            if d["status"] not in TASK_STATUSES:
                violations.append(f"TASKS.csv:{i}: bad status {d['status']!r}")
    return n


def check_headers(root, violations):
    logs = root / "logs"
    targets = list(logs.rglob("*.md")) + list((logs / "verification").glob("*.log"))
    for fp in targets:
        if _first_line(fp) != HEADER:
            violations.append(f"missing LOG-ONLY header: {fp.relative_to(root)}")
    return len(targets)


def cmd_check(root, rnd=None):
    v = []
    current, n_lines, files = check_ledger(root, v)
    rows = check_registry(root, v)
    n_tasks = check_tasks(root, v)
    n_hdr = check_headers(root, v)
    out = {
        "verdict": "PASS" if not v else "FAIL",
        "violations": v,
        "ledger_files": files,
        "ledger_lines": n_lines,
        "current_status": current,
        "registry_rows": len(rows),
        "registry_status_counts": {s: sum(1 for r in rows if r["status"] == s) for s in sorted({r["status"] for r in rows})},
        "tasks": n_tasks,
        "header_checked_files": n_hdr,
        "round": rnd,
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def _canonical_files(root):
    seen = set()
    for g in CANONICAL_GLOBS:
        for p in root.glob(g):
            if p.is_file():
                seen.add(p)
    return sorted(seen)


def cmd_snapshot(root, rnd, post=False):
    manifest = {str(p.relative_to(root)).replace("\\", "/"): _sha(p) for p in _canonical_files(root)}
    out = root / "logs" / "verification" / f"CANON-{int(rnd):03d}-{'post' if post else 'pre'}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"round": rnd, "kind": "post" if post else "pre", "files": manifest}, indent=1), encoding="utf-8")
    print(json.dumps({"written": str(out.relative_to(root)), "files": len(manifest)}))
    return manifest


def cmd_verify(root, rnd):
    base = root / "logs" / "verification"
    pre = json.loads((base / f"CANON-{int(rnd):03d}-pre.json").read_text(encoding="utf-8"))["files"]
    post = json.loads((base / f"CANON-{int(rnd):03d}-post.json").read_text(encoding="utf-8"))["files"]
    changed = sorted(k for k in set(pre) | set(post) if pre.get(k) != post.get(k))
    out = {"verdict": "UNCHANGED" if not changed else "CHANGED", "changed": changed}
    print(json.dumps(out, indent=1))
    return out


def main(argv, root=None):
    root = Path(root) if root else Path.cwd()
    if not argv:
        print(__doc__ if "__doc__" in globals() else "usage: check | snapshot | verify-canonical")
        return 2
    cmd = argv[0]
    rnd = None
    if "--round" in argv:
        rnd = argv[argv.index("--round") + 1]
    if cmd == "check":
        return 0 if cmd_check(root, rnd)["verdict"] == "PASS" else 1
    if cmd == "snapshot":
        cmd_snapshot(root, rnd, post="--post" in argv)
        return 0
    if cmd == "verify-canonical":
        return 0 if cmd_verify(root, rnd)["verdict"] == "UNCHANGED" else 1
    print(f"unknown command {cmd!r}")
    return 2


if globals().get("__name__") == "__main__":
    sys.exit(main(sys.argv[1:]))
