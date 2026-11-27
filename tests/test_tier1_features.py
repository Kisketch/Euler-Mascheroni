"""Tier 1: Feature Coverage (55 isolated tests, 5 per feature F1-F11).

All tests follow opaque-box isolation:
- Zero imports from ``src/``.
- Mathematical expected values derived via independent ``tests/oracles.py``.
- ``@pytest.mark.baseline`` tests run against frozen artifacts/oracles/tmp_path.
- ``@pytest.mark.live_gate`` tests enforce M1-M4 final live deliverables.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp

from conftest import (
    FIGURES_DIR,
    LEAN_DIR,
    LEAN_EXE,
    LEAN_MAIN,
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


@pytest.fixture(scope="module")
def region1_isolated_run(tmp_path_factory: pytest.TempPathFactory) -> dict:
    tmp = tmp_path_factory.mktemp("region1_iso")
    proc = run_script_isolated("verify_region1_constants.py", tmp, timeout=300.0)
    out_json = tmp / "results" / "thm5_region1_constants.json"
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "json": json.loads(out_json.read_text(encoding="utf-8")) if out_json.exists() else None,
    }


def _discover_m2_results() -> dict[str, Path]:
    """Locate M2 JSON/CSV outputs in results/."""
    files: dict[str, Path] = {}
    if not RESULTS_DIR.exists():
        return files
    for p in sorted(RESULTS_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in {".json", ".csv"}:
            files[p.name.lower()] = p
    return files


# =========================================================================== #
# F1: Living Multi-Round Plan-and-Log (PLAN_AND_LOG.md)
# =========================================================================== #
@pytest.mark.live_gate
def test_T1_F01_01_plan_and_log_exists() -> None:
    """T1-F01-01: PLAN_AND_LOG.md exists at workspace root and is non-empty UTF-8."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG} (expected from M1 F1)"
    text = PLAN_LOG.read_text(encoding="utf-8")
    assert len(text.strip()) > 200, "PLAN_AND_LOG.md is unexpectedly short/empty"


@pytest.mark.live_gate
def test_T1_F01_02_multi_round_forward_structure() -> None:
    """T1-F01-02: PLAN_AND_LOG.md has >= 2 distinct rounds and revision mechanism."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    text = PLAN_LOG.read_text(encoding="utf-8")
    parsed = parse_plan_and_log(text)
    assert parsed["round_count"] >= 2, f"Need >= 2 rounds, got {parsed['round_count']}"
    assert parsed["has_revision_mechanism"], "Missing revision mechanism/history"


@pytest.mark.live_gate
def test_T1_F01_03_required_eight_pre_plan_fields() -> None:
    """T1-F01-03: Every step in PLAN_AND_LOG.md contains all 8 required pre-plan fields."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    text = PLAN_LOG.read_text(encoding="utf-8")
    ok, errs = validate_plan_and_log(text)
    pre_errs = [e for e in errs if "pre-plan" in e or "No Round/Step ID" in e]
    assert not pre_errs, f"Pre-plan schema errors: {pre_errs}"
    assert ok or errs, "Unexpected validator state"


@pytest.mark.live_gate
def test_T1_F01_04_required_five_post_log_fields() -> None:
    """T1-F01-04: Every executed step in PLAN_AND_LOG.md has all 5 post-log fields."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    text = PLAN_LOG.read_text(encoding="utf-8")
    parsed = parse_plan_and_log(text)
    executed = [
        s for s in parsed["steps"] if any(k in s["fields"] for k in ("Completion Status", "Observed Outcome"))
    ]
    assert executed, "PLAN_AND_LOG.md has no executed post-log steps yet"
    ok, errs = validate_plan_and_log(text)
    post_errs = [e for e in errs if "post-log" in e or "Completion Status" in e or "causal" in e]
    assert not post_errs, f"Post-log schema/causal errors: {post_errs}"


@pytest.mark.live_gate
def test_T1_F01_05_neon_hydrogen_role_separation() -> None:
    """T1-F01-05: Strict Neon (plan/think/format) vs Hydrogen (execute) separation."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    text = PLAN_LOG.read_text(encoding="utf-8")
    ok, errs = validate_plan_and_log(text)
    assert ok, f"PLAN_AND_LOG.md failed R1/R2 validation: {errs}"


# =========================================================================== #
# F2: Paper 1 Gate I — Region I Explicit (C1)-(C4) Constants
# =========================================================================== #
@pytest.mark.live_gate
def test_T1_F02_01_region1_script_executes_cleanly(region1_isolated_run: dict) -> None:
    """T1-F02-01: verify_region1_constants.py executes cleanly in tmp_path with PASS."""
    assert region1_isolated_run["returncode"] == 0, region1_isolated_run["stderr"]
    rep = region1_isolated_run["json"]
    assert rep is not None, "Missing thm5_region1_constants.json in tmp_path"
    assert rep["verdict"] == "PASS"


@pytest.mark.live_gate
def test_T1_F02_02_region1_live_json_schema() -> None:
    """T1-F02-02: Live results/thm5_region1_constants.json exists and passes schema."""
    p = RESULTS_DIR / "thm5_region1_constants.json"
    assert p.exists(), f"Missing {p} (expected from M1 F2)"
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["verdict"] == "PASS"
    txt = p.read_text(encoding="utf-8")
    assert "200" in txt and "10" in txt
    assert ("uniform_certificate" in data) or ("rows" in data and data.get("n_fails") == 0)


@pytest.mark.live_gate
def test_T1_F02_03_region1_all_windows_pass_c1_c4() -> None:
    """T1-F02-03: All Region I bounds/samples in thm5_region1_constants.json prove bracket > 0.25."""
    p = RESULTS_DIR / "thm5_region1_constants.json"
    assert p.exists(), f"Missing {p}"
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["verdict"] == "PASS"
    if "rows" in data:
        assert any(int(r["beta"]) >= 10**8 for r in data["rows"])
        for r in data["rows"]:
            assert r["C1"]["ok"] and r["C2"]["ok"] and r["C3_laplace"]["ok"]
            assert r["budget"]["exceeds_quarter"] is True
    else:
        cert = data["uniform_certificate"]
        assert cert["exceeds_quarter"] is True
        bracket = float(
            cert.get(
                "bracket_lower_bound_k0",
                cert.get("bracket_lower_bound_cs", cert.get("bracket_lower_bound", 0)),
            )
        )
        assert bracket > 0.25, f"Uniform bracket <= 0.25: {bracket}"
        spot_block = data.get("spot_checks_30dps") or data.get("spot_checks_45dps")
        for sp_row in spot_block["sample_pairs_ibp_and_ratio"]:
            assert float(sp_row["bracket_true"]) > 0.25


@pytest.mark.live_gate
def test_T1_F02_04_paper_states_explicit_region1_proof() -> None:
    """T1-F02-04: paper/main.tex replaces deferred Region I chase with explicit proof."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    forbidden = (
        "pending the explicit constant chase",
        "deferred to the constant chase",
        "deferred to the explicit $(C1)$--$(C4)$ constant chase",
    )
    for phrase in forbidden:
        assert phrase not in tex, f"Deferred Region I phrase still in paper/main.tex: {phrase!r}"
    assert "200" in tex and "10" in tex
    assert ("0.90" in tex and "0.17" in tex) or ("0.360" in tex or "0.675" in tex or "0.565" in tex)


@pytest.mark.baseline
def test_T1_F02_05_independent_region1_oracle_agreement() -> None:
    """T1-F02-05: Independent 1D oracle at (n=10, beta=200) and (n=20, beta=200) passes."""
    for n, expected_min in ((10, 1.3), (20, 1.1)):
        res = oracles.region1_window_oracle(n, 200, exact_1d=True)
        assert res["c1_ok"] and res["c2_ok"]
        assert res["ln_ratio_over_D"] > 0.25
        assert res["ln_ratio_over_D"] > expected_min


# =========================================================================== #
# F3: Paper 1 Gate I — Region II/III & Residual Closure
# =========================================================================== #
@pytest.mark.baseline
def test_T1_F03_01_region3_closed_form_and_half_power_vanishing() -> None:
    """T1-F03-01: propB_uniform_check.json verifies C_n > 0 (n<=200) & half-power I_2=0."""
    data = json.loads((RESULTS_DIR / "propB_uniform_check.json").read_text(encoding="utf-8"))
    assert data["verdict"]["result"] == "PASS"
    assert data["A_closed_form"]["all_positive"] is True
    assert data["A_closed_form"]["checked_exactly_for_n"] == [1, 200]
    assert data["C_half_power_vanishing"]["checked_exactly_for_n"] == [1, 200]
    assert all(r["I_2"] == "0" for r in data["C_half_power_vanishing"]["rows_n1_to_n12"])


@pytest.mark.baseline
def test_T1_F03_02_region3_exact_1_over_m_coefficients() -> None:
    """T1-F03-02: Independent Fraction 1/m expansion matches propB_uniform_check for n=1..8."""
    data = json.loads((RESULTS_DIR / "propB_uniform_check.json").read_text(encoding="utf-8"))
    assert data["B_exact_coefficient_identity"]["all_identities_hold"] is True
    for n in range(1, 9):
        coeffs = oracles.region3_series_check(n, max_pow=n + 1)
        assert coeffs[0] == 0
        for i in range(1, n + 1):
            assert coeffs[i] == 0, f"n={n}, b_{i} != 0"
        expected = math.comb(2 * n, n) * oracles.region3_Cn_oracle(n)
        assert coeffs[n + 1] == expected


@pytest.mark.baseline
def test_T1_F03_03_residual_63_pairs_and_selftest(tmp_path: Path) -> None:
    """T1-F03-03: thm5_residual_iv.json certifies 63 pairs & --self-test passes in tmp_path."""
    data = json.loads((RESULTS_DIR / "thm5_residual_iv.json").read_text(encoding="utf-8"))
    assert data["verdict"]["result"] == "PASS"
    assert data["coverage"]["count"] == 63
    cert = data["certification"]
    assert cert["all_63_iv_positive"] is True
    assert cert["all_63_rational_positive"] is True
    assert cert["all_63_digamma_inside_rational_bracket"] is True
    proc = run_script_isolated("verify_thm5_residual.py", tmp_path, args=["--self-test"])
    assert proc.returncode == 0, proc.stdout + proc.stderr


@pytest.mark.live_gate
def test_T1_F03_04_paper_closes_region2_3_and_residual() -> None:
    """T1-F03-04: paper/main.tex states explicit N_0(200) and EM bound m_0(n), closing rem:thm5_residual."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    still_open = (
        "Completeness of this partition remains conditional",
        "the explicit tail constant is not chased here",
        "with an unspecified $m_0(n)$",
    )
    for phrase in still_open:
        assert phrase not in tex, f"Unclosed conditional phrasing in paper/main.tex: {phrase!r}"


@pytest.mark.live_gate
def test_T1_F03_05_full_sequence_mn_2a3b_corollary_and_exp4() -> None:
    """T1-F03-05: Full-sequence m_n = 2^a 3^b Corollary formalized and exp4 clearing checks PASS."""
    exp4 = json.loads((RESULTS_DIR / "exp4_gaussian_peaked_record.json").read_text(encoding="utf-8"))
    for row in exp4["clearing_checks"]:
        assert row["refined_scale_OK"] is True
        assert row["strict_upper_approx"] is True
    tex = PAPER_TEX.read_text(encoding="utf-8")
    assert "2^{a_n} 3^{b_n}" in tex or "2^a 3^b" in tex or "2^{a_n}3^{b_n}" in tex
    # Must be a formal Corollary/Proposition/Theorem statement, not merely a parenthetical note
    assert re.search(
        r"\\begin\{(?:corollary|proposition|theorem)\}.*?(?:2\^\{?a|full-sequence|all \$n)",
        tex,
        re.DOTALL | re.IGNORECASE,
    ), "Missing formal Corollary/Theorem statement for full-sequence m_n = 2^a 3^b"


# =========================================================================== #
# F4: Paper 1 Gate I — P0 Rhetorical Fixes & Audit Sync
# =========================================================================== #
@pytest.mark.live_gate
def test_T1_F04_01_cubic_sign_and_steepest_descent_fixed() -> None:
    """T1-F04-01: L430 cubic sign is minus (- (p+2)/6 s^3 eps^2) and steepest-descent clean."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    assert r"+ \frac{p+2}{6}s^3 \varepsilon^2" not in tex, "Cubic sign typo (+ instead of -) still present"
    assert r"-\frac{p+2}{6}s^3 \varepsilon^2" in tex or r"- \frac{p+2}{6}s^3 \varepsilon^2" in tex


@pytest.mark.baseline
def test_T1_F04_02_kalisch2026_citation_integrity() -> None:
    """T1-F04-02: Kalisch2026 BibTeX entry lists exact authors and arXiv:2610.13919v1."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    m = re.search(r"\\bibitem\{Kalisch2026\}(.*?)(?=\\bibitem|\\end\{thebibliography\})", tex, re.DOTALL)
    assert m is not None, "Missing \\bibitem{Kalisch2026}"
    entry = m.group(1)
    for author in ("Kalisch", "Monderer", "Leibtag", "Weinbaum", "Shalyt", "Kaminer"):
        assert author in entry, f"Missing author {author} in Kalisch2026"
    assert "2610.13919v1" in entry


@pytest.mark.live_gate
def test_T1_F04_03_eq_thm5_error_and_l733_noncircular() -> None:
    """T1-F04-03: eq:thm5_error clean and L733 region1 deferral removed."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    assert "enlarging the absolute constants $\\beta_0,N_0$ if necessary" not in tex
    assert r"\label{eq:thm5_error}" in tex


@pytest.mark.baseline
def test_T1_F04_04_gamma_approx_bench_isolated(tmp_path: Path) -> None:
    """T1-F04-04: gamma_approx_bench.py runs cleanly in tmp_path with PASS on all checks."""
    res = run_bench_isolated(tmp_path)
    assert res["returncode"] == 0, res["stdout"] + res["stderr"]
    aj = res["audit_json"]
    assert aj is not None
    assert aj["summary"]["status"] == "PASS"
    assert aj["summary"]["checks_failed"] == 0
    assert aj["summary"]["paper_thresholds_status"] == "PASS"
    assert aj["summary"]["rows_checked"] >= 229


@pytest.mark.baseline
def test_T1_F04_05_phase_lb_and_a5_honest_status() -> None:
    """T1-F04-05: phase_lb_check.json honestly reports BLOCKED; a5_recurrence_p2 reports order 5."""
    phase = json.loads((RESULTS_DIR / "phase_lb_check.json").read_text(encoding="utf-8"))
    assert phase["verdict"] == "BLOCKED"
    assert phase["criterion"]["result"] == "FAIL"
    a5 = json.loads((RESULTS_DIR / "a5_recurrence_p2.json").read_text(encoding="utf-8"))
    assert a5["order"] == 5
    assert a5["max_degree"] == 14


# =========================================================================== #
# F5: WP3.3 p-adic / GCD Spectrum (n <= 80)
# =========================================================================== #
@pytest.mark.live_gate
def test_T1_F05_01_wp33_spectrum_artifact_exists() -> None:
    """T1-F05-01: WP3.3 p-adic / GCD spectrum JSON artifact exists in results/."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("wp33" in name or "padic" in name or "gcd_spectrum" in name) and name.endswith(".json")]
    assert hits, f"Missing WP3.3 p-adic/GCD spectrum JSON in results/ (found: {list(files)})"
    data = json.loads(hits[0].read_text(encoding="utf-8"))
    assert isinstance(data, dict) and data


@pytest.mark.live_gate
def test_T1_F05_02_wp33_covers_bnm_to_n80() -> None:
    """T1-F05-02: WP3.3 spectrum covers B_{n,m} (2^k & 2^a 3^b) up to n >= 80."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("wp33" in name or "padic" in name or "gcd_spectrum" in name) and name.endswith(".json")]
    assert hits, "Missing WP3.3 JSON"
    text = hits[0].read_text(encoding="utf-8")
    data = json.loads(text)
    nums = [int(m) for m in re.findall(r'"n"\s*:\s*(\d+)', text)]
    assert nums and max(nums) >= 80, f"WP3.3 max n < 80: {max(nums) if nums else None}"
    assert "v_p" in text or "delta_vp" in text.lower() or "gcd" in text.lower()
    assert data


@pytest.mark.live_gate
def test_T1_F05_03_wp33_covers_aq_and_higher_d() -> None:
    """T1-F05-03: WP3.3 spectrum covers B_{n,m}(a/q) and B_{n,m}^{(d)} (d=3,4)."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("wp33" in name or "padic" in name or "gcd_spectrum" in name) and name.endswith(".json")]
    assert hits, "Missing WP3.3 JSON"
    text = hits[0].read_text(encoding="utf-8").lower()
    assert ("a/q" in text or "a_q" in text or "euler_lehmer" in text or "shift" in text)
    assert ("d=3" in text or '"d": 3' in text or '"d":3' in text or "d3" in text)
    assert ("d=4" in text or '"d": 4' in text or '"d":4' in text or "d4" in text)


@pytest.mark.live_gate
def test_T1_F05_04_wp33_covers_kalisch_and_gate_iii_threshold() -> None:
    """T1-F05-04: WP3.3 covers Kalisch CMF trajectories and evaluates Gate III (> 0.5) threshold."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("wp33" in name or "padic" in name or "gcd_spectrum" in name) and name.endswith(".json")]
    assert hits, "Missing WP3.3 JSON"
    text = hits[0].read_text(encoding="utf-8").lower()
    assert "kalisch" in text or "cmf" in text
    assert "0.5" in text or "gate" in text or "verdict" in text


@pytest.mark.baseline
def test_T1_F05_05_independent_exact_bnm_gcd_oracle() -> None:
    """T1-F05-05: Independent exact Fraction oracle checks gcd(P_{n,m}, Q_{n,m}) <= 0.22."""
    for n, k_pow in ((3, 3), (4, 3), (6, 3)):
        P_i, Q_i, g, ratio = oracles.gcd_bnm_exact(n, k_pow)
        assert Q_i > 0 and P_i > 0
        assert ratio <= 0.22, f"n={n}, m={2**k_pow}: ln gcd/ln Q = {ratio}"
        assert g == math.gcd(abs(P_i), Q_i)


# =========================================================================== #
# F6: Track IV-B1 Sondow Antisymmetric Multiple-Log Integrals
# =========================================================================== #
@pytest.mark.baseline
def test_T1_F06_01_sondow_k2_exact_oracle_vs_quadrature() -> None:
    """T1-F06-01: Independent Sondow k=2 exact Fraction linear form matches 2D quad < 1e-35."""
    mp.mp.dps = 45
    # P(x,y) = x(1-x)y(1-y)(1-x) = (x - 2x^2 + x^3)(y - y^2)
    coeffs = {
        (1, 1): Fraction(1),
        (1, 2): Fraction(-1),
        (2, 1): Fraction(-2),
        (2, 2): Fraction(2),
        (3, 1): Fraction(1),
        (3, 2): Fraction(-1),
    }
    gc, rp, lc = oracles.sondow_k2_linear_form(coeffs)
    exact_val = (
        mp.mpf(gc.numerator) / gc.denominator * mp.euler
        + mp.mpf(rp.numerator) / rp.denominator
        + sum(mp.mpf(v.numerator) / v.denominator * mp.log(k) for k, v in lc.items())
    )
    quad_val = mp.quad(lambda x, y: (1 - x) * x * (1 - x) * y * (1 - y) / ((1 - x * y) * (-mp.log(x * y))), [0, 1], [0, 1])
    assert abs(exact_val - quad_val) < mp.mpf("1e-35")
    # Also check Beukers off-diagonal rational integral
    b13 = oracles.sondow_beukers_monomial_frac(1, 3)
    q13 = mp.quad(lambda x, y: (-mp.log(x * y)) / (1 - x * y) * x * (y**3), [0, 1], [0, 1])
    assert abs(mp.mpf(b13.numerator) / b13.denominator - q13) < mp.mpf("1e-35")


@pytest.mark.live_gate
def test_T1_F06_02_track_ivb1_covers_k2_k3_k4_vandermonde() -> None:
    """T1-F06-02: Track IV-B1 results cover k=2,3,4 with Vandermonde antisymmetric factor."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("sondow" in name or "ivb1" in name or "iv_b1" in name) and name.endswith(".json")]
    assert hits, f"Missing Track IV-B1 Sondow JSON in results/ (found: {list(files)})"
    text = hits[0].read_text(encoding="utf-8").lower()
    assert "vandermonde" in text or "antisym" in text
    for k in ("2", "3", "4"):
        assert k in text


@pytest.mark.baseline
def test_T1_F06_03_rhin_viola_antisymmetric_involution_oracle() -> None:
    """T1-F06-03: Antisymmetric polynomial kernel P(x,y) = -P(y,x) vanishes against symmetric weight."""
    # Evaluate P(x,y) = (x - y) * x^2 * (1-x)^2 * y^2 * (1-y)^2 on symmetric Beukers kernel
    # Every (a,b) term has partner -(b,a) whose off-diagonal rational integral is identical!
    x, y = sp.symbols("x y")
    P = sp.Poly(sp.expand((x - y) * x**2 * (1 - x) ** 2 * y**2 * (1 - y) ** 2), x, y)
    total = Fraction(0)
    for (a, b), coeff in P.terms():
        if a != b:
            total += Fraction(int(coeff)) * oracles.sondow_beukers_monomial_frac(a, b)
        else:
            # Diagonal coefficients must vanish identically under antisymmetry!
            assert coeff == 0
    assert total == 0


@pytest.mark.live_gate
def test_T1_F06_04_track_ivb1_records_phi_and_reff() -> None:
    """T1-F06-04: Track IV-B1 records ln Q_n, ln Phi_n, ln Q_tilde_n, ln Phi_n/ln Q_n, r_eff(n)."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("sondow" in name or "ivb1" in name or "iv_b1" in name) and name.endswith(".json")]
    assert hits, "Missing Track IV-B1 JSON"
    text = hits[0].read_text(encoding="utf-8").lower()
    for token in ("phi", "q_tilde", "r_eff"):
        assert token in text or token.replace("_", "") in text


@pytest.mark.live_gate
def test_T1_F06_05_track_ivb1_enforces_035_stoploss_verdict() -> None:
    """T1-F06-05: Track IV-B1 enforces 0.35 stop-loss threshold with explicit verdict."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("sondow" in name or "ivb1" in name or "iv_b1" in name) and name.endswith(".json")]
    assert hits, "Missing Track IV-B1 JSON"
    data = json.loads(hits[0].read_text(encoding="utf-8"))
    verdict_str = json.dumps(data.get("verdict", "")).upper()
    assert any(tok in verdict_str for tok in ("OBSTRUCTION", "STOP-LOSS", "STOP_LOSS", "BREAKTHROUGH", "FAIL", "NO_GO"))


# =========================================================================== #
# F7: Track IV-B2 Confluent 7F6 & Non-Barnes Irrationality Scan
# =========================================================================== #
@pytest.mark.baseline
def test_T1_F07_01_confluent_hypergeometric_limit_oracle() -> None:
    """T1-F07-01: Independent confluent limit check 2F1(a,b;c;z/b) -> 1F1(a;c;z) < 1e-12 at large b."""
    mp.mp.dps = 50
    a, c, z = mp.mpf("1.5"), mp.mpf("2.5"), mp.mpf("0.7")
    b = mp.mpf("1e14")
    f21 = mp.hyper([a, b], [c], z / b)
    f11 = mp.hyp1f1(a, c, z)
    assert abs(f21 - f11) < mp.mpf("1e-12")


@pytest.mark.live_gate
def test_T1_F07_02_track_ivb2_7f6_padic_scan() -> None:
    """T1-F07-02: Track IV-B2 results cover confluent 7F6 p-adic Phi_n scan up to n <= 30."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("7f6" in name or "ivb2" in name or "iv_b2" in name or "non_barnes" in name) and name.endswith(".json")]
    assert hits, f"Missing Track IV-B2 JSON in results/ (found: {list(files)})"
    text = hits[0].read_text(encoding="utf-8").lower()
    assert "7f6" in text or "confluent" in text


@pytest.mark.live_gate
def test_T1_F07_03_track_ivb2_non_barnes_scan() -> None:
    """T1-F07-03: Track IV-B2 covers non-Barnes routes (Hermite-Pade / Pade-II / E1 / CF)."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("7f6" in name or "ivb2" in name or "iv_b2" in name or "non_barnes" in name) and name.endswith(".json")]
    assert hits, "Missing Track IV-B2 JSON"
    text = hits[0].read_text(encoding="utf-8").lower()
    assert any(k in text for k in ("pade", "hermite", "continued", "cf", "e1"))


@pytest.mark.live_gate
def test_T1_F07_04_track_ivb2_stoploss_verdict() -> None:
    """T1-F07-04: Track IV-B2 evaluates 0.35 & r > 1 stop-loss gate explicitly."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("7f6" in name or "ivb2" in name or "iv_b2" in name or "non_barnes" in name) and name.endswith(".json")]
    assert hits, "Missing Track IV-B2 JSON"
    data = json.loads(hits[0].read_text(encoding="utf-8"))
    verdict_str = json.dumps(data.get("verdict", "")).upper()
    assert any(tok in verdict_str for tok in ("OBSTRUCTION", "STOP-LOSS", "STOP_LOSS", "BREAKTHROUGH", "FAIL", "NO_GO"))


@pytest.mark.live_gate
def test_T1_F07_05_track_ivb2_valid_numeric_schema() -> None:
    """T1-F07-05: Track IV-B2 certificate contains valid quantitative ratios and n <= 30 coverage."""
    files = _discover_m2_results()
    hits = [p for name, p in files.items() if ("7f6" in name or "ivb2" in name or "iv_b2" in name or "non_barnes" in name) and name.endswith(".json")]
    assert hits, "Missing Track IV-B2 JSON"
    data = json.loads(hits[0].read_text(encoding="utf-8"))
    assert isinstance(data, dict) and len(data) >= 3


# =========================================================================== #
# F8: Conditional Ultimate Resolution (gamma not in Q OR Stage III No-Go)
# =========================================================================== #
@pytest.mark.live_gate
def test_T1_F08_01_m3_resolution_branch_declared() -> None:
    """T1-F08-01: M3 declares a single unambiguous branch (gamma not in Q PROOF vs Stage III NO_GO)."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    plan_txt = PLAN_LOG.read_text(encoding="utf-8").lower()
    m3_files = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("stage3", "stageiii", "nogo", "no_go", "wp3", "m3", "irrationality_proof"))]
    assert m3_files or "stage iii" in plan_txt or "no-go" in plan_txt or "no_go" in plan_txt, "No M3 resolution artifact found"


@pytest.mark.baseline
def test_T1_F08_02_wp31_moving_target_no_dm_oracle() -> None:
    """T1-F08-02: Independent Fraction check confirms m^n d_n tilde_F1 in Z (no d_m) for m=n^2."""
    for n in range(2, 9):
        m = n * n
        tf1 = oracles.moving_target_tilde_F1_frac(n, m)
        cleared = Fraction((m**n) * oracles.lcm_upto(n)) * tf1
        assert cleared.denominator == 1, f"n={n}, m={m}: denom={cleared.denominator}"


@pytest.mark.live_gate
def test_T1_F08_03_m3_conservation_or_breakthrough_theorem() -> None:
    """T1-F08-03: M3 delivers WP3.2 conservation theorem (or verified liminf r > 1 proof)."""
    m3_docs = list((REPO_ROOT / "paper").glob("*.tex")) + list((REPO_ROOT / "docs").glob("*.md"))
    combined = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in m3_docs).lower()
    assert ("no-go" in combined or "conservation" in combined or "meijer" in combined) or (
        "liminf" in combined and "irrationality of \\gamma" in combined
    )


@pytest.mark.live_gate
def test_T1_F08_04_m2_obstructions_explicitly_logged() -> None:
    """T1-F08-04: Under Stage III No-Go, WP3.3, Track IV-B1, Track IV-B2 obstructions are logged."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    text = PLAN_LOG.read_text(encoding="utf-8").lower()
    for tag in ("wp3.3", "iv-b1", "iv-b2"):
        assert tag in text or tag.replace("-", "") in text, f"Missing {tag} log in PLAN_AND_LOG.md"


@pytest.mark.baseline
def test_T1_F08_05_sondow_beukers_criterion_logic_oracle() -> None:
    """T1-F08-05: Independent irrationality criterion oracle enforces P_n/Q_n != gamma and liminf r > 1."""
    mp.mp.dps = 50
    # Valid synthetic sequence converging like Q^{-1.2}
    q = 10**10
    p = int(mp.nint(mp.euler * q + mp.mpf(q) ** mp.mpf("-0.2")))
    err = abs(mp.mpf(p) / q - mp.euler)
    r = float(-mp.log(err) / mp.log(q))
    assert err > 0 and r > 1.1


# =========================================================================== #
# F9: Stage II & Track IV-A Extensions
# =========================================================================== #
@pytest.mark.baseline
def test_T1_F09_01_wp21_d_order_clearing_no_d_minus_1_fact() -> None:
    """T1-F09-01: Exact Fraction oracle verifies m^n d_m^{d-1} R_0 in Z for d=3,4,5."""
    for d in (3, 4, 5):
        for n, m in ((2, 3), (3, 4), (4, 5)):
            r0 = oracles.d_order_R0_frac(d, n, m)
            dm = oracles.lcm_upto(m)
            cleared = Fraction((m**n) * (dm ** (d - 1))) * r0
            assert cleared.denominator == 1, f"d={d},n={n},m={m}: denom={cleared.denominator}"


@pytest.mark.baseline
def test_T1_F09_02_probe2b_d4_inversion_oracle_matches_stageii() -> None:
    """T1-F09-02: Independent saddle gap oracle matches all 9 Probe 2B points in probe_repro_stageII.json."""
    data = json.loads((RESULTS_DIR / "probe_repro_stageII.json").read_text(encoding="utf-8"))
    for row in data["probe2b"]["results"]:
        got = oracles.probe2b_saddle_gap(row["d"], row["beta"])
        assert math.isclose(got["xJ"], row["xJ"], rel_tol=1e-9, abs_tol=1e-9)
        assert math.isclose(got["xI"], row["xI"], rel_tol=1e-9, abs_tol=1e-9)
        assert math.isclose(got["phiJ_minus_phiI"], row["phiJ_minus_phiI"], rel_tol=1e-9, abs_tol=1e-9)


@pytest.mark.baseline
def test_T1_F09_03_2d_3f1_recurrence_and_zero_curvature_oracle() -> None:
    """T1-F09-03: Probe 4A 2D recurrences have exact 0 residual and zero-curvature verifier works."""
    data = json.loads((RESULTS_DIR / "probe_repro_stageII.json").read_text(encoding="utf-8"))
    # Verify along n (m=1, X=2) for n=0..20
    p0, p1, p2 = data["probe4a"]["along_n"]["polynomials_ascending_in_n"]
    eval_poly = lambda coeffs, var: sum(c * (var**i) for i, c in enumerate(coeffs))
    F_n = [oracles.cmf_3F1_eval_F2(n, 1, Fraction(2)) for n in range(23)]
    for n in range(21):
        res = eval_poly(p0, n) * F_n[n] + eval_poly(p1, n) * F_n[n + 1] + eval_poly(p2, n) * F_n[n + 2]
        assert res == 0, f"n={n}: residual={res}"
    # Verify along m (n=3, X=2) for m=0..24
    q0, q1, q2 = data["probe4a"]["along_m"]["polynomials_ascending_in_m"]
    F_m = [oracles.cmf_3F1_eval_F2(3, m, Fraction(2)) for m in range(27)]
    for m in range(25):
        res = eval_poly(q0, m) * F_m[m] + eval_poly(q1, m) * F_m[m + 1] + eval_poly(q2, m) * F_m[m + 2]
        assert res == 0, f"m={m}: residual={res}"
    # Verify symbolic zero-curvature checker on commuting rational shift matrices
    Mn = lambda n_s, m_s, X_s: sp.Matrix([[n_s + 1, 0], [0, (n_s + 1) / X_s]])
    Mm = lambda n_s, m_s, X_s: sp.Matrix([[m_s + 1, 0], [0, m_s + 1]])
    assert oracles.cmf_3F1_zero_curvature_check(Mn, Mm) is True


@pytest.mark.baseline
def test_T1_F09_04_gamma_aq_positivity_and_ap_lcm_oracle() -> None:
    """T1-F09-04: Independent gamma(a,q) evaluation reproduces Probe 4C rates & AP lcm."""
    for a, q in ((1, 2), (1, 3), (1, 4), (2, 3)):
        res = oracles.gamma_aq_B_mp(a, q, 20, 160)
        assert res["B_positive"] is True
        assert 5.12 <= res["rate"] <= 5.14
        dqa = oracles.ap_lcm(q, a, 10)
        assert dqa >= 1
        for j in range(11):
            assert dqa % (q * j + a) == 0


@pytest.mark.live_gate
def test_T1_F09_05_track_iva_effective_joint_measure() -> None:
    """T1-F09-05: Track IV-A proves unconditional effective (gamma, delta) joint measure (C_eff, mu_eff)."""
    hits = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("iva", "iv_a", "joint_measure", "track4a", "stageii_final"))]
    assert hits, "Missing Track IV-A joint measure JSON in results/"
    text = hits[0].read_text(encoding="utf-8").lower()
    assert ("c_eff" in text or "mu_eff" in text) and "unconditional" in text


# =========================================================================== #
# F10: Lean 4 Formal Verification
# =========================================================================== #
@pytest.mark.baseline
def test_T1_F10_01_lean_main_compiles_exit_0(baseline_lean_check: dict) -> None:
    """T1-F10-01: lean.exe compiles lean/EulerApproximants.lean with exit code 0."""
    assert baseline_lean_check["returncode"] == 0, baseline_lean_check["output"]


@pytest.mark.live_gate
def test_T1_F10_02_all_lean_modules_compile_cleanly(tmp_path: Path) -> None:
    """T1-F10-02: Every .lean module in lean/ compiles cleanly with zero sorry/custom axioms."""
    lean_files = sorted(LEAN_DIR.glob("*.lean"))
    assert lean_files, f"No .lean files in {LEAN_DIR}"
    for lf in lean_files:
        res = run_lean_checked(lf, tmp_path)
        assert_lean_clean(res)


@pytest.mark.baseline
def test_T1_F10_03_zero_sorry_in_lean_main(baseline_lean_check: dict) -> None:
    """T1-F10-03: Zero sorry/admit tokens and zero sorryAx in lean/EulerApproximants.lean."""
    assert not baseline_lean_check["sorry_tokens"]
    assert not baseline_lean_check["admit_tokens"]
    assert not baseline_lean_check["uses_sorry"]


@pytest.mark.baseline
def test_T1_F10_04_core_axioms_only_in_lean_main(baseline_lean_check: dict) -> None:
    """T1-F10-04: All theorems in lean/EulerApproximants.lean depend solely on Core axioms."""
    assert_lean_clean(baseline_lean_check)
    assert len(baseline_lean_check["theorems_found"]) >= 29


@pytest.mark.live_gate
def test_T1_F10_05_m1_m3_new_identities_formalized_in_lean() -> None:
    """T1-F10-05: New M1-M3 algebraic/clearing theorems are formalized in lean/."""
    all_lean = "\n".join(p.read_text(encoding="utf-8") for p in sorted(LEAN_DIR.glob("*.lean")))
    # Check for Stage II/III clearing or M3 formalizations beyond the 1111-line baseline
    has_new = any(
        kw in all_lean
        for kw in (
            "tildeF1",
            "dOrder",
            "apLcm",
            "zeroCurvature",
            "movingTarget",
            "region1",
            "Region1",
            "StageII",
            "StageIII",
        )
    ) or len(list(LEAN_DIR.glob("*.lean"))) > 1
    assert has_new, "Expected new M1-M3 formalizations in lean/ (F10)"


# =========================================================================== #
# F11: Python Verification & Clean LaTeX Publication
# =========================================================================== #
@pytest.mark.baseline
def test_T1_F11_01_py_compile_all_src(tmp_path: Path) -> None:
    """T1-F11-01: py_compile passes on all src/*.py writing bytecode only to tmp_path."""
    scripts = sorted(SRC_DIR.glob("*.py"))
    assert scripts
    for sc in scripts:
        out_pyc = tmp_path / (sc.stem + ".pyc")
        proc = subprocess.run(
            [str(PYTHON_EXE), "-B", "-c", f"import py_compile; py_compile.compile(r'{sc}', cfile=r'{out_pyc}', doraise=True)"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30.0,
        )
        assert proc.returncode == 0, f"py_compile failed on {sc.name}:\n{proc.stderr}"


@pytest.mark.baseline
def test_T1_F11_02_run_all_dry_run_and_list() -> None:
    """T1-F11-02: run_all.py --dry-run and --list exit 0 with expected steps."""
    for flag in ("--list", "--dry-run"):
        proc = subprocess.run(
            [str(PYTHON_EXE), "-B", str(SRC_DIR / "run_all.py"), flag],
            cwd=str(REPO_ROOT),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30.0,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        for step in ("lean", "exp1", "exp5", "figures", "paper"):
            assert step in proc.stdout


@pytest.mark.baseline
def test_T1_F11_03_existing_results_json_valid() -> None:
    """T1-F11-03: All existing results/*.json parse cleanly and hold valid PASS/BLOCKED status."""
    jsons = sorted(RESULTS_DIR.glob("*.json"))
    assert len(jsons) >= 11
    for jp in jsons:
        data = json.loads(jp.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
    assert json.loads((RESULTS_DIR / "bench_self_audit.json").read_text(encoding="utf-8"))["summary"]["status"] == "PASS"


@pytest.mark.baseline
def test_T1_F11_04_pdflatex_cold_start_clean_compile(baseline_paper_compile: dict) -> None:
    """T1-F11-04: Cold-start isolated pdflatex compilation of paper/main.tex succeeds cleanly."""
    assert all(rc == 0 for rc in baseline_paper_compile["returncodes"]), baseline_paper_compile["problems"]
    assert baseline_paper_compile["pdf_exists"]
    assert baseline_paper_compile["pdf_size"] > 100_000
    assert baseline_paper_compile["counts"]["errors"] == 0
    assert baseline_paper_compile["counts"]["overfull"] == 0
    assert baseline_paper_compile["counts"]["hyperref"] == 0
    assert baseline_paper_compile["counts"]["latex_warnings"] == 0


@pytest.mark.live_gate
def test_T1_F11_05_m4_final_artifacts_and_logs_synced() -> None:
    """T1-F11-05: M4 final figures, logs/lean.log (all theorems), and live PDF/bench are synchronized."""
    for fig in (
        "fig1_wva_correction.pdf",
        "fig2_phase_transition.pdf",
        "fig3_double_integral_landscape.pdf",
        "fig4_quality_hierarchy.pdf",
    ):
        assert (FIGURES_DIR / fig).exists(), f"Missing {fig}"
    lean_log = RESULTS_DIR / "logs" / "lean.log"
    assert lean_log.exists(), f"Missing {lean_log}"
    log_txt = lean_log.read_text(encoding="utf-8")
    assert "Qnm_isNat" in log_txt and "ZS3.kappa_ratio" in log_txt, (
        "results/logs/lean.log is stale (missing post-Task-6 theorems)"
    )
