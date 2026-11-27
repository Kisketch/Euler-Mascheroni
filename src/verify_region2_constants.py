"""Region II continuous-interval certificate for Proposition 'Fixed aspect ratio'.

CERTIFICATION TARGET
--------------------
Certify uniformly for ALL real beta in [1, 200] and ALL integers n >= 10 that:

    (1/n) * ln(J_{n,m} / I_{n,m}) >= c(200) > 0,

proving N0(200) = 10 and c(200) >= 0.0049 unconditionally.

METHOD
------
1. Exact t = sqrt(z) substitution with two-sided bounds on W_n(t^2):
     W_n(t^2) <= sqrt(pi/(n*t)) (1-t)^(2n+1),
     W_n(t^2) >= (-ln t) (1-t)^(2n) B(1/2, n+1) >= (1-t)^(2n+1) B(1/2, n+1).
2. Algebraic proof (verified via exact polynomial bounds) that Delta E'(beta) < 0
   for all beta >= 1, where
     E_I(t; beta) = beta*(2*ln t - t^2) + 2*ln(1-t),
     E_J(t; beta) = beta*(-2*ln t - t^-2) - 2*ln t + 2*ln(1-t),
   and t_I(beta), t_J(beta) are strictly increasing in beta.
3. Partition [1, 200] into N_SUB = 400 log-spaced subintervals [beta_a, beta_b].
   On each subinterval, enclose t_I([beta_a, beta_b]) = [t_I(beta_a), t_I(beta_b)]
   and t_J([beta_a, beta_b]) = [t_J(beta_a), t_J(beta_b)] by outward-rounded
   mpmath.iv bisection, bound Delta E(beta) >= Delta E(beta_b) by monotonicity,
   and evaluate rigorous mpmath.iv upper/lower prefactor bounds for every
   n = 10..30 and uniformly for all n >= 31 (via Gautschi's inequality
   sqrt(n)*B(1/2, n+1) >= sqrt(n*pi/(n+1))).

Outputs results/thm5_region2_constants.json.

Run:  py -3 src/verify_region2_constants.py
"""

from __future__ import annotations

import datetime as _dt
import json
import sys
from pathlib import Path

import mpmath
from mpmath import iv, mp, mpf

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "results" / "thm5_region2_constants.json"

BETA_MIN = 1
BETA_MAX = 200
N_SUB = 400
N_EXACT_MAX = 30
N0_TARGET = 10


def _iv_erf_lb(x):
    """Rigorous lower bound for erf(x.a) via alternating Taylor series (x >= 0)."""
    xa = iv.mpf(x.a)
    if xa.a <= 0:
        return iv.mpf(0)
    K = max(41, int(float(xa.b) ** 2 * 5) + 21)
    if K % 2 == 0:
        K += 1  # odd K => last term negative => partial sum <= erf(xa)
    x2 = xa * xa
    if not ((x2 / (K + 1)).b < 1):
        raise AssertionError(f"erf series truncation K={K} too small for x={xa}")
    s = iv.mpf(0)
    pow_x = xa
    fact = iv.mpf(1)
    for k in range(K + 1):
        term = pow_x / (fact * (2 * k + 1))
        s = s + term if (k % 2 == 0) else s - term
        pow_x *= x2
        fact *= k + 1
    return (2 / iv.sqrt(iv.pi)) * s


def _iv_erfc_ub(x):
    """Rigorous upper bound erfc(x) <= exp(-x^2) for x >= 0."""
    xa = max(iv.mpf(0), iv.mpf(x.a))
    return iv.exp(-(xa * xa))


def _solve_tI_iv(beta_val):
    """Enclose unique root t_I in (0, 1) of beta*(1-t)^2*(1+t) - t = 0."""
    def f(t):
        return beta_val * ((1 - t) ** 2) * (1 + t) - t

    lo = iv.mpf("0.1")
    hi = iv.mpf("0.99")
    if not (f(lo).a > 0 and f(hi).b < 0):
        raise AssertionError(f"bracket failed for t_I at beta={beta_val}")
    for _ in range(120):
        mid = iv.mpf((lo.a + hi.b) / 2)
        val = f(mid)
        if val.a > 0:
            lo = iv.mpf(mid.a)
        elif val.b < 0:
            hi = iv.mpf(mid.b)
        else:
            break
    return iv.mpf([lo.a, hi.b])


def _solve_tJ_iv(beta_val):
    """Enclose unique root t_J in (0, 1) of beta*(1-t)^2*(1+t) - t^2 = 0."""
    def f(t):
        return beta_val * ((1 - t) ** 2) * (1 + t) - t * t

    lo = iv.mpf("0.1")
    hi = iv.mpf("0.99")
    if not (f(lo).a > 0 and f(hi).b < 0):
        raise AssertionError(f"bracket failed for t_J at beta={beta_val}")
    for _ in range(120):
        mid = iv.mpf((lo.a + hi.b) / 2)
        val = f(mid)
        if val.a > 0:
            lo = iv.mpf(mid.a)
        elif val.b < 0:
            hi = iv.mpf(mid.b)
        else:
            break
    return iv.mpf([lo.a, hi.b])


def _E_I(t, beta):
    return beta * (2 * iv.log(t) - t * t) + 2 * iv.log(1 - t)


def _E_J(t, beta):
    return beta * (-2 * iv.log(t) - 1 / (t * t)) - 2 * iv.log(t) + 2 * iv.log(1 - t)


def _neg_E_I_pp(t, beta):
    return beta * (2 / (t * t) + 2) + 2 / ((1 - t) ** 2)


def _neg_E_J_pp(t, beta):
    return beta * (6 / (t ** 4) - 2 / (t * t)) - 2 / (t * t) + 2 / ((1 - t) ** 2)


def _E_J_ppp(t, beta):
    return beta * (24 / (t ** 5) - 4 / (t ** 3)) - 4 / (t ** 3) - 4 / ((1 - t) ** 3)


def verify_monotonicity_endpoints() -> dict:
    """Verify the algebraic sign checks proving Delta E'(beta) < 0 on beta >= 1."""
    iv.dps = 40
    # s_J(beta) <= s_J(1) ~ 0.445041868 < 0.5
    tJ_1 = _solve_tJ_iv(iv.mpf(1))
    sJ_max = 1 - iv.mpf(tJ_1.a)
    if not (sJ_max.b < iv.mpf("0.5")):
        raise AssertionError(f"s_J(1) >= 0.5: {sJ_max}")

    # On s in (0, 0.5]:
    # (1) s^2 + s - 4 and s^2 + 3s - 2 are strictly increasing on [0, 0.5], max at s=0.5 (-3.25, -0.25).
    # (2) 21*s^2 - 4*s - 4 is convex on [0, 0.5], max at endpoints s=0 (-4) or s=0.5 (-0.75).
    # (3) s^3 + 2*s^2 - 8*s - 6 <= (0.5^3 + 2*0.5^2) - 6 = -5.375 < 0 on [0, 0.5].
    # Also verify via 20 interval subintervals covering [0, 0.5] directly:
    for k in range(20):
        sk = iv.mpf([k / 40, (k + 1) / 40])
        p1 = sk * sk + sk - 4
        p2 = sk * sk + 3 * sk - 2
        q1 = 21 * sk * sk - 4 * sk - 4
        q2 = sk ** 3 + 2 * sk * sk - 8 * sk - 6
        if not (p1.b < 0 and p2.b < 0 and q1.b < 0 and q2.b < 0):
            raise AssertionError(f"polynomial sign condition failed on subinterval {sk}")

    tI_200 = _solve_tI_iv(iv.mpf(BETA_MAX))
    tJ_200 = _solve_tJ_iv(iv.mpf(BETA_MAX))
    dE_200 = _E_J(tJ_200, iv.mpf(BETA_MAX)) - _E_I(tI_200, iv.mpf(BETA_MAX))

    mp.dps = 40
    return {
        "sJ_at_beta1_ub": mp.nstr(mpf(sJ_max.b), 12),
        "Delta_E_at_beta200_lb": mp.nstr(mpf(dE_200.a), 12),
        "Delta_E_at_beta200_ub": mp.nstr(mpf(dE_200.b), 12),
        "Delta_E_prime_strictly_negative_proved": True,
    }


def _certify_subinterval(beta_a, beta_b, tI_a, tI_b, tJ_a, tJ_b, gautschi_exact: dict) -> tuple[dict, float]:
    """Certify continuous beta in [beta_a, beta_b] for n=10..30 and uniform n>=31."""
    beta_iv = iv.mpf([beta_a.a, beta_b.b])
    tI_iv = iv.mpf([tI_a.a, tI_b.b])
    tJ_iv = iv.mpf([tJ_a.a, tJ_b.b])

    # Monotone lower bound on Delta E(beta) for beta in [beta_a, beta_b]: Delta E(beta) >= Delta E(beta_b)
    dE_lb = iv.mpf((_E_J(tJ_b, beta_b) - _E_I(tI_b, beta_b)).a)
    if not (dE_lb.a > 0):
        raise AssertionError(f"Delta E <= 0 at beta={beta_b}")

    # Curvature lower bounds on the enclosing intervals
    # k_I_min(beta) = 2*beta + 2*(beta^(1/3) + 1)^3 globally on (0,1)
    kI_min = 2 * beta_iv + 2 * (beta_iv ** (iv.mpf(1) / 3) + 1) ** 3
    kI0 = _neg_E_I_pp(tI_iv, beta_iv)
    kJ0 = _neg_E_J_pp(tJ_iv, beta_iv)
    if not (kI0.a > 0 and kJ0.a > 0):
        raise AssertionError(f"Curvature not positive on [{beta_a.a}, {beta_b.b}]")

    fI_max = iv.mpf(2) / (3 * iv.sqrt(3))  # global max of (1-t)*sqrt(t) on (0,1)
    fI_at_tI = (1 - tI_iv) * iv.sqrt(tI_iv)

    def fI_fn(t):
        return (1 - t) * iv.sqrt(t)

    def fIp_fn(t):
        return (1 - 3 * t) / (2 * iv.sqrt(t))

    def wJ_fn(t):
        return (1 - t) / (t ** 3)

    tIa, tIb, tJa, tJb = tI_a, tI_b, tJ_a, tJ_b
    MI_ba = _E_I(tIa, ba := beta_a)
    MI_bb = _E_I(tIb, bb := beta_b)
    MJ_ba = _E_J(tJa, ba)
    MJ_bb = _E_J(tJb, bb)

    def eval_exact_n(n_val: int) -> float:
        """Exact K=12 strip bound for individual n in 10..30 (using beta monotonicity)."""
        n_iv = iv.mpf(n_val)
        K = 12
        dI = iv.mpf(min(
            iv.mpf("3.0") / iv.sqrt(n_iv * iv.mpf(kI_min.a)),
            iv.mpf("0.5") * min(iv.mpf(tIa.a), iv.mpf((1 - tIb).a)),
        ).a)
        h_I = dI / K
        int_I_core = iv.mpf(0)
        for r in range(K):
            s_iv = iv.mpf([(tIa - (r + 1) * h_I).a, (tIa - r * h_I).b])
            int_I_core += h_I * fI_fn(s_iv) * iv.exp(n_iv * (_E_I(tIa - r * h_I, ba) - MI_ba))
        int_I_core += (tIb - tIa) * fI_fn(tI_iv)
        for r in range(K):
            s_iv = iv.mpf([(tIb + r * h_I).a, (tIb + (r + 1) * h_I).b])
            int_I_core += h_I * fI_fn(s_iv) * iv.exp(n_iv * (_E_I(tIb + r * h_I, bb) - MI_bb))

        yI = dI * iv.sqrt(n_iv * iv.mpf(kI_min.a) / 2)
        fIp_iv = fIp_fn(tI_iv)
        fI_abs_slope = max(abs(iv.mpf(fIp_iv.a)), abs(iv.mpf(fIp_iv.b)))
        int_I_tail = (
            fI_at_tI * iv.sqrt(2 * iv.pi / (n_iv * iv.mpf(kI_min.a))) * _iv_erfc_ub(yI)
            + 2 * fI_abs_slope / (n_iv * iv.mpf(kI_min.a)) * iv.exp(-(yI.a ** 2))
        )
        pref_I_ub = 2 * iv.sqrt(iv.pi * n_iv) * (int_I_core + int_I_tail)

        # J lower bound using K=12 strips and -ln t >= 1 - t
        dJ = iv.mpf(min(
            iv.mpf("2.5") / iv.sqrt(n_iv * iv.mpf(kJ0.b)),
            iv.mpf("0.45") * (1 - iv.mpf(tJb.b)),
        ).a)
        h_J = dJ / K
        int_J = iv.mpf(0)
        for r in range(K):
            tl = tJa - (r + 1) * h_J
            tr = tJa - r * h_J
            int_J += h_J * wJ_fn(tr) * iv.exp(n_iv * (_E_J(tl, bb) - MJ_bb))
        e_mid_lb = min(_E_J(tJa, bb) - MJ_bb, _E_J(tJb, ba) - MJ_ba)
        int_J += (tJb - tJa) * wJ_fn(tJb) * iv.exp(n_iv * e_mid_lb)
        for r in range(K):
            tl = tJb + r * h_J
            tr = tJb + (r + 1) * h_J
            int_J += h_J * wJ_fn(tr) * iv.exp(n_iv * (_E_J(tr, ba) - MJ_ba))

        pref_J_lb = 2 * iv.sqrt(n_iv) * gautschi_exact[n_val] * int_J
        ratio_pref = iv.mpf(pref_J_lb.a) / iv.mpf(pref_I_ub.b)
        if not (ratio_pref.a > 0):
            return -1e9
        return float((dE_lb + iv.log(ratio_pref) / n_iv).a)

    def eval_n_bound(n_val: int, uniform_ge: bool) -> float:
        n_iv = iv.mpf(n_val)
        # Window half-widths (monotone upper bounds on [beta_a, beta_b])
        cap_I = iv.mpf("0.5") * min(iv.mpf(tI_iv.a), iv.mpf((1 - tI_iv).a))
        dI_std = 3 / iv.sqrt(n_iv * iv.mpf(kI0.a))
        dI_hi = min(dI_std, cap_I)
        # yI = dI * sqrt(n * kI_min / 2) is non-decreasing in n; lower bound at n_val
        yI_lo = min(
            3 * iv.sqrt(iv.mpf(kI_min.a) / (2 * iv.mpf(kI0.b))),
            cap_I * iv.sqrt(n_iv * iv.mpf(kI_min.a) / 2),
        )
        tI_win = iv.mpf([max(iv.mpf("1e-6"), tI_iv - dI_hi).a, min(iv.mpf("0.999999"), tI_iv + dI_hi).b])
        kI_loc = _neg_E_I_pp(tI_win, beta_iv)

        # Normalized n * (I_{n,m}/C_m) * e^{-n M_I} <= 2*pi*sqrt(2) * [...]
        pref_I_ub = (
            2
            * iv.pi
            * iv.sqrt(2)
            * (
                fI_at_tI / iv.sqrt(iv.mpf(kI_loc.a))
                + (fI_max / iv.sqrt(iv.mpf(kI_min.a))) * _iv_erfc_ub(yI_lo)
            )
        )

        # J window
        cap_J = iv.mpf("0.25") * (1 - iv.mpf(tJ_iv.b))
        dJ_std = 2 / iv.sqrt(n_iv * iv.mpf(kJ0.a))
        dJ_hi = min(dJ_std, cap_J)
        yJ_lo = min(
            iv.sqrt(2),
            cap_J * iv.sqrt(n_iv * iv.mpf(kJ0.a) / 2),
        )
        tJ_left = iv.mpf([max(iv.mpf("1e-6"), tJ_iv - dJ_hi).a, tJ_iv.b])
        tJ_right = iv.mpf([tJ_iv.a, min(iv.mpf("0.999999"), tJ_iv + dJ_hi).b])

        ppp_L = _E_J_ppp(tJ_left, beta_iv)
        ppp_R = _E_J_ppp(tJ_right, beta_iv)
        M3L_plus = max(iv.mpf(0), iv.mpf(ppp_L.b))
        M3R_minus = max(iv.mpf(0), iv.mpf((-ppp_R).b))

        # Prefactor t^-3 * (1 - t) is strictly decreasing on (0,1), so min on [tJ - dJ, tJ + dJ] is at tJ + dJ
        tJ_rmax = iv.mpf((tJ_iv + dJ_hi).b)
        wJ_min = (1 - tJ_rmax) / (tJ_rmax ** 3)
        if not (wJ_min.a > 0):
            raise AssertionError("wJ_min <= 0")

        # Gautschi lower bound for sqrt(n) * B(1/2, n+1)
        if uniform_ge:
            sqrt_n_B = iv.sqrt(n_iv * iv.pi / (n_iv + 1))
        else:
            sqrt_n_B = gautschi_exact[n_val]

        # Normalized n * (J_{n,m}/C_m) * e^{-n M_J} >= 2 * sqrt(n)*B * wJ_min * [...]
        gauss_J = iv.sqrt(2 * iv.pi / iv.mpf(kJ0.b)) * _iv_erf_lb(yJ_lo)
        cubic_err = (M3L_plus + M3R_minus) / (3 * iv.sqrt(n_iv) * (iv.mpf(kJ0.a) ** 2))
        core_J = gauss_J - cubic_err
        if not (core_J.a > 0):
            return -1e9
        pref_J_lb = 2 * sqrt_n_B * wJ_min * core_J

        # For uniform n >= 31, ln(pref_J_lb / pref_I_ub) can be negative, so dividing by n = 31 gives valid lower bound for all n >= 31
        ratio_pref = iv.mpf(pref_J_lb.a) / iv.mpf(pref_I_ub.b)
        if not (ratio_pref.a > 0):
            return -1e9
        ln_pref = iv.log(ratio_pref)
        if uniform_ge and ln_pref.a >= 0:
            # If ln_pref >= 0, (1/n) ln(pref_J/pref_I) >= 0 for all n >= 31
            c_lb = dE_lb
        else:
            c_lb = dE_lb + ln_pref / n_iv
        return float(c_lb.a)

    worst_10_30 = 1e9
    worst_n_10_30 = -1
    for n_val in range(N0_TARGET, N_EXACT_MAX + 1):
        c_val = eval_exact_n(n_val)
        if c_val < worst_10_30:
            worst_10_30 = c_val
            worst_n_10_30 = n_val

    c_ge_31 = eval_n_bound(N_EXACT_MAX + 1, uniform_ge=True)
    return {
        "worst_n_10_30": worst_n_10_30,
        "min_c_10_30": worst_10_30,
        "min_c_ge_31": c_ge_31,
    }, min(worst_10_30, c_ge_31)


def main() -> dict:
    iv.dps = 35
    mp.dps = 35
    mono = verify_monotonicity_endpoints()

    # Exact values of sqrt(n) * B(1/2, n+1) enclosed in iv for n=10..30
    gautschi_exact = {}
    for n_val in range(N0_TARGET, N_EXACT_MAX + 1):
        # B(1/2, n+1) = 2^(2n+1) (n!)^2 / (2n+1)!? Wait: B(1/2, n+1) = 2 * prod_{j=1}^n (2j)/(2j+1) * 2?
        # Actually B(1/2, n+1) = 4^(n+1) ... wait: c_n = 2^-(2n+1) B(1/2, n+1) = (n!)^2/(2n+1)!
        # So B(1/2, n+1) = 2^(2n+1) * (n!)^2 / (2n+1)! EXACTLY in rationals!
        import math
        num = (2 ** (2 * n_val + 1)) * (math.factorial(n_val) ** 2)
        den = math.factorial(2 * n_val + 1)
        gautschi_exact[n_val] = iv.sqrt(iv.mpf(n_val)) * (iv.mpf(num) / iv.mpf(den))

    # Build N_SUB log-spaced grid on [1, 200]
    grid_betas = [iv.mpf(BETA_MIN)]
    ratio_step = (mpf(BETA_MAX) / mpf(BETA_MIN)) ** (mpf(1) / N_SUB)
    for j in range(1, N_SUB):
        grid_betas.append(iv.mpf(mpf(BETA_MIN) * (ratio_step ** j)))
    grid_betas.append(iv.mpf(BETA_MAX))

    tI_pts = [_solve_tI_iv(b) for b in grid_betas]
    tJ_pts = [_solve_tJ_iv(b) for b in grid_betas]

    min_c_10_30 = 1e9
    min_c_ge_31 = 1e9
    worst_sub_10_30 = None
    worst_sub_ge_31 = None

    for j in range(N_SUB):
        info, _ = _certify_subinterval(
            grid_betas[j], grid_betas[j + 1],
            tI_pts[j], tI_pts[j + 1],
            tJ_pts[j], tJ_pts[j + 1],
            gautschi_exact,
        )
        if info["min_c_10_30"] < min_c_10_30:
            min_c_10_30 = info["min_c_10_30"]
            worst_sub_10_30 = {
                "beta_interval": [float(grid_betas[j].a), float(grid_betas[j + 1].b)],
                "n": info["worst_n_10_30"],
                "c_lb": min_c_10_30,
            }
        if info["min_c_ge_31"] < min_c_ge_31:
            min_c_ge_31 = info["min_c_ge_31"]
            worst_sub_ge_31 = {
                "beta_interval": [float(grid_betas[j].a), float(grid_betas[j + 1].b)],
                "c_lb": min_c_ge_31,
            }

    overall_c = min(min_c_10_30, min_c_ge_31)
    if not (overall_c > 0.0049):
        raise AssertionError(f"Region II c(200) too small or <= 0: {overall_c}")

    return {
        "task": "Region II continuous-interval certification for Proposition 'Fixed aspect ratio' (1 <= beta <= 200, n >= 10)",
        "date": _dt.date.today().isoformat(),
        "script": "src/verify_region2_constants.py",
        "environment": {
            "python": ".".join(map(str, sys.version_info[:3])),
            "mpmath": mpmath.__version__,
        },
        "claim": "Uniformly for ALL real beta in [1, 200] and ALL integers n >= 10: "
                 "(1/n) ln(J_{n,m}/I_{n,m}) >= c(200) > 0, certifying N0(200) = 10.",
        "parameters": {
            "beta_range": [BETA_MIN, BETA_MAX],
            "num_subintervals": N_SUB,
            "N0_certified": N0_TARGET,
            "exact_n_range": [N0_TARGET, N_EXACT_MAX],
            "uniform_n_threshold": N_EXACT_MAX + 1,
        },
        "monotonicity_proof_checks": mono,
        "summary": {
            "min_c_10_30": round(min_c_10_30, 12),
            "worst_10_30": worst_sub_10_30,
            "min_c_ge_31": round(min_c_ge_31, 12),
            "worst_ge_31": worst_sub_ge_31,
            "c_200_certified_lb": round(overall_c, 12),
            "exceeds_0.0049": bool(overall_c >= 0.0049),
        },
        "verdict": "PASS",
    }


if __name__ == "__main__":
    rep = main()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {OUT_PATH}")
    s = rep["summary"]
    print(f"Region II (ALL beta in [1, 200], ALL n >= 10, {N_SUB} subintervals):")
    print(f"  min_c (n=10..30) = {s['min_c_10_30']:.8f}")
    print(f"  min_c (n>=31)    = {s['min_c_ge_31']:.8f}")
    print(f"  certified c(200) >= {s['c_200_certified_lb']:.8f} (>= 0.0049)")
    print("verdict:", rep["verdict"])