"""Task 3 gate: explicit lower bound for the WvA phase  |cos Phi_n(x,p)| >= n^{-o(1)}.

FAIL CRITERION (written before any implementation, per plan Task 3 Step 1)
--------------------------------------------------------------------------
PASS requires an *explicit* lower bound: for every fixed p >= 2 and every eps > 0 an
explicit N = N(eps,p) with |cos Phi_n(1,p)| >= n^{-eps} for all n >= N.  This is the
quantifier-explicit form of hypothesis (H) in paper/main.tex (Lemma 1.2 below).
Anything weaker -- in particular "the numerical scan shows |cos| is usually O(1)" --
is FAIL.  A single numerically observed dip is NOT a counterexample to (H) (the bound
is asymptotic and arbitrarily weak), so the verdict FAIL below means "not
established", never "refuted".

WHY THE CHECK IS EXPECTED TO FAIL
---------------------------------
(1.6) of docs/sprint1_theorems1-4_closure_draft.md fixes the phase only to
    Phi_n = a n^{(a-1)/a} sin(2 pi/a) + ((p-2)/2) n^{(a-2)/a} sin(4 pi/a)
            + pi/a - pi/2 + O(n^{(a-3)/a}),   a = p+3.
The expansion's absolute error is n^{(a-3)/a} -> infinity, while the requested
resolution is n^{-o(1)} = exp(-o(log n)).  At x = 1 the leading coefficients are
algebraic and the constant is a rational multiple of pi, so the hypothesis is an
effective lower bound for a linear form in pi and algebraic numbers n^{1/a}; no such
effective bound is known (this is the same circle of problems as effective
transcendence measures for pi).  Hence no proof is available and the gate is BLOCKED.

The numerics below only record the *actual* phase (computed from the exact saddle of
the Stirling-truncated integrand, the same convention as
src/exp1_wva_correction.py) and its agreement with (1.6); they cannot certify an
asymptotic lower bound.

Run:  py -3 src/verify_phase_lb.py
"""

from __future__ import annotations

import datetime as _dt
import json
import math
from pathlib import Path

from mpmath import mp, mpf, mpc, pi, cos, sin, log, loggamma, digamma

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "results" / "phase_lb_check.json"

mp.dps = 60

P_GRID = [2, 3, 4, 5, 6, 7, 8]
N_GRID = [100, 200, 400, 800, 1600]
# exp1_wva_correction.json -> asymptotics[n=400, p=0..6].cos_phase
EXP1_REFERENCE = [0.8241, -0.6117, -0.9777, -0.4549, -0.4096, -0.7420, -0.7378]


def _log_integrand(t: mpc, n: int, p: int, sign: int = 1) -> mpc:
    """Complex log of the saddle integrand at x = 1, up to an additive o(1).

    Mirrors src/exp1_wva_correction.py::exact_saddle_FIp (n!^(2-p) Gamma(t+n+1)^p /
    (Gamma(t+1)^(p+3) Gamma(n+1-t)^2) * (-4 pi^2 e^{sign 2 pi i t})), with log Gamma
    evaluated exactly by mpmath rather than by a truncated Stirling series.
    """
    a = p + 3
    return (
        (2 - p) * loggamma(n + 1)
        + p * loggamma(n + t + 1)
        - a * loggamma(t + 1)
        - 2 * loggamma(n - t + 1)
        + log(4 * pi * pi)
        + sign * 2j * pi * t
    )


def _d_log_integrand(t: mpc, n: int, p: int, sign: int = 1) -> mpc:
    a = p + 3
    return (
        p * digamma(n + t + 1)
        - a * digamma(t + 1)
        + 2 * digamma(n - t + 1)
        + sign * 2j * pi
    )


def _d2_log_integrand(t: mpc, n: int, p: int, sign: int = 1) -> mpc:
    from mpmath import polygamma

    a = p + 3
    return (
        p * polygamma(1, n + t + 1)
        - a * polygamma(1, t + 1)
        - 2 * polygamma(1, n - t + 1)
    )


def exact_saddle_phase(n: int, p: int) -> dict:
    """Return the phase (imaginary part) of the dominant saddle contribution."""
    a = p + 3
    scale = mpf(n) ** (mpf(a - 1) / a)
    t = scale * mpc(cos(2 * pi / a), sin(2 * pi / a))  # leading-order saddle
    for _ in range(200):
        f1 = _d_log_integrand(t, n, p)
        f2 = _d2_log_integrand(t, n, p)
        step = f1 / f2
        t -= step
        if abs(step) <= mpf(10) ** (-(mp.dps - 8)):
            break
    f1 = _d_log_integrand(t, n, p)
    f2 = _d2_log_integrand(t, n, p)
    log_val = _log_integrand(t, n, p) - mpf(1) / 2 * log(2 * pi * f2)
    phase = mp.im(log_val)
    return {
        "t_star_re": float(mp.re(t)),
        "t_star_im": float(mp.im(t)),
        "saddle_residual": float(abs(f1)),
        "phase": float(phase),
        "cos_phase": float(cos(phase)),
    }


def asymptotic_phase(n: int, p: int) -> float:
    """Leading two terms of (1.6) at x = 1 (float; only for the residual check)."""
    a = p + 3
    n1 = n ** ((a - 1) / a)
    n2 = n ** ((a - 2) / a)
    return (
        a * n1 * math.sin(2 * math.pi / a)
        + (p - 2) / 2.0 * n2 * math.sin(4 * math.pi / a)
        + math.pi / a
        - math.pi / 2
    )


def main() -> None:
    validation = []
    for p, ref in enumerate(EXP1_REFERENCE):
        got = exact_saddle_phase(400, p)
        validation.append(
            {
                "n": 400,
                "p": p,
                "cos_phase_computed": round(got["cos_phase"], 6),
                "cos_phase_exp1_json": ref,
                "abs_diff": round(abs(got["cos_phase"] - ref), 6),
            }
        )

    rows = []
    for p in P_GRID:
        a = p + 3
        for n in N_GRID:
            got = exact_saddle_phase(n, p)
            ph = got["phase"]
            ph_asym = asymptotic_phase(n, p)
            residual = ph - ph_asym
            abs_cos = abs(got["cos_phase"])
            rows.append(
                {
                    "p": p,
                    "a": a,
                    "n": n,
                    "phase_mod_2pi": ph % (2 * math.pi),
                    "cos_phase": round(got["cos_phase"], 10),
                    "abs_cos_phase": abs_cos,
                    "exponent_c": -math.log(abs_cos) / math.log(n) if abs_cos > 0 else None,
                    "phase_minus_asym": residual,
                    "residual_over_n_pow_3": residual / (n ** ((a - 3) / a)),
                    "saddle_residual": got["saddle_residual"],
                }
            )

    worst = min(rows, key=lambda r: r["abs_cos_phase"])

    result = {
        "task": "Task 3 - phase lower bound for Theorem 1(c)",
        "generated_utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "criterion": {
            "target": (
                "for every fixed p >= 2 and every eps > 0 there is N = N(eps,p) such that "
                "|cos Phi_n(1,p)| >= n^{-eps} for all n >= N"
            ),
            "equivalent": "explicit form of hypothesis (H): universal in p, then forall eps>0 exists N(eps,p) forall n>=N",
            "pass_condition": "explicit N(eps,p) plus proof of the bound (or an explicit eps-schedule)",
            "fail_condition": "no explicit lower bound derived => FAIL (BLOCKED), independent of numerics",
            "result": "FAIL",
            "result_meaning": "not established; not refuted",
        },
        "phase_law": {
            "latex": (
                r"\Phi_n(1,p)=a n^{(a-1)/a}\sin\frac{2\pi}{a}"
                r"+\frac{p-2}{2}n^{(a-2)/a}\sin\frac{4\pi}{a}"
                r"+\frac{\pi}{a}-\frac{\pi}{2}+O(n^{(a-3)/a})"
            ),
            "source": "docs/sprint1_theorems1-4_closure_draft.md (1.6)",
            "absolute_error_exponent": "(a-3)/a, i.e. n^{(a-3)/a} -> infinity",
        },
        "obstruction": {
            "resolution_needed": "n^{-eps} for every eps>0, i.e. Phi_n mod pi must be located beyond every power of n",
            "information_available": "n^{(a-3)/a} absolute phase error, which diverges; the expansion cannot locate Phi_n mod pi at all",
            "number_theoretic_reason": (
                "at x=1 the coefficients a sin(2pi/a) and ((p-2)/2) sin(4pi/a) are algebraic and "
                "the constant pi/a - pi/2 is a rational multiple of pi, so (H) is an effective lower "
                "bound for a linear form in pi and algebraic numbers n^{1/a} of size ~n^{(a-1)/a}; "
                "no effective bound of this type is known"
            ),
            "conclusion": "no explicit lower bound can be produced with current technology",
        },
        "numerics": {
            "validation_vs_exp1_json": validation,
            "validation_max_abs_diff": max(v["abs_diff"] for v in validation),
            "exact_phase_scan": rows,
            "min_abs_cos_phase": worst["abs_cos_phase"],
            "argmin_p": worst["p"],
            "argmin_n": worst["n"],
            "max_observed_exponent_c": max(
                r["exponent_c"] for r in rows if r["exponent_c"] is not None
            ),
            "max_observed_exponent_c_meaning": (
                "deepest dip in the finite scan: |cos Phi| ~ n^{-0.461} at the argmin point; "
                "a single dip is not a counterexample to the asymptotic n^{-o(1)} condition, "
                "which is why the verdict rests on the proof obstruction and not on these data"
            ),
            "validation_note": (
                "computed with exact mpmath loggamma/digamma; exp1 used a truncated Stirling series, "
                "hence the ~1e-3 differences in cos(phase)"
            ),
            "residual_order_note": (
                "phase_minus_asym / n^{(a-3)/a} stays O(0.02-0.75) over the scan, consistent with the "
                "O(n^{(a-3)/a}) error of (1.6); finite range only, no convergence claim"
            ),
            "note": "finite scan; cannot certify an asymptotic lower bound and is not used as evidence for PASS",
        },
        "verdict": "BLOCKED",
        "verdict_reason": (
            "The required phase lower bound (H) is not a consequence of the saddle-point expansion "
            "(its absolute phase error is n^{(a-3)/a}) and would be an effective Diophantine lower bound "
            "for a linear form in pi and algebraic n^{1/a}, which is unavailable. "
            "Paper fallback: unconditional one-sided bound r >= (p+3)(1-cos)/(n^{1/(p+3)} ln n); "
            "equality and exclusion of the WvA constant p+3 only under the explicit hypothesis (H) "
            "(Lemma 1.2). L163 is conditional: the WvA refutation is NOT unconditional, because an "
            "upper bound on r needs a lower bound on |F|, hence on |cos Phi_n|."
        ),
        "paper_action": {
            "theorem_1c_change": "r line downgraded to >= (1-o(1)); equality only under (H)",
            "theorem_title": "downgraded to 'Sharp Asymptotics and One-Sided Correction of Wolfs--Van Assche §5'",
            "lemma": "Lemma (phase non-degeneracy and equality case), hypothesis (H) explicit with forall-eps quantifiers",
            "line_133_change": (
                "refutation stated conditionally: 'not attained' only under (H); without (H) only the "
                "one-sided bound is established and attainability of p+3 along exponentially small "
                "|cos Phi_n| subsequences is left open"
            ),
        },
        "reproduce": "py -3 src/verify_phase_lb.py",
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"wrote {OUT_PATH}")
    print(f"validation max |diff| vs exp1 json: {result['numerics']['validation_max_abs_diff']:.2e}")
    print(f"min |cos Phi| in scan: {worst['abs_cos_phase']:.6f} at p={worst['p']}, n={worst['n']}")
    print("criterion: FAIL (no explicit lower bound) -> verdict BLOCKED")


if __name__ == "__main__":
    main()
