"""Experiment 3 (Theorem 4): Exact algebraic optimization of scaled-argument
Rivoal approximants F_n^{(I|0)}(X_n) yielding kappa* = 3*ln(1+sqrt(3)), smooth
2^a 3^b elimination of ln(X_n) for all n, and generalized (p, b, r) barrier scan.
"""

from __future__ import annotations

import json
import math
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

from common import (
    RESULTS_DIR,
    ensure_precision,
    harmonic_frac,
    lcm_upto,
    newton_saddle,
)
from exp1_wva_correction import eval_FIp_mp


def symbolic_proof_checks() -> dict[str, str]:
    """Verify the closed-form algebraic optimum in SymPy."""
    c, z = sp.symbols("c z", positive=True)
    z0_expr = (3 - sp.sqrt(3)) / 2
    c_expr = sp.simplify(3 * z0_expr)
    y1_sq = sp.simplify(3 - z0_expr**2)
    # Check cubic z^3 - c z^2 + 2 c z - c = 0 at z = z0_expr and z = z0_expr + I*sqrt(y1_sq)
    poly = z**3 - c * z**2 + 2 * c * z - c
    assert sp.simplify(poly.subs({c: c_expr, z: z0_expr})) == 0
    z1_expr = z0_expr + sp.I * sp.sqrt(y1_sq)
    assert sp.simplify(poly.subs({c: c_expr, z: z1_expr})) == 0
    ratio = sp.simplify(((1 - z0_expr) ** 2 + y1_sq) / (1 - z0_expr) ** 2)
    assert sp.simplify(ratio - (1 + sp.sqrt(3)) ** 3) == 0
    return {
        "c_star": str(c_expr),
        "z0_star": str(z0_expr),
        "y1_sq": str(y1_sq),
        "ratio_exact": str(ratio),
        "kappa_exact": "3*ln(1 + sqrt(3))",
    }


def smooth_2_3_approx(target: float) -> tuple[int, int, int, float]:
    """Find X = 2^a * 3^b closest to target >= 1."""
    best = (float("inf"), 1, 0, 0)
    max_a = max(1, int(math.ceil(math.log2(max(target, 2.0)))) + 2)
    for a in range(max_a + 1):
        p2 = 2**a
        b_real = math.log(max(target / p2, 1e-12)) / math.log(3.0)
        for b in {max(0, int(math.floor(b_real))), max(0, int(math.ceil(b_real)))}:
            X = p2 * (3**b)
            err = abs(math.log(X / target))
            if err < best[0]:
                best = (err, X, a, b)
    return best[1], best[2], best[3], best[0]


def generalized_barnes_scan() -> list[dict]:
    """Optimize kappa / (r * (1 + b)) for generalized Barnes integral
      int_Sigma (t+1)_n^p / ((-t)_{n+1}^2 * Gamma(t+m+1)^r) * (c * n^r)^t dt/(2pi i)
    with m = b*n, p >= 0, r >= 1.
    """
    rows = []
    configs = [
        (0, 0.0, 1),
        (1, 0.0, 1),
        (2, 0.0, 1),
        (3, 0.0, 1),
        (0, 0.25, 1),
        (0, 0.5, 1),
        (0, 1.0, 1),
        (0, 2.0, 1),
        (0, 0.0, 2),
        (0, 0.0, 3),
        (0, 0.0, 4),
    ]
    for p, b, r in configs:
        best_val = -1.0
        best_c = 0.0
        for k in range(1, 320):
            c = 10.0 ** (-1.5 + 3.8 * k / 320.0)
            # Polynomial for saddle equation:
            # c * (1+z)^p * (1-z)^2 = z^(p+2) * (z+b)^r
            # Solve numerically by roots if r >= 1 and p >= 0:
            # Build poly in z: z^(p+2)*(z+b)^r - c*(1+z)^p*(1-z)^2 = 0
            z_sym = sp.Symbol("z")
            # Build coefficients fast using numpy polynomial convolution
            lhs = np.array([1.0])
            for _ in range(p + 2):
                lhs = np.convolve(lhs, [1.0, 0.0])
            for _ in range(r):
                lhs = np.convolve(lhs, [1.0, b])
            rhs = np.array([c])
            for _ in range(p):
                rhs = np.convolve(rhs, [1.0, 1.0])
            for _ in range(2):
                rhs = np.convolve(rhs, [-1.0, 1.0])
            deg = max(len(lhs), len(rhs))
            lhs_pad = np.pad(lhs, (deg - len(lhs), 0))
            rhs_pad = np.pad(rhs, (deg - len(rhs), 0))
            roots = np.roots(lhs_pad - rhs_pad)
            r_real = [rt.real for rt in roots if abs(rt.imag) < 1e-8 and 1e-6 < rt.real < 1.0 - 1e-6]
            r_comp = [rt for rt in roots if rt.imag > 1e-6]
            if not r_real or not r_comp:
                continue
            z0 = r_real[0]
            # Pick complex root closest to positive real axis / smallest positive arg
            z1 = min(r_comp, key=lambda rt: math.atan2(rt.imag, rt.real) if rt.real > -0.5 else 10.0)

            def W_gen(zv: complex, sign: int) -> complex:
                def cln(w: complex) -> complex:
                    return complex(math.log(abs(w)), math.atan2(w.imag, w.real))

                return (
                    p * ((1 + zv) * cln(1 + zv) - (1 + zv))
                    - (p + 2) * (zv * cln(zv) - zv)
                    - r * ((zv + b) * cln(zv + b) - (zv + b))
                    - 2 * ((1 - zv) * cln(1 - zv) - (1 - zv))
                    + zv * math.log(c)
                    + sign * 2j * math.pi * zv
                )

            # Verify saddle derivative ~ 0
            res0 = abs(
                p * math.log(1 + z0)
                - (p + 2) * math.log(z0)
                - r * math.log(z0 + b)
                + 2 * math.log(1 - z0)
                + math.log(c)
            )
            res1 = abs(
                p * np.log(1 + z1)
                - (p + 2) * np.log(z1)
                - r * np.log(z1 + b)
                + 2 * np.log(1 - z1)
                + math.log(c)
                + 2j * math.pi
            )
            if res0 > 1e-6 or res1 > 1e-6:
                continue
            kap = (W_gen(z0, 0).real - W_gen(z1, 1).real) / (r * (1.0 + b))
            if kap > best_val:
                best_val = kap
                best_c = c
        rows.append({"p": p, "b": b, "r": r, "best_kappa_norm": best_val, "best_c": best_c})
        print(f"  [Scan] (p={p}, b={b:.2f}, r={r}): max kappa/(r*(1+b)) = {best_val:.6f} at c={best_c:.4f}")
    return rows


def main() -> None:
    print("=== Experiment 3: Verification of Theorem 4 (Scaled-Argument Optimum) ===")
    sym_info = symbolic_proof_checks()
    print(f"  [SymPy OK] c* = {sym_info['c_star']}, kappa* = {sym_info['kappa_exact']}")

    c_star = (9.0 - 3.0 * math.sqrt(3.0)) / 2.0
    kappa_star = 3.0 * math.log(1.0 + math.sqrt(3.0))

    # 1. Exact rational approximation to gamma itself for small n using Fraction
    exact_rational_rows = []
    mp.mp.dps = 400
    for n in [6, 10, 14, 18]:
        X, a, b, _ = smooth_2_3_approx(c_star * n)
        H = harmonic_frac(n)
        F2 = Fraction(0)
        F1 = Fraction(0)
        for k in range(n + 1):
            term = Fraction((math.comb(n, k) ** 2) * (X**k), math.factorial(k))
            F2 += term
            F1 += term * (3 * H[k] - 2 * H[n - k])
        # ln(X) = (a + b) * ln(2) + b * sum_{j>=1} 1/(j * 3^j)
        # Since ln 3 = ln 2 + ln(3/2) = sum 1/(j*2^j) + sum 1/(j*3^j)
        M2 = math.ceil((kappa_star * n + 4.0) / math.log(2.0))
        M3 = math.ceil((kappa_star * n + 4.0) / math.log(3.0))
        L2 = sum(Fraction(1, j * (2**j)) for j in range(1, M2 + 1)) if (a + b) > 0 else Fraction(0)
        L3 = sum(Fraction(1, j * (3**j)) for j in range(1, M3 + 1)) if b > 0 else Fraction(0)
        lnX_rat = (a + b) * L2 + b * L3
        scale = math.factorial(n) * lcm_upto(max(n, M2, M3)) * (2**M2 if (a + b) > 0 else 1) * (3**M3 if b > 0 else 1)
        Q_frac = scale * F2
        P_frac = scale * (F1 - lnX_rat * F2)
        assert Q_frac.denominator == 1 and P_frac.denominator == 1
        g = math.gcd(P_frac.numerator, Q_frac.numerator)
        Q_red = Q_frac.numerator // g
        P_red = P_frac.numerator // g
        dist = abs(mp.euler - mp.mpf(P_red) / mp.mpf(Q_red))
        neg_ln_dist = float(-mp.log(dist))
        ln_Q = float(mp.log(mp.mpf(Q_red)))
        exact_rational_rows.append(
            {
                "n": n,
                "X": X,
                "a": a,
                "b": b,
                "M2": M2,
                "M3": M3,
                "neg_ln_dist": neg_ln_dist,
                "ln_Q": ln_Q,
                "r": neg_ln_dist / ln_Q,
                "r_ln_n": (neg_ln_dist / ln_Q) * math.log(n),
            }
        )
        print(f"  [Thm 4 exact Q] n={n:2d}, X={X:2d}=2^{a}*3^{b}: r={neg_ln_dist/ln_Q:.5f}, r*ln(n)={neg_ln_dist/ln_Q*math.log(n):.4f}")

    # 2. High-n direct mpmath verification with X = 2^a * 3^b ~ c* * n
    high_n_rows = []
    for n in [40, 80, 160, 320, 640]:
        X, a, b, _ = smooth_2_3_approx(c_star * n)
        F1, F2, err, used_dps = ensure_precision(
            lambda n=n, X=X: eval_FIp_mp(n, 0, X), initial_dps=300, max_dps=2200
        )
        mp.mp.dps = used_dps
        neg_ln_dist = float(-mp.log(abs(err / F2)))
        # Actual combined rational approximation Q_tot including M2, M3 denominator cost
        M2 = int(math.ceil((neg_ln_dist + 4.0) / math.log(2.0)))
        M3 = int(math.ceil((neg_ln_dist + 4.0) / math.log(3.0))) if b > 0 else 0
        ln_extra = float(mp.log(lcm_upto(max(n, M2, M3)))) + M2 * math.log(2.0) + M3 * math.log(3.0)
        ln_Q = float(mp.log(mp.factorial(n)) + mp.log(abs(F2))) + ln_extra
        r = neg_ln_dist / ln_Q
        high_n_rows.append(
            {
                "n": n,
                "X": X,
                "a": a,
                "b": b,
                "dps": used_dps,
                "neg_ln_dist_per_n": neg_ln_dist / n,
                "ln_F2_per_n": float(mp.log(abs(F2))) / n,
                "ln_Q": ln_Q,
                "r": r,
                "r_ln_n": r * math.log(n),
                "kappa_star": kappa_star,
            }
        )
        print(
            f"  [Thm 4 n={n:3d}] X={X:4d} (c={X/n:.4f}): -ln|dist|/n={neg_ln_dist/n:.5f} (kappa*={kappa_star:.5f}) | r*ln(n)={r*math.log(n):.4f}"
        )

    # 3. Generalized (p, b, r) scan
    scan_rows = generalized_barnes_scan()

    # Truncated Brent-McMillan benchmark
    # beta*(ln(beta) - 1) = 1
    beta_bm = newton_saddle(
        lambda b: b * (math.log(b.real) - 1.0) - 1.0,
        lambda b: math.log(b.real),
        3.5,
    ).real
    bm_const = 2.0 / beta_bm

    out_path = RESULTS_DIR / "exp3_scaled_argument.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "symbolic": sym_info,
                "c_star": c_star,
                "kappa_star": kappa_star,
                "brent_mcmillan_beta": beta_bm,
                "brent_mcmillan_const": bm_const,
                "improvement_over_bm": kappa_star / bm_const,
                "exact_rational_rows": exact_rational_rows,
                "high_n_rows": high_n_rows,
                "generalized_scan": scan_rows,
            },
            f,
            indent=2,
        )
    print(f"\nSaved Experiment 3 outputs to {out_path}")


if __name__ == "__main__":
    main()
