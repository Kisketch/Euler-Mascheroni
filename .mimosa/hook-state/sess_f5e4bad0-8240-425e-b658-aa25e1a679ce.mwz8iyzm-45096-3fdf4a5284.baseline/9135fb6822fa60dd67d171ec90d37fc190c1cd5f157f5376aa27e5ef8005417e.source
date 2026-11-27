#!/usr/bin/env python3
"""gamma-approx-bench -- self-audit mode (Stage V, Task 7).

Read-only auditor for the five frozen experiment outputs of this project.
It never re-runs, edits or regenerates ``src/exp*.py`` or ``results/exp*``;
it only loads ``results/exp1..exp5*.json`` and ``results/*.csv`` is not
touched.  The single file written is ``results/bench_self_audit.json``.

Three checks, with thresholds *quoted from* ``paper/main.tex``:

1. ``denominator``  -- the clearing denominators asserted in
   Theorem "Dual Type II Gompertz Obstruction" (paper L335) and the exact
   non-trivial denominators listed in paper L857:
   ``n! F2 in Z`` (all p), ``n!^p F1 in Z`` (all p), ``n! F1 in Z`` for
   p in {0,1}, and
   p=2: n=3,4,5,6 -> 6, 3, 24, 72; p=3: n=3,4,5,6 -> 18, 16, 480, 12960.

2. ``gcd``          -- paper L337: ``ln gcd(P_n,Q_n) / ln Q_n <= 0.22`` for
   n <= 18, and paper L863: fraction stays in ``[0.035, 0.219]``.

3. ``r_fit``        -- definitional consistency of
   ``r(n) = -ln|x - P/Q| / ln Q`` plus the paper's irrationality barrier
   ``r < 1`` (paper L863 / Fig. 4 caption).  The pre-asymptotic
   ``comparison_table`` row of exp4 is excluded from the barrier test
   because paper L365 explicitly declares those entries artifacts of a
   leading-formula evaluation, not finite-n saddle values.

A fourth, non-numeric gate, ``paper_thresholds``, asserts that the literals
above are still present in ``paper/main.tex``; if the manuscript changes a
threshold, this self-audit FAILs instead of silently using a stale number.

Exit status: 0 iff every check passes, 1 otherwise.

Usage
-----
    py -3 src/gamma_approx_bench.py
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
PAPER_TEX = ROOT / "paper" / "main.tex"
OUT_JSON = RESULTS / "bench_self_audit.json"

# --------------------------------------------------------------------------- #
# thresholds -- every numeric literal carries its paper provenance
# --------------------------------------------------------------------------- #
GCD_CAP = 0.22          # paper/main.tex L337, L863  ("<= 0.22", "n <= 18")
GCD_FLOOR = 0.035       # paper/main.tex L863          ("[0.035, 0.219]")
R_BARRIER = 1.0         # paper/main.tex L863, Fig. 4  (irrationality threshold)

# p -> {n -> denominator of n! * F_{n;1}^{(II|p)} when it is not 1}
DENOM_EXPECTED: dict[int, dict[int, int]] = {
    2: {3: 6, 4: 3, 5: 24, 6: 72},
    3: {3: 18, 4: 16, 5: 480, 6: 12960},
}

PAPER_LITERALS = [
    ("0.22", "gcd cap"),
    ("[0.035, 0.219]", "gcd observed range"),
    ("6, 3, 24, 72", "p=2 non-trivial denominators"),
    ("18, 16, 480, 12960", "p=3 non-trivial denominators"),
    ("r = 1", "irrationality barrier"),
]

INPUT_FILES = {
    "exp1": "exp1_wva_correction.json",
    "exp2": "exp2_polylog_scaling.json",
    "exp3": "exp3_scaled_argument.json",
    "exp4": "exp4_gaussian_peaked_record.json",
    "exp5": "exp5_gompertz_barriers.json",
}

TOL_RECOMP = 1e-9       # full-precision JSON floats
TOL_ROUNDED = 1e-4      # 6-decimal rounded fields in exp1 clearing_checks


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def load_json(name: str) -> dict[str, Any]:
    path = RESULTS / name
    if not path.exists():
        raise FileNotFoundError(f"missing input: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Check:
    def __init__(self, key: str, title: str, threshold: str, source: str) -> None:
        self.key = key
        self.title = title
        self.threshold = threshold
        self.source = source
        self.failures: list[str] = []
        self.observations: dict[str, Any] = {}
        self.rows_checked = 0

    def fail(self, message: str) -> None:
        self.failures.append(message)

    def require(self, condition: bool, message: str) -> None:
        if not condition:
            self.fail(message)

    def to_dict(self) -> dict[str, Any]:
        return {
            "check": self.key,
            "title": self.title,
            "status": "PASS" if not self.failures else "FAIL",
            "threshold": self.threshold,
            "threshold_source": self.source,
            "rows_checked": self.rows_checked,
            "observations": self.observations,
            "failures": self.failures,
        }


def close(a: float, b: float, tol: float) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# --------------------------------------------------------------------------- #
# check 1: denominators
# --------------------------------------------------------------------------- #
def check_denominators(exp2: dict, exp4: dict, exp5: dict) -> Check:
    c = Check(
        "denominator",
        "clearing denominators of n! F2, n! F1 and n!^p F1",
        "n!F2 in Z (all p); n!^p F1 in Z (all p); n!F1 in Z for p in {0,1}; "
        "explicit p=2/3 denominator tables",
        "paper/main.tex L335, L857",
    )

    rows = exp5.get("denom_rows", [])
    c.observations["exp5_denom_rows"] = len(rows)
    c.require(len(rows) > 0, "exp5 denom_rows is empty")
    for row in rows:
        c.rows_checked += 1
        p, n = int(row["p"]), int(row["n"])
        tag = f"exp5 denom p={p} n={n}"
        c.require(bool(row.get("nfact_F2_int")), f"{tag}: n! * F2 not integral")
        c.require(bool(row.get("nfact_p_F1_int")), f"{tag}: n!^p * F1 not integral")
        if p in (0, 1):
            c.require(
                int(row.get("nfact_F1_den", -1)) == 1,
                f"{tag}: n! * F1 should be integral for p in {{0,1}}, "
                f"got denominator {row.get('nfact_F1_den')}",
            )
        if p >= 2 and n >= 3:
            c.require(
                int(row.get("nfact_F1_den", 0)) > 1,
                f"{tag}: expected a non-trivial denominator for p >= 2",
            )

    # exact denominators explicitly printed in the paper
    by_pn = {(int(r["p"]), int(r["n"])): int(r["nfact_F1_den"]) for r in rows}
    for p, table in DENOM_EXPECTED.items():
        for n, expected in table.items():
            c.rows_checked += 1
            actual = by_pn.get((p, n))
            c.require(
                actual == expected,
                f"exp5 denom p={p} n={n}: paper declares {expected}, data has {actual}",
            )

    # exp2 / exp4 boolean clearing certificates
    for row in exp2.get("thm3_clearing", []):
        c.rows_checked += 1
        c.require(
            bool(row.get("cleared")),
            f"exp2 thm3_clearing n={row.get('n')} m={row.get('m')} p={row.get('p')}: not cleared",
        )
    for row in exp4.get("clearing_checks", []):
        c.rows_checked += 1
        tag = f"exp4 clearing n={row.get('n')} k={row.get('k')}"
        c.require(bool(row.get("refined_scale_OK")), f"{tag}: refined scale not integral")
        c.require(bool(row.get("strict_upper_approx")), f"{tag}: strict upper approximation failed")

    c.observations["exp1_exp3_note"] = (
        "exp1/exp3 expose no boolean denominator flag; their clearing claims are "
        "carried by the recorded ln Q and by the theorem text, not re-derived here"
    )
    return c


# --------------------------------------------------------------------------- #
# check 2: GCD
# --------------------------------------------------------------------------- #
def check_gcd(exp1: dict, exp5: dict) -> Check:
    c = Check(
        "gcd",
        "prime-factor cancellation is bounded away from 1",
        f"ln gcd / ln Q <= {GCD_CAP} for n <= 18; observed range >= {GCD_FLOOR}",
        "paper/main.tex L337, L863",
    )

    audit = exp5.get("gcd_audit", [])
    c.observations["exp5_gcd_rows"] = len(audit)
    c.require(len(audit) > 0, "exp5 gcd_audit is empty")
    fracs: list[float] = []
    for row in audit:
        c.rows_checked += 1
        frac = float(row["gcd_frac"])
        fracs.append(frac)
        tag = f"exp5 gcd {row.get('family')} n={row.get('n')}"
        c.require(
            close(frac, row["ln_gcd"] / row["ln_Q_raw"], TOL_RECOMP),
            f"{tag}: gcd_frac != ln_gcd / ln_Q_raw",
        )
        c.require(frac <= GCD_CAP, f"{tag}: gcd fraction {frac:.6f} exceeds paper cap {GCD_CAP}")
        c.require(frac >= GCD_FLOOR, f"{tag}: gcd fraction {frac:.6f} below paper floor {GCD_FLOOR}")
        c.require(int(row.get("n", 0)) <= 18, f"{tag}: outside the paper's n <= 18 scope")

    if fracs:
        c.observations["exp5_gcd_max"] = round(max(fracs), 12)
        c.observations["exp5_gcd_min"] = round(min(fracs), 12)

    clearing = exp1.get("clearing_checks", [])
    c.observations["exp1_clearing_rows"] = len(clearing)
    exp1_fracs: list[float] = []
    for row in clearing:
        c.rows_checked += 1
        frac = float(row["gcd_ratio"])
        exp1_fracs.append(frac)
        tag = f"exp1 clearing p={row.get('p')} n={row.get('n')}"
        c.require(
            close(frac, row["log_gcd"] / row["log_Q_raw"], TOL_ROUNDED),
            f"{tag}: gcd_ratio != log_gcd / log_Q_raw",
        )
        c.require(frac <= GCD_CAP, f"{tag}: gcd ratio {frac:.6f} exceeds paper cap {GCD_CAP}")

    if exp1_fracs:
        c.observations["exp1_gcd_max"] = round(max(exp1_fracs), 12)
        c.observations["exp1_gcd_min"] = round(min(exp1_fracs), 12)
    return c


# --------------------------------------------------------------------------- #
# check 3: r(n) definition + barrier
# --------------------------------------------------------------------------- #
def check_r_fit(exp1: dict, exp2: dict, exp3: dict, exp4: dict, exp5: dict) -> Check:
    c = Check(
        "r_fit",
        "r(n) = -ln|dist| / ln Q is self-consistent and stays below 1",
        f"all finite-n r(n) < {R_BARRIER}; recomputed r matches stored r",
        "paper/main.tex L64 (definition), L863 (barrier), L365 (comparison-table caveat)",
    )

    r_values: list[tuple[str, float]] = []

    # exp1: primitive -ln|dist| is normalised away in the JSON, so only the
    # asymptotic-law identities and the barrier can be audited here.
    for row in exp1.get("asymptotics", []):
        c.rows_checked += 1
        r = float(row["r_n"])
        tag = f"exp1 asym p={row['p']} n={row['n']}"
        r_values.append((tag, r))
        c.require(r < R_BARRIER, f"{tag}: r={r:.6f} breaches r < 1")
        scaled = r * (row["n"] ** (1.0 / row["a"])) * math.log(row["n"])
        c.require(close(scaled, row["r_scaled"], TOL_RECOMP), f"{tag}: r_scaled identity broken")
        th = row["a"] * (1.0 - math.cos(2.0 * math.pi / row["a"]))
        c.require(close(th, row["th_r_scaled"], TOL_RECOMP), f"{tag}: th_r_scaled formula broken")

    # exp2
    for key in ("thm2_direct", "thm3_direct"):
        for row in exp2.get(key, []):
            c.rows_checked += 1
            r = float(row["r"])
            tag = f"exp2 {key} n={row['n']}"
            r_values.append((tag, r))
            rec = row["neg_ln_dist"] / row["ln_Q"]
            c.require(close(r, rec, TOL_RECOMP), f"{tag}: r != neg_ln_dist / ln_Q")
            c.require(r < R_BARRIER, f"{tag}: r={r:.6f} breaches r < 1")

    # exp3
    for key in ("exact_rational_rows", "high_n_rows"):
        for row in exp3.get(key, []):
            c.rows_checked += 1
            r = float(row["r"])
            tag = f"exp3 {key} n={row['n']}"
            r_values.append((tag, r))
            if "neg_ln_dist" in row:
                rec = row["neg_ln_dist"] / row["ln_Q"]
            else:
                rec = row["neg_ln_dist_per_n"] * row["n"] / row["ln_Q"]
            c.require(close(r, rec, TOL_RECOMP), f"{tag}: r != neg_ln_dist / ln_Q")
            c.require(r < R_BARRIER, f"{tag}: r={r:.6f} breaches r < 1")

    # exp4: clearing rows carry both raw and reduced denominators
    for row in exp4.get("clearing_checks", []):
        c.rows_checked += 1
        tag = f"exp4 clearing n={row['n']} k={row['k']}"
        for field, denom in (("r_raw", "lnQ_raw"), ("r_red", "lnQ_red")):
            r = float(row[field])
            r_values.append((f"{tag} {field}", r))
            rec = row["neg_ln_dist"] / row[denom]
            c.require(close(r, rec, TOL_RECOMP), f"{tag}: {field} != neg_ln_dist / {denom}")
            c.require(r < R_BARRIER, f"{tag}: {field}={r:.6f} breaches r < 1")
    for row in exp4.get("record_regime", []):
        c.rows_checked += 1
        r = float(row["r"])
        tag = f"exp4 record_regime n={row['n']} k={row['k']}"
        r_values.append((tag, r))
        c.require(r < R_BARRIER, f"{tag}: r={r:.6f} breaches r < 1")
    c.observations["exp4_comparison_table"] = (
        "excluded from the barrier test: paper L365 declares these values a "
        "pre-asymptotic evaluation of the leading formula, not finite-n saddles"
    )

    # exp5: Gompertz Type II; -ln|dist|/n^((a-1)/a) is exported, so r is
    # reconstructed before comparison.
    for row in exp5.get("gompertz_asymp", []):
        c.rows_checked += 1
        a, n = float(row["a"]), int(row["n"])
        tag = f"exp5 gompertz_asymp p={row['p']} n={n}"
        r = float(row["r_n"])
        r_values.append((tag, r))
        neg_ln_dist = row["neg_ln_dist_norm"] * (n ** ((a - 1.0) / a))
        c.require(close(r, neg_ln_dist / row["ln_Q"], TOL_RECOMP),
                  f"{tag}: r != reconstructed neg_ln_dist / ln_Q")
        c.require(r < R_BARRIER, f"{tag}: r={r:.6f} breaches r < 1")
        scaled = r * (n ** (1.0 / a)) * math.log(n)
        c.require(close(scaled, row["r_scaled"], TOL_RECOMP), f"{tag}: r_scaled identity broken")
        th = a * (1.0 - math.cos(2.0 * math.pi / a)) / max(1.0, float(row["p"]))
        c.require(close(th, row["th_r_scaled"], TOL_RECOMP), f"{tag}: th_r_scaled formula broken")

    for row in exp5.get("gompertz_polylog", []):
        c.rows_checked += 1
        r = float(row["r"])
        tag = f"exp5 gompertz_polylog alpha={row['alpha']} n={row['n']}"
        r_values.append((tag, r))
        c.require(r < R_BARRIER, f"{tag}: r={r:.6f} breaches r < 1")

    if r_values:
        top_tag, top_r = max(r_values, key=lambda item: item[1])
        c.observations["rows_with_r"] = len(r_values)
        c.observations["max_r"] = round(top_r, 12)
        c.observations["max_r_source"] = top_tag
    else:
        c.fail("no r(n) values found in exp1-5")
    return c


# --------------------------------------------------------------------------- #
# threshold provenance gate
# --------------------------------------------------------------------------- #
def audit_paper_thresholds(text: str) -> dict[str, Any]:
    lines = text.splitlines()

    def line_of(needle: str) -> int | None:
        for idx, line in enumerate(lines, start=1):
            if needle in line:
                return idx
        return None

    entries = []
    for literal, meaning in PAPER_LITERALS:
        entries.append(
            {
                "literal": literal,
                "meaning": meaning,
                "present": literal in text,
                "line": line_of(literal),
            }
        )
    ok = all(entry["present"] for entry in entries)
    return {
        "status": "PASS" if ok else "FAIL",
        "source": "paper/main.tex",
        "entries": entries,
        "failures": [
            f"paper no longer states {entry['literal']!r} ({entry['meaning']})"
            for entry in entries
            if not entry["present"]
        ],
    }


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    print("[gamma-approx-bench] self-audit mode (read-only: results/exp1..exp5)")
    print(f"  root : {ROOT}")

    missing = [name for name in INPUT_FILES.values() if not (RESULTS / name).exists()]
    if missing:
        print(f"  FAIL: missing inputs: {', '.join(missing)}")
        return 1
    if not PAPER_TEX.exists():
        print(f"  FAIL: missing {PAPER_TEX}")
        return 1

    exp1 = load_json(INPUT_FILES["exp1"])
    exp2 = load_json(INPUT_FILES["exp2"])
    exp3 = load_json(INPUT_FILES["exp3"])
    exp4 = load_json(INPUT_FILES["exp4"])
    exp5 = load_json(INPUT_FILES["exp5"])

    checks = [
        check_denominators(exp2, exp4, exp5),
        check_gcd(exp1, exp5),
        check_r_fit(exp1, exp2, exp3, exp4, exp5),
    ]
    paper = audit_paper_thresholds(PAPER_TEX.read_text(encoding="utf-8"))

    all_ok = all(not c.failures for c in checks) and paper["status"] == "PASS"

    for c in checks:
        print(
            f"  [{'ok' if not c.failures else 'FAIL'}] {c.key:<12} "
            f"{c.rows_checked:4d} rows | {c.title}"
        )
        for failure in c.failures[:10]:
            print(f"       ! {failure}")
        if len(c.failures) > 10:
            print(f"       ! ... {len(c.failures) - 10} more")
    print(f"  [{'ok' if paper['status'] == 'PASS' else 'FAIL'}] paper_thresholds  "
          f"{sum(1 for e in paper['entries'] if e['present'])}/{len(paper['entries'])} literals")
    for failure in paper["failures"]:
        print(f"       ! {failure}")

    payload = {
        "tool": "src/gamma_approx_bench.py",
        "mode": "self-audit",
        "scope": "reads results/exp1..exp5 + paper/main.tex only; writes this file only",
        "inputs": {
            key: {
                "path": f"results/{name}",
                "sha256": sha256(RESULTS / name),
            }
            for key, name in INPUT_FILES.items()
        },
        "paper": {"path": "paper/main.tex", "sha256": sha256(PAPER_TEX)},
        "thresholds": {
            "gcd_cap": GCD_CAP,
            "gcd_floor": GCD_FLOOR,
            "r_barrier": R_BARRIER,
            "denominator_expected": {str(p): {str(n): d for n, d in t.items()} for p, t in DENOM_EXPECTED.items()},
        },
        "paper_thresholds": paper,
        "checks": [c.to_dict() for c in checks],
        "summary": {
            "status": "PASS" if all_ok else "FAIL",
            "checks_run": len(checks),
            "checks_failed": sum(1 for c in checks if c.failures),
            "paper_thresholds_status": paper["status"],
            "rows_checked": sum(c.rows_checked for c in checks),
        },
    }

    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  wrote : {OUT_JSON}")
    print(f"RESULT: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
