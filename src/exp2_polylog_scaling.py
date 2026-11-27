"""Experiment 2 (Theorems 2 & 3): Polylogarithmic scaling and phase transition
at alpha_c = 1 / ln(2) for F_n^{(I|p)}(1), and the two-scale shifted Barnes
family G_{n,m,p}(1) achieving r(n) ~ 2*pi^2 * ln(ln n) / (ln n)^2 purely at x=1.
"""

from __future__ import annotations

import json
import math
from fractions import Fraction

import mpmath as mp

from common import (
    RESULTS_DIR,
    ensure_precision,
    harmonic_frac,
    harmonic_mp,
    lcm_upto,
    newton_saddle,
)
from exp1_wva_correction import eval_FIp_mp


def C_alpha_theory(alpha: float) -> float:
    """Exact theoretical C(alpha) for 0 < alpha < 1/ln(2) in Theorem 2."""
    if alpha <= 0 or alpha >= 1.0 / math.log(2.0):
        raise ValueError("alpha must lie in (0, 1/ln(2))")
    u = math.exp(1.0 / alpha)
    num = 2.0 * (math.pi**2) * u / (alpha * (u - 1.0) ** 2)
    den = 2.0 - alpha * math.log(u - 1.0)
    return num / den


def eval_Gnmp_mp(n: int, m: int, p: int) -> tuple[mp.mpf, mp.mpf, mp.mpf]:
    """Compute (G1, G2, err = G2*gamma - G1) at current mp.mp.dps using O(n) steps."""
    Hm = mp.digamma(m + 1) + mp.euler
    H_small = harmonic_mp(n)
    F2 = mp.mpf(0)
    F1_no_Hm = mp.mpf(0)
    h_shift = mp.mpf(0)
    term = mp.mpf(1)
    for k in range(n + 1):
        if k > 0:
            term = term * ((n - k + 1) ** 2) * ((m + k) ** p) / (mp.mpf(k) ** (p + 3))
            h_shift += mp.mpf(1) / (m + k)
        F2 += term
        # (p+3)*H_k - 2*H_{n-k} - p*H_{m+k} = -p*H_m + [(p+3)*H_k - 2*H_{n-k} - p*(H_{m+k}-H_m)]
        F1_no_Hm += term * ((p + 3) * H_small[k] - 2 * H_small[n - k] - p * h_shift)
    F1 = F1_no_Hm - p * Hm * F2
    err = F2 * mp.euler - F1
    return F1, F2, err


def saddle_Gnmp(n: float, m: float, p: float, sign: int = 1) -> tuple[complex, complex]:
    """Solve exact complex saddle equation for t = z*n in G_{n,m,p}(1):
      p*ln(M + z) - (p+3)*ln(z) + 2*ln(1 - z) - ln(n) + sign*2*pi*i = 0,
    where M = m/n >= 1.
    Returns (z_star, W(z_star)) where integrand ~ exp(n * W(z_star)).
    """
    M = m / n
    ln_n = math.log(n)
    ln_M = math.log(M) if M > 0 else 0.0

    def f(z: complex) -> complex:
        return (
            p * complex(math.log(abs(M + z)), math.atan2((M + z).imag, (M + z).real))
            - (p + 3) * complex(math.log(abs(z)), math.atan2(z.imag, z.real))
            + 2 * complex(math.log(abs(1 - z)), math.atan2((1 - z).imag, (1 - z).real))
            - ln_n
            + sign * 2j * math.pi
        )

    def df(z: complex) -> complex:
        return p / (M + z) - (p + 3) / z - 2 / (1 - z)

    # Reliable initial guess
    if M == 1.0 and p / max(ln_n, 1.0) >= 1.0 / math.log(2.0):
        # Supercritical pinch near z = 1: (1-z)^2 ~ n^(1 - alpha*ln 2) / 2^p
        gap = min(0.25, max(1e-6, (n * (2.0 ** (-p))) ** 0.5))
        if sign == 0:
            z_init = complex(1.0 - gap, 0.0)
        else:
            z_init = complex(1.0 - gap, sign * 0.5 * gap)
    else:
        log_ratio = p * ln_M - ln_n
        if p == 0:
            z_approx = n ** (-1.0 / 3.0)
        else:
            # Solve z*(1-z)^(-2/p) ~ (M+z)/n^(1/p) roughly inside (0,1)
            z_approx = min(0.92, max(1e-4, M / (math.exp(max(ln_n / max(p, 1.0), 0.05)) - 1.0 + 1e-9)))
            # Blend with pure power-law root if M=1
            if M == 1.0 and p < 1.35 * ln_n:
                u = math.exp(ln_n / p)
                z_approx = min(0.95, 1.0 / (u - 1.0))
        if sign == 0:
            z_init = complex(z_approx, 0.0)
        else:
            phase = min(0.5, 2.0 * math.pi / (p + 3))
            z_init = complex(z_approx * math.cos(phase), sign * max(1e-3, z_approx * math.sin(phase)))

    z_star = newton_saddle(f, df, z_init, tol=1e-12, max_iter=500, max_step=0.12)
    z = z_star

    def cln(w: complex) -> complex:
        return complex(math.log(abs(w)), math.atan2(w.imag, w.real))

    W = (
        p * ((M + z) * (ln_n + cln(M + z)) - (M + z) - (M * (ln_n + ln_M) - M))
        - (p + 3) * (z * (ln_n + cln(z)) - z)
        - 2 * ((1 - z) * (ln_n + cln(1 - z)) - (1 - z))
        + 2 * (ln_n - 1.0)
        + sign * 2j * math.pi * z
    )
    return z_star, W


def main() -> None:
    print("=== Experiment 2: Verification of Theorems 2 and 3 ===")
    alpha_c = 1.0 / math.log(2.0)

    # 1. Theorem 2: Direct mpmath phase transition across alpha in [0.5, 2.0]
    thm2_direct = []
    for alpha in [0.5, 0.8, 1.0, 1.2, 1.4, 1.6, 2.0]:
        c_th = C_alpha_theory(alpha) if alpha < alpha_c else None
        print(f"\n  [Thm 2 direct] alpha={alpha:.2f} (C_th={c_th})")
        for n in [80, 160, 320, 640]:
            p = max(1, int(round(alpha * math.log(n))))
            F1, F2, err, used_dps = ensure_precision(
                lambda n=n, p=p: eval_FIp_mp(n, p, 1), initial_dps=200, max_dps=2000
            )
            mp.mp.dps = used_dps
            dn = lcm_upto(n)
            logQ = float(mp.log(mp.factorial(n)) + mp.log(dn) + mp.log(abs(F2)))
            neg_log_dist = float(-mp.log(abs(err / F2)))
            r = neg_log_dist / logQ
            ln_n = math.log(n)
            row = {
                "alpha": alpha,
                "n": n,
                "p": p,
                "dps": used_dps,
                "neg_ln_dist": neg_log_dist,
                "ln_Q": logQ,
                "r": r,
                "r_ln2": r * (ln_n**2),
                "C_theory": c_th,
            }
            thm2_direct.append(row)
            print(
                f"    n={n:3d}, p={p:2d}: -ln|dist|={neg_log_dist:7.2f} | lnQ/(n ln n)={logQ/(n*ln_n):.4f} | r*(ln n)^2={row['r_ln2']:7.4f}"
            )

    # Verify supercritical divergence when p >> ln(n) (e.g. n=40, p=20,40,80)
    divergence_check = []
    for p in [10, 20, 40, 80]:
        F1, F2, err, _ = ensure_precision(lambda p=p: eval_FIp_mp(40, p, 1), initial_dps=180)
        ratio = float(F1 / F2)
        divergence_check.append({"n": 40, "p": p, "F1_over_F2": ratio, "err_over_F2": float(err / F2)})
    print(f"\n  [Supercritical check n=40] F1/F2 at p=10,20,40,80: {[round(d['F1_over_F2'], 4) for d in divergence_check]}")

    # 2. Theorem 2 asymptotic saddle up to n = 10^25
    thm2_saddle = []
    for alpha in [0.5, 1.0, 1.25, 1.4, 1.6]:
        c_th = C_alpha_theory(alpha) if alpha < alpha_c else 0.0
        for exp10 in [3, 6, 10, 15, 25]:
            n = 10.0**exp10
            ln_n = math.log(n)
            p = alpha * ln_n
            z0, W0 = saddle_Gnmp(n, n, p, sign=0)
            z1, W1 = saddle_Gnmp(n, n, p, sign=1)
            delta = W0.real - W1.real
            lnQ_n = (ln_n - 1.0) + 1.0 + W0.real
            r_ln2 = (delta / lnQ_n) * (ln_n**2)
            thm2_saddle.append(
                {
                    "alpha": alpha,
                    "log10_n": exp10,
                    "z0": z0.real,
                    "z1_re": z1.real,
                    "z1_im": z1.imag,
                    "r_ln2": r_ln2,
                    "C_theory": c_th,
                }
            )

    # 3. Theorem 3: Exact clearing check for G_{n,m,p}(1) including tricky prime-power intervals
    thm3_clearing = []
    test_cases = [(6, 15, 2), (8, 25, 3), (10, 118, 1), (10, 118, 2), (12, 120, 2), (10, 100, 1)]
    # Note: (10, 118, 1) has q^a = 11^2 = 121 in (118, 128] with q = 11 > n = 10!
    for n, m, p in test_cases:
        H = harmonic_frac(m + n)
        F2 = Fraction(0)
        F1 = Fraction(0)
        for k in range(n + 1):
            term = Fraction((math.comb(n, k) ** 2) * (math.comb(m + k, k) ** p), math.factorial(k))
            F2 += term
            F1 += term * ((p + 3) * H[k] - 2 * H[n - k] - p * H[m + k])
        M_clear = math.factorial(n) * lcm_upto(m)
        assert (F2 * M_clear).denominator == 1 and (F1 * M_clear).denominator == 1
        thm3_clearing.append({"n": n, "m": m, "p": p, "cleared": True})
    print("  [Thm 3 Clearing OK] Verified exact clearing by n!*d_m including q^a in (m, m+n] with q > n.")

    # 4. Theorem 3: Asymptotics of G_{n,m,p}(1) (direct + saddle up to n=10^80)
    thm3_direct = []
    for n in [100, 200, 400, 600]:
        ln_n = math.log(n)
        lln_n = math.log(ln_n)
        m = max(n, int(round(n * ln_n / (lln_n**2))))
        M = m / n
        z_t = 1.0 - 1.0 / max(lln_n, 1.2)
        p = max(1, int(round(ln_n / max(math.log((M + z_t) / z_t), 0.25))))
        F1, F2, err, used_dps = ensure_precision(
            lambda n=n, m=m, p=p: eval_Gnmp_mp(n, m, p), initial_dps=300, max_dps=2200
        )
        mp.mp.dps = used_dps
        dm = lcm_upto(m)
        logQ = float(mp.log(mp.factorial(n)) + mp.log(dm) + mp.log(abs(F2)))
        neg_log_dist = float(-mp.log(abs(err / F2)))
        r = neg_log_dist / logQ
        scaled = r * (ln_n**2) / lln_n
        thm3_direct.append(
            {
                "n": n,
                "m": m,
                "p": p,
                "dps": used_dps,
                "neg_ln_dist": neg_log_dist,
                "ln_Q": logQ,
                "r": r,
                "r_ln2_over_lnln": scaled,
                "theory_limit": 2 * (math.pi**2),
            }
        )
        print(f"  [Thm 3 direct] n={n:3d}, m={m:4d}, p={p:2d}: r*(ln n)^2/lnln n = {scaled:.4f} (limit: {2*math.pi**2:.4f})")

    thm3_saddle = []
    for exp10 in [6, 12, 24, 40, 60, 80]:
        n = 10.0**exp10
        ln_n = math.log(n)
        lln_n = math.log(ln_n)
        # Scale m = n * ln n / (ln ln n)^2, target z0 = 1 - 1/ln ln n
        M = ln_n / (lln_n**2)
        m = M * n
        z_t = 1.0 - 1.0 / lln_n
        # Solve p from M_eff^p ~ n => p = ln(n) / ln((M + z_t)/z_t)
        p = ln_n / math.log((M + z_t) / z_t)
        z0, W0 = saddle_Gnmp(n, m, p, sign=0)
        z1, W1 = saddle_Gnmp(n, m, p, sign=1)
        delta = W0.real - W1.real
        lnQ_n = (ln_n - 1.0) + M + W0.real
        r = delta / lnQ_n
        scaled = r * (ln_n**2) / lln_n
        thm3_saddle.append(
            {
                "log10_n": exp10,
                "M": M,
                "p": p,
                "z0": z0.real,
                "z1_re": z1.real,
                "z1_im": z1.imag,
                "r_ln2_over_lnln": scaled,
                "theory_limit": 2 * (math.pi**2),
            }
        )
        print(f"  [Thm 3 saddle] n=10^{exp10:2d}: M={M:6.2f}, p={p:6.2f}, z0={z0.real:.4f}, r*(ln n)^2/lnln n={scaled:7.4f} (limit: 19.7392)")

    # 5. Theorem 3 ultra-asymptotic mpmath saddle sweep (ln n = 10^2 .. 10^16)
    thm3_saddle_mp = []
    mp.mp.dps = 80
    for ln_n_val in [1e2, 1e4, 1e8, 1e16]:
        ln_n_mp = mp.mpf(ln_n_val)
        lln_n_mp = mp.log(ln_n_mp)
        M_mp = ln_n_mp / (lln_n_mp**2)
        ln_M_mp = mp.log(M_mp)
        z_t = 1 - 1 / lln_n_mp
        p_mp = ln_n_mp / mp.log((M_mp + z_t) / z_t)

        def solve_mp(sign: int) -> tuple[mp.mpc, mp.mpc]:
            def f_mp(z: mp.mpc) -> mp.mpc:
                return (
                    p_mp * mp.log(M_mp + z)
                    - (p_mp + 3) * mp.log(z)
                    + 2 * mp.log(1 - z)
                    - ln_n_mp
                    + sign * 2j * mp.pi
                )

            def df_mp(z: mp.mpc) -> mp.mpc:
                return p_mp / (M_mp + z) - (p_mp + 3) / z - 2 / (1 - z)

            z = mp.mpc(0.9, 0 if sign == 0 else sign * min(mp.mpf("0.1"), 2 * mp.pi / p_mp))
            for _ in range(100):
                fv = f_mp(z)
                if abs(fv) < mp.mpf("1e-45"):
                    break
                z -= fv / df_mp(z)
            assert abs(f_mp(z)) < mp.mpf("1e-40")
            W = (
                p_mp * ((M_mp + z) * (ln_n_mp + mp.log(M_mp + z)) - (M_mp + z) - (M_mp * (ln_n_mp + ln_M_mp) - M_mp))
                - (p_mp + 3) * (z * (ln_n_mp + mp.log(z)) - z)
                - 2 * ((1 - z) * (ln_n_mp + mp.log(1 - z)) - (1 - z))
                + 2 * (ln_n_mp - 1)
                + sign * 2j * mp.pi * z
            )
            return z, W

        z0_m, W0_m = solve_mp(0)
        z1_m, W1_m = solve_mp(1)
        delta_m = W0_m.real - W1_m.real
        lnQ_n_m = (ln_n_mp - 1) + M_mp + W0_m.real
        val_m = float((delta_m / lnQ_n_m) * (ln_n_mp**2) / lln_n_mp)
        thm3_saddle_mp.append(
            {
                "ln_n": ln_n_val,
                "z0": float(z0_m.real),
                "lnQ_over_n_ln_n": float(lnQ_n_m / ln_n_mp),
                "r_ln2_over_lnln": val_m,
                "theory_limit": 2 * (math.pi**2),
            }
        )
        print(f"  [Thm 3 mp-saddle] ln(n)={ln_n_val:7.1e}: z0={float(z0_m.real):.5f}, lnQ/(n ln n)={float(lnQ_n_m/ln_n_mp):.5f}, r*(ln n)^2/lnln n={val_m:.4f}")

    out_path = RESULTS_DIR / "exp2_polylog_scaling.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "alpha_c": alpha_c,
                "C_sup": 2 * (math.pi**2) * math.log(2.0),
                "thm2_direct": thm2_direct,
                "thm2_divergence": divergence_check,
                "thm2_saddle": thm2_saddle,
                "thm3_clearing": thm3_clearing,
                "thm3_direct": thm3_direct,
                "thm3_saddle": thm3_saddle,
                "thm3_saddle_mp": thm3_saddle_mp,
            },
            f,
            indent=2,
        )
    print(f"\nSaved Experiment 2 outputs to {out_path}")


if __name__ == "__main__":
    main()
