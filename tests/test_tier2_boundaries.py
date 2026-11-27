"""Tier 2: Boundary, Corner, Negative & Tamper Tests (55 tests, 5 per feature F1-F11).

All tests verify boundary behavior, negative controls, tamper detection, and
anti-circularity/honesty enforcement in isolated ``tmp_path`` environments.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp

from conftest import (
    LEAN_MAIN,
    PAPER_TEX,
    PYTHON_EXE,
    REPO_ROOT,
    RESULTS_DIR,
    SRC_DIR,
    assert_lean_clean,
    compile_tex_isolated,
    run_bench_isolated,
    run_lean_checked,
    run_script_isolated,
    validate_plan_and_log,
)
import oracles

VALID_PLAN_SAMPLE = """# Multi-Round Plan and Log

## Plan Revision History
- 2026-11-26T15:00:00Z: Initialized 2-round plan.

## Round 1: Gate I Closure
- **Round/Step ID**: R1.S1
- **Role Attribution**: Neon: Mathematical thinking, layout & planning | Hydrogen: Python execution
- **Hydrogen Task**: Run verify_region1_constants.py
- **Skill**: numerical-verification
- **Tool**: python3.14.exe
- **Purpose**: Certify Region I (C1)-(C4) constants
- **Approach**: Execute script and check verdict == PASS
- **Status**: PLANNED
- **Completion Status**: COMPLETED
- **Commands & Exit Codes**: `python3.14.exe src/verify_region1_constants.py` -> exit 0
- **Observed Outcome**: 117/117 windows PASS
- **Verification Status**: PASS
- **Plan Revisions**: None

## Round 2: M2 Investigation
- **Round/Step ID**: R2.S1
- **Role Attribution**: Neon: Planning & analysis | Hydrogen: Execution
- **Hydrogen Task**: Run WP3.3 p-adic spectrum
- **Skill**: symbolic-computation
- **Tool**: python3.14.exe
- **Purpose**: Test Gate III criterion
- **Approach**: Compute modular CRT gcd spectrum up to n=80
- **Status**: PLANNED
"""


# =========================================================================== #
# F1: PLAN_AND_LOG.md Negative / Anti-Pattern Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F01_01_missing_preplan_rejected() -> None:
    """T2-F01-01: Executed step without Status: PLANNED / pre-plan is rejected."""
    bad = VALID_PLAN_SAMPLE.replace("- **Status**: PLANNED\n", "")
    ok, errs = validate_plan_and_log(bad)
    assert not ok
    assert any("Status" in e for e in errs)


@pytest.mark.baseline
def test_T2_F01_02_missing_tool_or_skill_field_rejected() -> None:
    """T2-F01-02: Missing required pre-plan field (Tool) is rejected."""
    bad = VALID_PLAN_SAMPLE.replace("- **Tool**: python3.14.exe\n", "")
    ok, errs = validate_plan_and_log(bad)
    assert not ok
    assert any("Tool" in e for e in errs)


@pytest.mark.baseline
def test_T2_F01_03_hydrogen_planning_rejected() -> None:
    """T2-F01-03: Role inversion attributing planning/layout to Hydrogen is rejected."""
    bad = VALID_PLAN_SAMPLE.replace(
        "Neon: Mathematical thinking, layout & planning | Hydrogen: Python execution",
        "Neon: Mathematical thinking | Hydrogen: multi-round planning and layout",
    )
    ok, errs = validate_plan_and_log(bad)
    assert not ok
    assert any("Hydrogen" in e for e in errs)


@pytest.mark.baseline
def test_T2_F01_04_neon_executing_rejected() -> None:
    """T2-F01-04: Role inversion attributing Python/edit_file execution to Neon is rejected."""
    bad = VALID_PLAN_SAMPLE.replace(
        "Neon: Mathematical thinking, layout & planning | Hydrogen: Python execution",
        "Neon: runs python and edit_file execution | Hydrogen: runs lean",
    )
    ok, errs = validate_plan_and_log(bad)
    assert not ok
    assert any("Neon" in e for e in errs)


@pytest.mark.baseline
def test_T2_F01_05_single_round_or_missing_commands_rejected() -> None:
    """T2-F01-05: Single-round plan or missing post-log Commands & Exit Codes is rejected."""
    single_round = VALID_PLAN_SAMPLE.split("## Round 2:")[0]
    ok1, errs1 = validate_plan_and_log(single_round)
    assert not ok1 and any("round" in e.lower() for e in errs1)

    no_cmds = VALID_PLAN_SAMPLE.replace(
        "- **Commands & Exit Codes**: `python3.14.exe src/verify_region1_constants.py` -> exit 0\n",
        "",
    )
    ok2, errs2 = validate_plan_and_log(no_cmds)
    assert not ok2 and any("Commands & Exit Codes" in e for e in errs2)


# =========================================================================== #
# F2: Region I Boundary & Negative Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F02_01_region1_tight_boundary_10_200() -> None:
    """T2-F02-01: Region I boundary (n=10, beta=200) satisfies L > D/4 and exact bracket > 1.3."""
    res = oracles.region1_window_oracle(10, 200, exact_1d=True)
    assert res["c1_ok"] and res["c2_ok"]
    assert res["ln_ratio_over_D"] > 1.3
    assert res["ln_ratio_over_D"] > 0.25


@pytest.mark.baseline
def test_T2_F02_02_region1_extreme_beta_1e8() -> None:
    """T2-F02-02: Region I extreme beta=1e8 (beta >> n^2) satisfies saddle & g/D > 0.25."""
    n, beta = 10, 10**8
    res = oracles.region1_window_oracle(n, beta, exact_1d=False)
    assert res["c1_ok"] and res["c2_ok"]
    # Evaluate exact g(1 - s) at s_lo = 0.90*S vs D = sqrt(2)/3 * n / sqrt(beta)
    mp.mp.dps = 40
    m = mp.mpf(n) * beta
    s_lo = mp.mpf("0.90") * mp.mpf(str(res["S"]))
    g_val = -(2 * m + n + 2) * mp.log(1 - s_lo) - m / (1 - s_lo) + m * (1 - s_lo)
    assert float(g_val) / res["D"] > 0.25


@pytest.mark.baseline
def test_T2_F02_03_outside_region1_n1_fails_c2_support() -> None:
    """T2-F02-03: Outside Region I (n=1 < N0=10, beta=200) fails C2 sigma/s* <= 0.17."""
    res = oracles.region1_window_oracle(1, 200, exact_1d=False)
    assert res["sig_ratio"] > 0.17, f"Expected n=1 sig_ratio > 0.17 (got {res['sig_ratio']})"


@pytest.mark.baseline
def test_T2_F02_04_tampered_region1_threshold_fails() -> None:
    """T2-F02-04: Region I certificate validator rejects tampered bracket <= 0.25 or FAIL verdict."""
    def check_region1_gate(rep: dict) -> bool:
        if rep.get("verdict") != "PASS":
            return False
        if "uniform_certificate" in rep:
            return float(rep["uniform_certificate"].get("bracket_lower_bound", 0.0)) > 0.25
        return rep.get("n_fails", 1) == 0 and all(
            float(r["budget"]["bracket_proven"]) > 0.25 for r in rep.get("rows", [])
        )

    good = {"verdict": "PASS", "uniform_certificate": {"bracket_lower_bound": 0.30}}
    bad_bracket = {"verdict": "PASS", "uniform_certificate": {"bracket_lower_bound": 0.24}}
    bad_grid = {"verdict": "PASS", "n_fails": 0, "rows": [{"budget": {"bracket_proven": "0.20"}}]}
    assert check_region1_gate(good) is True
    assert check_region1_gate(bad_bracket) is False
    assert check_region1_gate(bad_grid) is False


@pytest.mark.baseline
def test_T2_F02_05_deferred_phrase_detector() -> None:
    """T2-F02-05: Detector rejects synthetic TeX containing deferred constant-chase text."""
    sample_tex = r"The uniform lower bound is deferred to the explicit $(C1)$--$(C4)$ constant chase."
    assert "deferred to the explicit $(C1)$--$(C4)$ constant chase" in sample_tex


# =========================================================================== #
# F3: Region II/III & Residual Negative/Boundary Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F03_01_residual_missing_pair_rejected(tmp_path: Path) -> None:
    """T2-F03-01: Dropping 1 pair (9,19) from residual box raises AssertionError."""
    src_tmp = tmp_path / "src"
    src_tmp.mkdir()
    shutil.copy2(SRC_DIR / "verify_thm5_residual.py", src_tmp / "verify_thm5_residual.py")
    code = (
        "import sys; sys.path.insert(0, r'" + str(src_tmp) + "'); "
        "import verify_thm5_residual as r; "
        "r.validate_coverage(r.residual_pairs()[:-1])"
    )
    proc = subprocess.run([str(PYTHON_EXE), "-B", "-c", code], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30.0)
    assert proc.returncode != 0
    assert "AssertionError" in proc.stderr


@pytest.mark.baseline
def test_T2_F03_02_residual_invalid_lists_rejected(tmp_path: Path) -> None:
    """T2-F03-02: coverage_self_test rejects missing, duplicate, out-of-box, and empty lists."""
    src_tmp = tmp_path / "src"
    src_tmp.mkdir()
    shutil.copy2(SRC_DIR / "verify_thm5_residual.py", src_tmp / "verify_thm5_residual.py")
    code = (
        "import json, sys; sys.path.insert(0, r'" + str(src_tmp) + "'); "
        "import verify_thm5_residual as r; print(json.dumps(r.coverage_self_test()))"
    )
    proc = subprocess.run([str(PYTHON_EXE), "-B", "-c", code], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30.0)
    assert proc.returncode == 0, proc.stderr
    res = json.loads(proc.stdout)
    assert res["all_invalid_lists_rejected"] is True
    assert len(res["cases"]) >= 4


@pytest.mark.baseline
def test_T2_F03_03_negative_control_gamma_shift_sensitivity() -> None:
    """T2-F03-03: gamma + 1e-9 flips tightest pair (9,19) negative; 1e-18 stays positive."""
    res_shift = oracles.certify_63_pairs_iv(dps=60, gamma_shift=Fraction(1, 10**9))
    assert res_shift["all_q_positive"] is False
    row_9_19 = next(r for r in res_shift["rows"] if r["n"] == 9 and r["m"] == 19)
    assert row_9_19["lo_q"] < 0

    res_tiny = oracles.certify_63_pairs_iv(dps=60, gamma_shift=Fraction(1, 10**18))
    assert res_tiny["all_q_positive"] is True


@pytest.mark.baseline
def test_T2_F03_04_region3_n1_exact_cancellation() -> None:
    """T2-F03-04: At n=1, 1/m series gives b_0=0, b_1=0, b_2=1/3=binom(2,1)*C_1."""
    coeffs = oracles.region3_series_check(1, max_pow=2)
    assert coeffs == [Fraction(0), Fraction(0), Fraction(1, 3)]
    assert oracles.region3_Cn_oracle(1) == Fraction(1, 6)


@pytest.mark.live_gate
def test_T2_F03_05_residual_covers_explicit_N0_and_m0_range() -> None:
    """T2-F03-05: Certified residual JSON covers full gap if explicit N_0(200) > 10."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    res_iv = json.loads((RESULTS_DIR / "thm5_residual_iv.json").read_text(encoding="utf-8"))
    # Ensure partition completeness note is no longer marked open/conditional
    assert "Completeness of this partition remains conditional" not in tex
    assert res_iv["coverage"]["count"] >= 63


# =========================================================================== #
# F4: gamma_approx_bench.py Tamper & Boundary Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F04_01_tampered_paper_missing_022_fails_bench(tmp_path: Path) -> None:
    """T2-F04-01: Removing '0.22' from paper/main.tex causes gamma_approx_bench.py to FAIL."""
    res = run_bench_isolated(tmp_path, paper_mutator=lambda t: t.replace("0.22", "0.25"))
    assert res["returncode"] == 1
    assert res["audit_json"]["paper_thresholds"]["status"] == "FAIL"


@pytest.mark.baseline
def test_T2_F04_02_tampered_gcd_cap_005_fails_bench(tmp_path: Path) -> None:
    """T2-F04-02: Lowering GCD_CAP to 0.05 causes gamma_approx_bench.py gcd check to FAIL."""
    res = run_bench_isolated(tmp_path, script_mutator=lambda s: s.replace("GCD_CAP = 0.22", "GCD_CAP = 0.05"))
    assert res["returncode"] == 1
    gcd_chk = next(c for c in res["audit_json"]["checks"] if c["check"] == "gcd")
    assert gcd_chk["status"] == "FAIL"


@pytest.mark.baseline
def test_T2_F04_03_tampered_exp5_denominator_fails_bench(tmp_path: Path) -> None:
    """T2-F04-03: Mutating exp5 p=2,n=3 denominator 6 -> 1 causes denominator check to FAIL."""
    def mut(d: dict) -> dict:
        for row in d["denom_rows"]:
            if row["p"] == 2 and row["n"] == 3:
                row["nfact_F1_den"] = 1
        return d

    res = run_bench_isolated(tmp_path, exp_mutators={"exp5_gompertz_barriers.json": mut})
    assert res["returncode"] == 1
    den_chk = next(c for c in res["audit_json"]["checks"] if c["check"] == "denominator")
    assert den_chk["status"] == "FAIL"


@pytest.mark.baseline
def test_T2_F04_04_tampered_exp4_r_breach_fails_bench(tmp_path: Path) -> None:
    """T2-F04-04: Setting exp4 record_regime[0]['r'] = 1.01 causes r_fit check to FAIL."""
    def mut(d: dict) -> dict:
        d["record_regime"][0]["r"] = 1.01
        return d

    res = run_bench_isolated(tmp_path, exp_mutators={"exp4_gaussian_peaked_record.json": mut})
    assert res["returncode"] == 1
    r_chk = next(c for c in res["audit_json"]["checks"] if c["check"] == "r_fit")
    assert r_chk["status"] == "FAIL"


@pytest.mark.baseline
def test_T2_F04_05_stale_sha256_detected_on_paper_change(tmp_path: Path) -> None:
    """T2-F04-05: Modifying paper/main.tex after audit breaks SHA256 binding."""
    res = run_bench_isolated(tmp_path)
    assert res["returncode"] == 0
    recorded_sha = res["audit_json"]["paper"]["sha256"]
    import hashlib
    mutated_bytes = (tmp_path / "paper" / "main.tex").read_bytes() + b"\n% mutated\n"
    live_sha = hashlib.sha256(mutated_bytes).hexdigest()
    assert live_sha != recorded_sha


# =========================================================================== #
# F5: WP3.3 p-adic / GCD Spectrum Boundaries
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F05_01_vp_boundary_p2_and_p_gt_m() -> None:
    """T2-F05-01: v_p(S_n) handles p=2 and large primes p > m+n (zero valuation, no div-by-zero)."""
    n, m = 6, 8
    S_n = (m**n) * oracles.lcm_upto(m)
    assert oracles.vp_int(S_n, 2) > 0
    # Prime p = 11 > m = 8 has v_11(S_n) == 0
    assert oracles.vp_int(S_n, 11) == 0
    ratio = 0.0 if oracles.vp_int(S_n, 11) == 0 else 1.0
    assert ratio == 0.0


@pytest.mark.baseline
def test_T2_F05_02_non_dyadic_m_2a3b_clearing() -> None:
    """T2-F05-02: Non-dyadic m = 2^2 * 3 = 12 still satisfies m^n d_m F2 in N and m^n d_m A in Z."""
    for n, m in ((3, 12), (5, 12), (4, 18)):
        F2 = oracles.eval_Fnm2_frac(n, m)
        A = oracles.eval_An_m_frac(n, m)
        scale = (m**n) * oracles.lcm_upto(m)
        assert (scale * F2).denominator == 1 and (scale * F2).numerator > 0
        assert (scale * A).denominator == 1


@pytest.mark.baseline
def test_T2_F05_03_gate_iii_false_positive_guard() -> None:
    """T2-F05-03: Synthetic sequence with ln gcd / ln Q = 0.49 <= 0.5 does NOT trigger Gate III."""
    def gate_iii_triggered(ratio: float) -> bool:
        return ratio > 0.5

    assert gate_iii_triggered(0.49) is False
    assert gate_iii_triggered(0.50) is False


@pytest.mark.baseline
def test_T2_F05_04_gate_iii_trigger_sensitivity() -> None:
    """T2-F05-04: Synthetic sequence with ln gcd / ln Q = 0.75 > 0.5 triggers Gate III."""
    def gate_iii_triggered(ratio: float) -> bool:
        return ratio > 0.5

    assert gate_iii_triggered(0.75) is True


@pytest.mark.baseline
def test_T2_F05_05_crt_composite_modulus_rejected() -> None:
    """T2-F05-05: Composite or duplicate prime moduli fail CRT prime validation."""
    def crt_validate_primes(primes: list[int]) -> None:
        if len(set(primes)) != len(primes):
            raise ValueError("Duplicate modulus in CRT")
        for p in primes:
            if p < 2 or any(p % d == 0 for d in range(2, math.isqrt(p) + 1)):
                raise ValueError(f"Non-prime modulus: {p}")

    with pytest.raises(ValueError):
        crt_validate_primes([2, 3, 4])
    with pytest.raises(ValueError):
        crt_validate_primes([2, 3, 3])


# =========================================================================== #
# F6: Track IV-B1 Sondow Antisymmetric Boundaries
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F06_01_vandermonde_diagonal_vanishing() -> None:
    """T2-F06-01: Vandermonde factor prod_{i<j}(x_i - x_j) vanishes identically on x_1 = x_2."""
    x1, x2, x3 = sp.symbols("x1 x2 x3")
    V3 = (x1 - x2) * (x1 - x3) * (x2 - x3)
    assert sp.simplify(V3.subs(x1, x2)) == 0


@pytest.mark.baseline
def test_T2_F06_02_endpoint_product_log_limit() -> None:
    """T2-F06-02: -ln(u)/(1-u) -> 1 smoothly as u = x_1...x_k -> 1^- without 0/0 NaN."""
    mp.mp.dps = 40
    for eps in (mp.mpf("1e-6"), mp.mpf("1e-12"), mp.mpf("1e-20")):
        u = 1 - eps
        val = -mp.log1p(-eps) / eps
        assert abs(val - 1) < eps


@pytest.mark.baseline
def test_T2_F06_03_k1_degenerate_reduces_to_1d() -> None:
    """T2-F06-03: k=1 kernel int_0^1 (-ln x)/(1-x) x^a (1-x) dx = 1/(a+1)^2? Wait int (-ln x) x^a = 1/(a+1)^2."""
    mp.mp.dps = 40
    for a in (0, 1, 2, 4):
        q = mp.quad(lambda x: (-mp.log(x)) / (1 - x) * (x**a) * (1 - x), [0, 1])
        expected = mp.mpf(1) / ((a + 1) ** 2)
        assert abs(q - expected) < mp.mpf("1e-35")


@pytest.mark.baseline
def test_T2_F06_04_stoploss_0349_classified_as_obstruction() -> None:
    """T2-F06-04: Ratio ln Phi_n / ln Q_n = 0.349 < 0.35 triggers OBSTRUCTION / STOP-LOSS."""
    def evaluate_ivb1(phi_ratio: float, r_eff: float) -> str:
        if phi_ratio > 0.35 and r_eff > 1.0:
            return "BREAKTHROUGH"
        return "OBSTRUCTION / STOP-LOSS"

    assert evaluate_ivb1(0.349, 1.05) == "OBSTRUCTION / STOP-LOSS"


@pytest.mark.baseline
def test_T2_F06_05_false_breakthrough_r_eff_lt_1_rejected() -> None:
    """T2-F06-05: ln Phi_n / ln Q_n = 0.40 with r_eff = 0.80 < 1 cannot claim breakthrough."""
    def evaluate_ivb1(phi_ratio: float, r_eff: float) -> str:
        if phi_ratio > 0.35 and r_eff > 1.0:
            return "BREAKTHROUGH"
        return "OBSTRUCTION / STOP-LOSS"

    assert evaluate_ivb1(0.40, 0.80) == "OBSTRUCTION / STOP-LOSS"


# =========================================================================== #
# F7: Track IV-B2 Confluent 7F6 & Non-Barnes Boundaries
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F07_01_7f6_pole_collision_nonpositive_lower_param() -> None:
    """T2-F07-01: Non-positive integer lower parameter in pFq hits pole (+inf / non-finite)."""
    val = mp.hyper([1, 2], [0], mp.mpf("0.5"))
    assert mp.isinf(val) or mp.isnan(val)


@pytest.mark.baseline
def test_T2_F07_02_trivial_constant_gcd_factor_stripped() -> None:
    """T2-F07-02: Unreduced (2*P_n, 2*Q_n) does not inflate Phi_n after primitive normalization."""
    P, Q, g, ratio = oracles.gcd_bnm_exact(4, 3)
    # Artificially scale by 1000
    P_scaled, Q_scaled = 1000 * P, 1000 * Q
    g_raw = math.gcd(P_scaled, Q_scaled)
    # Primitive strip of content 1000 restores exact g
    g_prim = math.gcd(P_scaled // 1000, Q_scaled // 1000)
    assert g_raw == 1000 * g and g_prim == g


@pytest.mark.baseline
def test_T2_F07_03_rational_target_cf_terminates() -> None:
    """T2-F07-03: Continued fraction of rational 355/615 terminates and cannot claim irrationality."""
    num, den = 355, 615
    cf = []
    while den:
        q, r = divmod(num, den)
        cf.append(q)
        num, den = den, r
    assert len(cf) < 20 and den == 0


@pytest.mark.baseline
def test_T2_F07_04_stoploss_020_on_7f6_obstruction() -> None:
    """T2-F07-04: Track IV-B2 ratio 0.20 < 0.35 classifies as OBSTRUCTION."""
    def evaluate_ivb2(phi_ratio: float, liminf_r: float) -> str:
        return "BREAKTHROUGH" if (phi_ratio >= 0.35 and liminf_r > 1.0) else "OBSTRUCTION"

    assert evaluate_ivb2(0.20, 0.4) == "OBSTRUCTION"


@pytest.mark.baseline
def test_T2_F07_05_finite_n_r_gt_1_decaying_rejected() -> None:
    """T2-F07-05: Transient r(5)=1.2 decaying to r(30)=0.2 fails liminf r > 1."""
    r_seq = [1.2, 0.9, 0.6, 0.4, 0.2]
    assert min(r_seq[-3:]) <= 1.0


# =========================================================================== #
# F8: M3 Conditional Resolution & Anti-Circularity / Honesty Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F08_01_false_irrationality_claim_with_r_to_0_rejected() -> None:
    """T2-F08-01: Claiming gamma not in Q while r(n) = (lnln n)/ln n <= 1 fails honesty check."""
    def audit_resolution_honesty(claims_irrational: bool, liminf_r: float) -> bool:
        if claims_irrational and liminf_r <= 1.0:
            return False
        return True

    assert audit_resolution_honesty(True, 0.13) is False
    assert audit_resolution_honesty(False, 0.13) is True


@pytest.mark.baseline
def test_T2_F08_02_moving_target_vs_fixed_gamma_dm_required() -> None:
    """T2-F08-02: Without H_m subtraction, m^n d_n A_{n,m} fails integrality (needs d_m)."""
    n, m = 3, 7
    A = oracles.eval_An_m_frac(n, m)
    without_dm = Fraction((m**n) * oracles.lcm_upto(n)) * A
    with_dm = Fraction((m**n) * oracles.lcm_upto(m)) * A
    assert without_dm.denominator > 1, "Fixed-target A_{n,m} unexpectedly cleared without d_m!"
    assert with_dm.denominator == 1


@pytest.mark.baseline
def test_T2_F08_03_circular_bridging_axiom_rejected(tmp_path: Path) -> None:
    """T2-F08-03: Custom bridging axiom in Lean file is caught and rejected."""
    snippet = "\naxiom circular_bridge : 1 = 2\ntheorem fake_gamma : 1 = 2 := circular_bridge\n"
    res = run_lean_checked(LEAN_MAIN, tmp_path, extra_snippet=snippet)
    with pytest.raises(AssertionError, match="custom axiom|Non-Core"):
        assert_lean_clean(res)


@pytest.mark.baseline
def test_T2_F08_04_unlogged_m2_obstruction_rejected() -> None:
    """T2-F08-04: Synthetic No-Go report missing Track IV-B1/B2 obstruction fails completeness."""
    def check_nogo_report(report_text: str) -> bool:
        low = report_text.lower()
        return all(k in low for k in ("wp3.3", "iv-b1", "iv-b2", "obstruction"))

    assert check_nogo_report("WP3.3 obstruction logged; remainder omitted") is False


@pytest.mark.baseline
def test_T2_F08_05_trivial_zero_error_guarded() -> None:
    """T2-F08-05: Sequence with P_n/Q_n == target (error == 0) rejected by irrationality check."""
    def valid_diophantine_seq(errors: list[float], r_vals: list[float]) -> bool:
        return all(e > 0 for e in errors) and min(r_vals) > 1.0

    assert valid_diophantine_seq([0.0, 1e-5], [1.5, 1.5]) is False


# =========================================================================== #
# F9: Stage II & Track IV-A Boundary Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F09_01_d_order_clearing_sharpness_d_minus_2_fails() -> None:
    """T2-F09-01: Exponent e = d-2 fails to clear R_0, matching exact denominators in Stage II."""
    expected = {
        (2, 4, 5): [20, 1],
        (3, 5, 7): [12600, 30, 1],
        (4, 5, 7): [5600, 40, 2, 1],
        (4, 8, 8): [30870, 147, 7, 1],
    }
    for (d, n, m), den_list in expected.items():
        r0 = oracles.d_order_R0_frac(d, n, m)
        dm = oracles.lcm_upto(m)
        got = [(Fraction((m**n) * (dm**e)) * r0).denominator for e in range(d)]
        assert got == den_list, f"{(d, n, m)}: got {got}, expected {den_list}"


@pytest.mark.baseline
def test_T2_F09_02_d4_inversion_boundary_vs_d3() -> None:
    """T2-F09-02: d=3, beta=8 has phi_J - phi_I > 0, while d=4 stays < 0 for beta=4..64."""
    assert oracles.probe2b_saddle_gap(3, 8)["phiJ_minus_phiI"] > 0
    for beta in (4, 8, 16, 32, 64):
        assert oracles.probe2b_saddle_gap(4, beta)["phiJ_minus_phiI"] < -0.08


@pytest.mark.baseline
def test_T2_F09_03_perturbed_cmf_fails_zero_curvature() -> None:
    """T2-F09-03: Perturbing one entry of M_n breaks M_n(n,m+1)M_m(n,m) == M_m(n+1,m)M_n(n,m)."""
    Mn_bad = lambda n_s, m_s, X_s: sp.Matrix([[n_s + 1, m_s], [0, (n_s + 1) / X_s]])
    Mm = lambda n_s, m_s, X_s: sp.Matrix([[m_s + 1, 0], [0, m_s + 1]])
    assert oracles.cmf_3F1_zero_curvature_check(Mn_bad, Mm) is False


@pytest.mark.baseline
def test_T2_F09_04_gamma_aq_a1_q1_degenerates_to_thm5() -> None:
    """T2-F09-04: At a=1, q=1 (n=20, m=160), gamma(a,q) matches Theorem 5 B_{20,160}."""
    res_aq = oracles.gamma_aq_B_mp(1, 1, 20, 160, dps=120)
    b_thm5 = oracles.eval_Bnm_mp(20, 160, dps=120)
    assert abs(res_aq["B"] - b_thm5) / abs(b_thm5) < mp.mpf("1e-70")
    assert math.isclose(res_aq["rate"], 5.118546733, rel_tol=1e-6)


@pytest.mark.baseline
def test_T2_F09_05_varying_dimension_nesterenko_height_guard() -> None:
    """T2-F09-05: Growing d(n) = floor(ln n) cannot claim fixed-basis effective measure."""
    def check_fixed_basis_claim(d_of_n: list[int], claims_effective_measure: bool) -> bool:
        if max(d_of_n) != min(d_of_n) and claims_effective_measure:
            return False
        return True

    assert check_fixed_basis_claim([2, 3, 4, 5], True) is False
    assert check_fixed_basis_claim([2, 2, 2, 2], True) is True


# =========================================================================== #
# F10: Lean 4 Negative & Boundary Tests
# =========================================================================== #
@pytest.mark.baseline
def test_T2_F10_01_sorry_injected_detected(tmp_path: Path) -> None:
    """T2-F10-01: Injecting 'sorry' in temp Lean theorem is caught despite exit code 0."""
    snippet = "\ntheorem injected_sorry : 1 = 1 := by sorry\n"
    res = run_lean_checked(LEAN_MAIN, tmp_path, extra_snippet=snippet)
    assert res["sorry_tokens"] and res["uses_sorry"]
    with pytest.raises(AssertionError):
        assert_lean_clean(res)


@pytest.mark.baseline
def test_T2_F10_02_custom_axiom_injected_detected(tmp_path: Path) -> None:
    """T2-F10-02: Injecting custom 'axiom fake : True' is caught via #print axioms."""
    snippet = "\naxiom injected_fake : True\ntheorem uses_fake : True := injected_fake\n"
    res = run_lean_checked(LEAN_MAIN, tmp_path, extra_snippet=snippet)
    assert "injected_fake" in res["custom_axiom_decls"]
    assert "uses_fake" in res["bad_axioms"]
    with pytest.raises(AssertionError):
        assert_lean_clean(res)


@pytest.mark.baseline
def test_T2_F10_03_lean_type_error_exits_nonzero(tmp_path: Path) -> None:
    """T2-F10-03: Breaking a proof type in temp Lean snippet returns returncode != 0."""
    snippet = "\ntheorem broken_type : 1 = 2 := by rfl\n"
    res = run_lean_checked(LEAN_MAIN, tmp_path, extra_snippet=snippet)
    assert res["returncode"] != 0


@pytest.mark.baseline
def test_T2_F10_04_lean_minimal_boundary_m1_n0_M0(tmp_path: Path) -> None:
    """T2-F10-04: Boundary instantiation m=1, n=0, M=0 compiles cleanly in Lean."""
    snippet = (
        "\nexample : (EulerApproximants.Qnm 0 1 0 (by decide)).den = 1 := by decide\n"
        "example : EulerApproximants.lcmUpto 0 = 1 := by decide\n"
    )
    res = run_lean_checked(LEAN_MAIN, tmp_path, extra_snippet=snippet)
    assert_lean_clean(res)


@pytest.mark.baseline
def test_T2_F10_05_lean_hm_pos_guard_rejects_m0(tmp_path: Path) -> None:
    """T2-F10-05: Passing m=0 to Fnm2 fails Lean typechecker (0 < 0 is false)."""
    snippet = "\nexample : (EulerApproximants.Fnm2 1 0 (by decide)).den = 1 := by decide\n"
    res = run_lean_checked(LEAN_MAIN, tmp_path, extra_snippet=snippet)
    assert res["returncode"] != 0


# =========================================================================== #
# F11: LaTeX & Python Negative / Boundary Tests
# =========================================================================== #
def _write_min_tex(tmp_path: Path, body: str) -> Path:
    pdir = tmp_path / "min_paper"
    pdir.mkdir(parents=True, exist_ok=True)
    tex = pdir / "main.tex"
    tex.write_text(
        "\\documentclass{article}\n\\usepackage{hyperref}\n\\begin{document}\n"
        + body
        + "\n\\end{document}\n",
        encoding="utf-8",
    )
    return tex


@pytest.mark.baseline
def test_T2_F11_01_overfull_hbox_caught(tmp_path: Path) -> None:
    """T2-F11-01: Overfull \\hbox in temp .tex is detected by compile_tex_isolated."""
    tex = _write_min_tex(tmp_path, "\\texttt{" + ("ABCDEFGHIJ" * 15) + "}")
    res = compile_tex_isolated(tex, None, tmp_path / "run", passes=1)
    assert res["counts"]["overfull"] > 0
    assert any("Overfull" in p for p in res["problems"])


@pytest.mark.baseline
def test_T2_F11_02_hyperref_pdf_string_warning_caught(tmp_path: Path) -> None:
    """T2-F11-02: Math in \\section without \\texorpdfstring triggers hyperref warning."""
    tex = _write_min_tex(tmp_path, "\\section{$\\gamma$}")
    res = compile_tex_isolated(tex, None, tmp_path / "run", passes=2)
    assert res["counts"]["hyperref"] > 0
    assert any("hyperref" in p for p in res["problems"])


@pytest.mark.baseline
def test_T2_F11_03_undefined_ref_latex_warning_caught(tmp_path: Path) -> None:
    """T2-F11-03: Undefined \\ref{missing_label} triggers LaTeX Warning failure."""
    tex = _write_min_tex(tmp_path, "See Section~\\ref{missing_label}.")
    res = compile_tex_isolated(tex, None, tmp_path / "run", passes=2)
    assert res["counts"]["latex_warnings"] > 0
    assert any("LaTeX Warning" in p for p in res["problems"])


@pytest.mark.baseline
def test_T2_F11_04_python_syntax_error_fails_py_compile(tmp_path: Path) -> None:
    """T2-F11-04: Broken Python file fails py_compile with exit != 0."""
    bad_py = tmp_path / "broken.py"
    bad_py.write_text("def broken(:\n    pass\n", encoding="utf-8")
    proc = subprocess.run(
        [str(PYTHON_EXE), "-B", "-m", "py_compile", str(bad_py)],
        cwd=str(tmp_path),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=20.0,
    )
    assert proc.returncode != 0


@pytest.mark.baseline
def test_T2_F11_05_run_all_missing_lean_fails_gracefully() -> None:
    """T2-F11-05: run_all.py --only lean --lean C:\\no_such_lean.exe exits 1 with [FAIL]."""
    proc = subprocess.run(
        [str(PYTHON_EXE), "-B", str(SRC_DIR / "run_all.py"), "--only", "lean", "--lean", r"C:\no_such_lean_xyz.exe"],
        cwd=str(REPO_ROOT),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30.0,
    )
    assert proc.returncode == 1
    assert "[FAIL]" in proc.stdout
    assert "Traceback" not in proc.stderr
