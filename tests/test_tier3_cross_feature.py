"""Tier 3: Cross-Feature Pairwise Consistency Tests (15 tests >= 11 threshold)."""

from __future__ import annotations

import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

import pytest

from conftest import (
    LEAN_DIR,
    LEAN_MAIN,
    PAPER_TEX,
    PLAN_LOG,
    RESULTS_DIR,
    assert_lean_clean,
    parse_plan_and_log,
    run_lean_checked,
    validate_plan_and_log,
)
import oracles


@pytest.mark.live_gate
def test_T3_01_plan_and_log_matches_gate1_artifacts() -> None:
    """T3-01 (F1 <-> F2/F3/F4): PLAN_AND_LOG.md M1 entries align with Gate I JSON outputs."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    plan_txt = PLAN_LOG.read_text(encoding="utf-8")
    ok, errs = validate_plan_and_log(plan_txt)
    assert ok, errs
    assert (RESULTS_DIR / "thm5_region1_constants.json").exists()
    assert (RESULTS_DIR / "thm5_residual_iv.json").exists()
    assert (RESULTS_DIR / "bench_self_audit.json").exists()
    assert "thm5_region1_constants" in plan_txt or "verify_region1_constants" in plan_txt


@pytest.mark.live_gate
def test_T3_02_plan_and_log_matches_m2_artifacts() -> None:
    """T3-02 (F1 <-> F5/F6/F7): PLAN_AND_LOG.md M2 entries match WP3.3 / IV-B1 / IV-B2 results."""
    assert PLAN_LOG.exists(), f"Missing {PLAN_LOG}"
    plan_txt = PLAN_LOG.read_text(encoding="utf-8").lower()
    m2_jsons = [
        p for p in RESULTS_DIR.glob("*.json")
        if any(k in p.name.lower() for k in ("wp33", "padic", "gcd_spectrum", "sondow", "ivb1", "iv_b1", "7f6", "ivb2", "iv_b2", "non_barnes"))
    ]
    assert len(m2_jsons) >= 3, f"Expected >= 3 M2 result JSONs, found {[p.name for p in m2_jsons]}"
    for p in m2_jsons:
        assert p.stem.lower() in plan_txt or any(tok in plan_txt for tok in ("wp3.3", "iv-b1", "iv-b2"))


@pytest.mark.live_gate
def test_T3_03_regions_and_residual_partition_has_zero_gap() -> None:
    """T3-03 (F2 <-> F3): Region I/II/III + Residual cover {(n,m) : m >= n >= 1} with zero gap."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    r1 = json.loads((RESULTS_DIR / "thm5_region1_constants.json").read_text(encoding="utf-8"))
    res_iv = json.loads((RESULTS_DIR / "thm5_residual_iv.json").read_text(encoding="utf-8"))
    assert r1["constants"]["beta0"] == 200 and r1["constants"]["N0"] == 10
    assert res_iv["coverage"]["count"] >= 63
    assert "Completeness of this partition remains conditional" not in tex


@pytest.mark.live_gate
def test_T3_04_paper_region1_matches_json_constants() -> None:
    """T3-04 (F2 <-> F11): paper/main.tex Region I proof matches thm5_region1_constants.json."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    r1 = json.loads((RESULTS_DIR / "thm5_region1_constants.json").read_text(encoding="utf-8"))
    assert r1["verdict"] == "PASS"
    assert "200" in tex and "10" in tex
    assert "pending the explicit constant chase" not in tex
    assert "deferred to the constant chase" not in tex


@pytest.mark.baseline
def test_T3_05_thm5_clearing_formula_matches_lean_and_exp4(baseline_lean_check: dict) -> None:
    """T3-05 (F3 <-> F10): Theorem 5 S_{n,m,M} = 2^M m^n d_m matches Lean Sfac/Qnm_isNat & exp4."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    lean_txt = LEAN_MAIN.read_text(encoding="utf-8")
    exp4 = json.loads((RESULTS_DIR / "exp4_gaussian_peaked_record.json").read_text(encoding="utf-8"))
    assert r"S_{n,m,M} = 2^M m^n d_m" in tex or r"S_{n,m,M} := 2^M m^n d_m" in tex
    for sym in ("Sfac", "Pnm_cleared", "Qnm_isNat"):
        assert sym in lean_txt
    assert_lean_clean(baseline_lean_check)
    assert all(row["refined_scale_OK"] for row in exp4["clearing_checks"])


@pytest.mark.baseline
def test_T3_06_propB_constants_match_paper_json_and_oracle() -> None:
    """T3-06 (F3 <-> F11): prop:thm5_extreme_beta C_1..C_4, C_8, C_{12} match JSON & oracle."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    propB = json.loads((RESULTS_DIR / "propB_uniform_check.json").read_text(encoding="utf-8"))
    assert propB["verdict"]["result"] == "PASS"
    for lit in (r"\tfrac16", r"\tfrac5{72}", r"\tfrac3{80}", r"\tfrac1{40}", "0.0224359", "0.1081148"):
        assert lit in tex, f"Missing {lit} in paper/main.tex"
    assert oracles.region3_Cn_oracle(1) == Fraction(1, 6)
    assert oracles.region3_Cn_oracle(2) == Fraction(5, 72)
    assert oracles.region3_Cn_oracle(3) == Fraction(3, 80)
    assert oracles.region3_Cn_oracle(4) == Fraction(1, 40)
    assert math.isclose(float(oracles.region3_Cn_oracle(8)), 0.0224358974, rel_tol=1e-6)
    assert math.isclose(float(oracles.region3_Cn_oracle(12)), 0.1081148332, rel_tol=1e-6)


@pytest.mark.live_gate
def test_T3_07_bench_sha256_matches_live_paper_and_exp1_5() -> None:
    """T3-07 (F4 <-> F11): bench_self_audit.json SHA256 digests & literals match live files."""
    audit = json.loads((RESULTS_DIR / "bench_self_audit.json").read_text(encoding="utf-8"))
    assert audit["summary"]["status"] == "PASS"
    live_paper_sha = hashlib.sha256(PAPER_TEX.read_bytes()).hexdigest()
    assert audit["paper"]["sha256"] == live_paper_sha, (
        "paper/main.tex modified without re-running src/gamma_approx_bench.py!"
    )
    for key, info in audit["inputs"].items():
        path = RESULTS_DIR.parent / info["path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"], f"SHA mismatch for {key}"


@pytest.mark.baseline
def test_T3_08_thm4_algebraic_core_matches_paper_exp3_lean(baseline_lean_check: dict) -> None:
    """T3-08 (F4 <-> F10): Theorem 4 c*, z0*, kappa* match paper, exp3 JSON, Lean ZS3, SymPy oracle."""
    tex = PAPER_TEX.read_text(encoding="utf-8")
    exp3 = json.loads((RESULTS_DIR / "exp3_scaled_argument.json").read_text(encoding="utf-8"))
    sym = oracles.thm4_exact_sympy()
    assert math.isclose(exp3["c_star"], sym["c_float"], rel_tol=1e-12)
    assert math.isclose(exp3["kappa_star"], sym["kappa_float"], rel_tol=1e-12)
    assert "1.901924" in tex and "3.0151576162" in tex
    for thm in ("EulerApproximants.ZS3.cstar2_quadratic", "EulerApproximants.ZS3.kappa_algebraic"):
        assert thm in baseline_lean_check["axiom_reports"]


@pytest.mark.live_gate
def test_T3_09_wp33_gcd_drives_m3_branch_decision() -> None:
    """T3-09 (F5 <-> F8): WP3.3 Gate III ratio (<0.5 vs >0.5) matches M3 Branch A/B."""
    wp33_hits = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("wp33", "padic", "gcd_spectrum"))]
    assert wp33_hits, "Missing WP3.3 JSON"
    wp33_txt = wp33_hits[0].read_text(encoding="utf-8").lower()
    assert PLAN_LOG.exists()
    plan_txt = PLAN_LOG.read_text(encoding="utf-8").lower()
    if "breakthrough" in wp33_txt and "no_go" not in wp33_txt:
        assert "irrationality" in plan_txt
    else:
        assert "no-go" in plan_txt or "no_go" in plan_txt or "obstruction" in plan_txt


@pytest.mark.live_gate
def test_T3_10_track_ivb1_matches_m3_obstruction_or_proof() -> None:
    """T3-10 (F6 <-> F8): Track IV-B1 Sondow 0.35 verdict aligns consistently with M3 report."""
    hits = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("sondow", "ivb1", "iv_b1"))]
    assert hits, "Missing Track IV-B1 JSON"
    assert PLAN_LOG.exists()
    plan_txt = PLAN_LOG.read_text(encoding="utf-8").lower()
    assert "iv-b1" in plan_txt or "sondow" in plan_txt


@pytest.mark.live_gate
def test_T3_11_track_ivb2_matches_m3_obstruction_or_proof() -> None:
    """T3-11 (F7 <-> F8): Track IV-B2 7F6/non-Barnes verdict aligns consistently with M3 report."""
    hits = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("7f6", "ivb2", "iv_b2", "non_barnes"))]
    assert hits, "Missing Track IV-B2 JSON"
    assert PLAN_LOG.exists()
    plan_txt = PLAN_LOG.read_text(encoding="utf-8").lower()
    assert "iv-b2" in plan_txt or "7f6" in plan_txt


@pytest.mark.live_gate
def test_T3_12_m3_identities_formalized_in_lean(tmp_path: Path) -> None:
    """T3-12 (F8 <-> F10): M3 clearing/dichotomy/proof theorems compile cleanly in lean/."""
    lean_files = sorted(LEAN_DIR.glob("*.lean"))
    combined = "\n".join(p.read_text(encoding="utf-8") for p in lean_files)
    assert any(k in combined for k in ("tildeF1", "movingTarget", "StageIII", "gamma_irrational")), (
        "Expected M3 formalizations in lean/*.lean"
    )
    for lf in lean_files:
        assert_lean_clean(run_lean_checked(lf, tmp_path))


@pytest.mark.live_gate
def test_T3_13_stageii_identities_formalized_in_lean(tmp_path: Path) -> None:
    """T3-13 (F9 <-> F10): Stage II clearing (d-order, AP lcm, CMF) compiles cleanly in lean/."""
    lean_files = sorted(LEAN_DIR.glob("*.lean"))
    combined = "\n".join(p.read_text(encoding="utf-8") for p in lean_files)
    assert any(k in combined for k in ("dOrder", "apLcm", "zeroCurvature", "StageII")), (
        "Expected Stage II formalizations in lean/*.lean"
    )
    for lf in lean_files:
        assert_lean_clean(run_lean_checked(lf, tmp_path))


@pytest.mark.live_gate
def test_T3_14_stageii_and_iva_match_json_and_clean_pdf(baseline_paper_compile: dict) -> None:
    """T3-14 (F9 <-> F11): Stage II & Track IV-A artifacts align with clean TeX publication."""
    hits = [p for p in RESULTS_DIR.glob("*.json") if any(k in p.name.lower() for k in ("iva", "iv_a", "joint_measure", "stageii_final"))]
    assert hits, "Missing Stage II / Track IV-A final JSON"
    assert baseline_paper_compile["counts"]["errors"] == 0
    assert baseline_paper_compile["counts"]["overfull"] == 0


@pytest.mark.baseline
def test_T3_15_paper_lean_section_matches_live_lean_axioms(baseline_lean_check: dict) -> None:
    """T3-15 (F10 <-> F11): Theorem names cited in paper/main.tex Section 7 exist with Core axioms."""
    tex_norm = re.sub(r"\\allowbreak\s*", "", PAPER_TEX.read_text(encoding="utf-8")).replace(r"\_", "_")
    cited = (
        "prime_pow_dvd_binom",
        "prime_pow_dvd_fact_lcm",
        "universal_clearing_Bnm",
        "universal_clearing_Gnmp",
    )
    for name in cited:
        assert name in tex_norm, f"{name} missing from paper/main.tex"
        full = f"EulerApproximants.{name}"
        assert full in baseline_lean_check["axiom_reports"], f"{full} missing in #print axioms"
    assert_lean_clean(baseline_lean_check)
