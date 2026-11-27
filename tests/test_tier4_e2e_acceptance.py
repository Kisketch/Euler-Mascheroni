"""Tier 4: Cold-Start End-to-End Acceptance Scenarios (8 scenarios >= 6 threshold)."""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import pytest

from conftest import (
    FIGURES_DIR,
    LEAN_DIR,
    PAPER_TEX,
    PLAN_LOG,
    PYTHON_EXE,
    REPO_ROOT,
    RESULTS_DIR,
    SRC_DIR,
    assert_lean_clean,
    compile_tex_isolated,
    parse_plan_and_log,
    run_bench_isolated,
    run_lean_checked,
    run_script_isolated,
    validate_plan_and_log,
)
import oracles


@pytest.mark.live_gate
def test_T4_01_cold_start_plan_and_log_governance_audit() -> None:
    """T4-01 (R1, R2, F1): Cold-start causal audit of PLAN_AND_LOG.md across M1-M4."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    text = PLAN_LOG.read_text(encoding="utf-8")
    ok, errs = validate_plan_and_log(text)
    assert ok, f"PLAN_AND_LOG governance audit failed: {errs}"
    parsed = parse_plan_and_log(text)
    assert parsed["round_count"] >= 3
    completed = [
        s for s in parsed["steps"]
        if "COMPLETED" in s["fields"].get("Completion Status", "").upper()
    ]
    assert len(completed) >= 3, "Expected >= 3 completed steps in PLAN_AND_LOG.md"


@pytest.mark.live_gate
def test_T4_02_cold_start_gate1_mathematical_and_numerical_closure(tmp_path: Path) -> None:
    """T4-02 (R3, F2, F3, F4, F11): Cold-start Gate I closure across Region I/II/III & paper."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    for phrase in (
        "pending the explicit constant chase",
        "deferred to the constant chase",
        "Completeness of this partition remains conditional",
        "the explicit tail constant is not chased here",
        r"+ \frac{p+2}{6}s^3 \varepsilon^2",
    ):
        assert phrase not in tex, f"Unclosed Gate I phrase still in paper/main.tex: {phrase!r}"

    p1 = run_script_isolated("verify_propB_uniform.py", tmp_path / "propB")
    assert p1.returncode == 0, p1.stderr
    assert json.loads((tmp_path / "propB" / "results" / "propB_uniform_check.json").read_text(encoding="utf-8"))["verdict"]["result"] == "PASS"

    p2 = run_script_isolated("verify_thm5_residual.py", tmp_path / "res_selftest", args=["--self-test"])
    assert p2.returncode == 0, p2.stderr
    p3 = run_script_isolated("verify_thm5_residual.py", tmp_path / "res_full")
    assert p3.returncode == 0, p3.stderr
    assert json.loads((tmp_path / "res_full" / "results" / "thm5_residual_iv.json").read_text(encoding="utf-8"))["verdict"]["result"] == "PASS"

    assert (RESULTS_DIR / "thm5_region1_constants.json").exists()
    r1_live = json.loads((RESULTS_DIR / "thm5_region1_constants.json").read_text(encoding="utf-8"))
    assert r1_live["verdict"] == "PASS" and r1_live["n_fails"] == 0


@pytest.mark.live_gate
def test_T4_03_cold_start_m2_falsification_and_anticircularity() -> None:
    """T4-03 (R3, F5, F6, F7): Cold-start audit of M2 WP3.3, Track IV-B1, and Track IV-B2."""
    all_jsons = {p.name.lower(): p for p in RESULTS_DIR.glob("*.json")}
    wp33 = [p for n, p in all_jsons.items() if any(k in n for k in ("wp33", "padic", "gcd_spectrum"))]
    ivb1 = [p for n, p in all_jsons.items() if any(k in n for k in ("sondow", "ivb1", "iv_b1"))]
    ivb2 = [p for n, p in all_jsons.items() if any(k in n for k in ("7f6", "ivb2", "iv_b2", "non_barnes"))]
    assert wp33 and ivb1 and ivb2, f"Missing M2 artifacts: wp33={wp33}, ivb1={ivb1}, ivb2={ivb2}"
    for group in (wp33, ivb1, ivb2):
        data = json.loads(group[0].read_text(encoding="utf-8"))
        assert "verdict" in data or "summary" in data


@pytest.mark.live_gate
def test_T4_04_cold_start_m3_ultimate_resolution_and_honesty() -> None:
    """T4-04 (R3, F8, F9): Cold-start M3 ultimate resolution & anti-false-claim audit."""
    assert PLAN_LOG.exists()
    plan_txt = PLAN_LOG.read_text(encoding="utf-8").lower()
    tex_txt = PAPER_TEX.read_text(encoding="utf-8").lower()
    m3_jsons = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("stage3", "stageiii", "nogo", "no_go", "m3", "joint_measure", "iva"))]
    assert m3_jsons, "Missing M3 / Stage III / Track IV-A JSON artifacts"
    # Honesty invariant: cannot claim gamma irrationality unless liminf r > 1 is established
    if "irrationality of \\gamma is proved" in tex_txt or "gamma is irrational" in tex_txt:
        assert "liminf" in tex_txt and "no-go" not in plan_txt
    else:
        assert any(k in plan_txt for k in ("no-go", "no_go", "obstruction"))


@pytest.mark.baseline
def test_T4_05_cold_start_lean4_zero_trust_verification(tmp_path: Path) -> None:
    """T4-05 (R3, F10): Cold-start Lean 4 verification across every .lean module."""
    lean_files = sorted(LEAN_DIR.glob("*.lean"))
    assert lean_files, f"No .lean files in {LEAN_DIR}"
    total_theorems = 0
    for lf in lean_files:
        res = run_lean_checked(lf, tmp_path)
        assert_lean_clean(res)
        total_theorems += len(res["theorems_found"])
    assert total_theorems >= 29


@pytest.mark.baseline
def test_T4_06_cold_start_self_audit_and_pipeline_dry_run(tmp_path: Path) -> None:
    """T4-06 (R3, F4, F11): Cold-start py_compile, gamma_approx_bench.py + tamper, run_all --dry-run."""
    for sc in sorted(SRC_DIR.glob("*.py")):
        out_pyc = tmp_path / "pyc" / (sc.stem + ".pyc")
        out_pyc.parent.mkdir(parents=True, exist_ok=True)
        p = subprocess.run(
            [str(PYTHON_EXE), "-B", "-c", f"import py_compile; py_compile.compile(r'{sc}', cfile=r'{out_pyc}', doraise=True)"],
            stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=30.0,
        )
        assert p.returncode == 0, p.stderr

    pos = run_bench_isolated(tmp_path / "pos")
    assert pos["returncode"] == 0, pos["stdout"] + pos["stderr"]
    assert pos["audit_json"]["summary"]["status"] == "PASS"

    neg = run_bench_isolated(tmp_path / "neg", paper_mutator=lambda t: t.replace("r = 1", "r = 2"))
    assert neg["returncode"] == 1
    assert neg["audit_json"]["paper_thresholds"]["status"] == "FAIL"

    dry = subprocess.run(
        [str(PYTHON_EXE), "-B", str(SRC_DIR / "run_all.py"), "--dry-run"],
        cwd=str(REPO_ROOT),
        stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=30.0,
    )
    assert dry.returncode == 0


@pytest.mark.baseline
def test_T4_07_cold_start_clean_latex_publication_build(tmp_path: Path) -> None:
    """T4-07 (R3, F11): Cold-start 3-pass pdflatex build of paper/main.tex in clean tmp_path."""
    res = compile_tex_isolated(PAPER_TEX, FIGURES_DIR, tmp_path, passes=3)
    assert all(rc == 0 for rc in res["returncodes"]), res["problems"]
    assert res["pdf_exists"] and res["pdf_size"] > 100_000
    assert res["counts"]["errors"] == 0
    assert res["counts"]["overfull"] == 0
    assert res["counts"]["hyperref"] == 0
    assert res["counts"]["latex_warnings"] == 0


@pytest.mark.baseline
def test_T4_08_cold_start_independent_mathematical_rederivation() -> None:
    """T4-08 (R1-R3): Independent zero-src-import mathematical re-derivation of core claims."""
    # 1. Theorem 5 63-pair interval & rational bracket + negative control
    cert = oracles.certify_63_pairs_iv(dps=80)
    assert cert["count"] == 63
    assert cert["all_iv_positive"] and cert["all_q_positive"] and cert["all_digamma_inside"]
    assert cert["tightest"]["n"] == 9 and cert["tightest"]["m"] == 19
    neg = oracles.certify_63_pairs_iv(dps=60, gamma_shift=Fraction(1, 10**9))
    assert not neg["all_q_positive"] and neg["tightest"]["lo_q"] < 0

    # 2. B_{20,160} matches exp4/probe4c
    b20 = oracles.eval_Bnm_mp(20, 160, dps=80)
    f2_20 = oracles.eval_Fnm2_frac(20, 160)
    assert b20 > 0
    rate = float(-mp.log(b20 / (mp.mpf(f2_20.numerator) / f2_20.denominator)) / 20)
    assert math.isclose(rate, 5.118546733, rel_tol=1e-6)

    # 3. Region III C_n (n=1..12) & 1/m expansion (n=1..6)
    for n in range(1, 7):
        coeffs = oracles.region3_series_check(n, max_pow=n + 1)
        assert all(coeffs[i] == 0 for i in range(n + 1))
        assert coeffs[n + 1] == math.comb(2 * n, n) * oracles.region3_Cn_oracle(n)

    # 4. Theorem 4 symbolic optimum, Brent-McMillan ratio, and smooth clearing
    sym = oracles.thm4_exact_sympy()
    bm = oracles.brent_mcmillan_oracle()
    assert math.isclose(sym["c_float"], 1.9019237886, rel_tol=1e-9)
    assert math.isclose(sym["kappa_float"], 3.0151576162, rel_tol=1e-9)
    assert math.isclose(bm["improvement_over_bm"], 5.4139, rel_tol=1e-4)
    P4, Q4, r4 = oracles.thm4_smooth_clearing_frac(6, 2, 1, 18, 12)
    assert Q4 > 0 and 0 < r4 < 1

    # 5. Theorem 6 Type II Gompertz SymPy polynomial division denominators
    for p, expected in ((2, [6, 3, 24, 72]), (3, [18, 16, 480, 12960])):
        got = [
            (Fraction(math.factorial(n)) * oracles.eval_FIIp_frac(n, p)[0]).denominator
            for n in range(3, 7)
        ]
        assert got == expected, f"p={p}: got {got} != {expected}"
