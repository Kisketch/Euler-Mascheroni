"""Experiment 4 (Theorem 5 — Flagship Record):
Exact double-integral identity
  B_{n,m} := F_{n,m;1} - F_{n,m;2}*(gamma + ln m) = J_{n,m} - I_{n,m} > 0,
where
  J_{n,m} = (m^{m+1}/m!) int_{[0,1]^2} (xy)^{-(m+n+2)} e^{-m/(xy)} (1-x)^n (1-y)^n dx dy,
  I_{n,m} = (m^{m+1}/m!) int_{[0,1]^2} (xy)^m e^{-mxy} (1-x)^n (1-y)^n dx dy,
together with exact 2D Laplace asymptotics (no contour deformation),
exact Fraction clearing for m = 2^k, strict upper monotonicity P_{n,m}/Q_{n,m} > gamma,
and the 7-method quality comparison table.
"""

from __future__ import annotations

import csv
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


def eval_Bnm_mp(n: int, m: int, X: mp.mpf | int | None = None) -> tuple[mp.mpf, mp.mpf, mp.mpf]:
    """Compute (F1, F2, B = F1 - F2*(gamma + ln X)) for B_{n,m}(X), defaulting X=m."""
    if X is None:
        X = m
    X_mp = mp.mpf(X)
    Hm = mp.digamma(m + 1) + mp.euler
    H_small = harmonic_mp(n)
    F2 = mp.mpf(0)
    F1_no_Hm = mp.mpf(0)
    h_shift = mp.mpf(0)
    term = mp.mpf(1)
    for k in range(n + 1):
        if k > 0:
            term = term * ((n - k + 1) ** 2) * (m + k) / ((mp.mpf(k) ** 2) * X_mp)
            h_shift += mp.mpf(1) / (m + k)
        F2 += term
        F1_no_Hm += term * (h_shift + 2 * H_small[n - k] - 2 * H_small[k])
    F1 = F1_no_Hm + Hm * F2
    B_val = F1 - F2 * (mp.euler + mp.log(X_mp))
    return F1, F2, B_val


def quad_Jnm(n: int, m: int, dps: int = 75) -> mp.mpf:
    """Direct 2D quadrature of J_{n,m} on [0,1]^2."""
    mp.mp.dps = dps
    pref = (mp.mpf(m) ** (m + 1)) / mp.factorial(m)
    return pref * mp.quad(
        lambda x, y: (x * y) ** (-(m + n + 2)) * mp.exp(-mp.mpf(m) / (x * y)) * ((1 - x) ** n) * ((1 - y) ** n),
        [0, 1],
        [0, 1],
    )


def quad_Inm(n: int, m: int, dps: int = 75) -> mp.mpf:
    """Direct 2D quadrature of I_{n,m} on [0,1]^2."""
    mp.mp.dps = dps
    pref = (mp.mpf(m) ** (m + 1)) / mp.factorial(m)
    return pref * mp.quad(
        lambda x, y: (x * y) ** m * mp.exp(-mp.mpf(m) * x * y) * ((1 - x) ** n) * ((1 - y) ** n),
        [0, 1],
        [0, 1],
    )


def exact_2d_laplace_J(n: int, m: int) -> dict[str, float]:
    """Exact 2D Laplace saddle approximation for J_{n,m} and I_{n,m}, plus discrete saddle for F_{n,m;2}."""
    beta = m / n
    s_init = min(0.8, 1.0 / math.sqrt(2.0 * beta))

    # Full saddle for J_{n,m}: -(m+n+2)/u + m/u^3 - n/s = 0 with u = 1-s
    def fJ(s: complex) -> complex:
        u = 1.0 - s.real
        return (-(m + n + 2.0) / u + m / (u**3) - n / s.real) / m

    def dfJ(s: complex) -> complex:
        u = 1.0 - s.real
        return (-(m + n + 2.0) / (u * u) + 3.0 * m / (u**4) + n / (s.real * s.real)) / m

    sJ = newton_saddle(fJ, dfJ, s_init, tol=1e-13).real
    uJ = 1.0 - sJ
    ln_pref_m = 0.5 * math.log(m) - 0.5 * math.log(2.0 * math.pi) + m
    phi_J = -2.0 * (m + n + 2.0) * math.log(uJ) - m / (uJ * uJ) + 2.0 * n * math.log(sJ)
    hxx_J = (m + n + 2.0) / (uJ * uJ) - 2.0 * m / (uJ**4) - n / (sJ * sJ)
    hxy_J = -m / (uJ**4)
    det_negH_J = hxx_J * hxx_J - hxy_J * hxy_J
    ln_J_sad = ln_pref_m + phi_J + math.log(2.0 * math.pi) - 0.5 * math.log(det_negH_J)

    # Full saddle for I_{n,m}: -m/u + m*u + n/s = 0
    def fI(s: complex) -> complex:
        u = 1.0 - s.real
        return (-m / u + m * u + n / s.real) / m

    def dfI(s: complex) -> complex:
        u = 1.0 - s.real
        return (-m / (u * u) - m - n / (s.real * s.real)) / m

    sI = newton_saddle(fI, dfI, s_init, tol=1e-13).real
    uI = 1.0 - sI
    phi_I = 2.0 * m * math.log(uI) - m * (uI * uI) + 2.0 * n * math.log(sI)
    hxx_I = -m / (uI * uI) - n / (sI * sI)
    hxy_I = -m
    det_negH_I = hxx_I * hxx_I - hxy_I * hxy_I
    ln_I_sad = ln_pref_m + phi_I + math.log(2.0 * math.pi) - 0.5 * math.log(det_negH_I)

    # Discrete saddle for F_{n,m;2}
    z0 = newton_saddle(
        lambda z: 2.0 * math.log(1.0 - z.real) - 2.0 * math.log(z.real) + math.log(1.0 + z.real / beta),
        lambda z: -2.0 / (1.0 - z.real) - 2.0 / z.real + 1.0 / (beta + z.real),
        0.5,
        tol=1e-14,
    ).real

    def lg(v: float) -> float:
        return (v + 0.5) * math.log(v) - v + 0.5 * math.log(2.0 * math.pi)

    k0 = n * z0
    ln_F2_sad = (
        2.0 * lg(n)
        - lg(m)
        - k0 * math.log(m)
        + lg(m + k0)
        - 2.0 * lg(k0)
        - 2.0 * lg(n - k0)
        + 0.5 * math.log(2.0 * math.pi * n / (2.0 / (1.0 - z0) + 2.0 / z0 - 1.0 / (beta + z0)))
    )
    return {
        "sJ": sJ,
        "sI": sI,
        "z0": z0,
        "ln_J_sad": ln_J_sad,
        "ln_I_sad": ln_I_sad,
        "ln_F2_sad": ln_F2_sad,
        "neg_ln_dist_sad": ln_F2_sad - ln_J_sad,
        "neg_ln_dist_per_n": (ln_F2_sad - ln_J_sad) / n,
        "J_over_I_gap_scaled": (ln_J_sad - ln_I_sad) * math.sqrt(beta) / n,
    }


def main() -> None:
    print("=== Experiment 4: Verification of Theorem 5 (J_{n,m} - I_{n,m} Record) ===")

    # 1. Exact 2D quadrature verification: J_{n,m} - I_{n,m} = F_{n,m;1} - F_{n,m;2}*(gamma + ln m) > 0
    quad_checks = []
    for n, m in [(1, 1), (1, 2), (2, 3), (3, 5), (4, 8)]:
        mp.mp.dps = 75
        J_q = quad_Jnm(n, m, dps=75)
        I_q = quad_Inm(n, m, dps=75)
        F1, F2, B_val = eval_Bnm_mp(n, m, m)
        diff = abs((J_q - I_q) - B_val)
        assert B_val > 0, f"Expected strictly positive B at ({n},{m}), got {B_val}"
        assert diff < mp.mpf("1e-55"), f"Double-integral mismatch at ({n},{m}): {diff}"
        quad_checks.append(
            {
                "n": n,
                "m": m,
                "J_quad": mp.nstr(J_q, 28),
                "I_quad": mp.nstr(I_q, 28),
                "B_val": mp.nstr(B_val, 28),
                "I_over_J": float(I_q / J_q),
                "abs_diff": mp.nstr(diff, 6),
            }
        )
        print(f"  [2D Quad OK] (n={n}, m={m}): J-I = {mp.nstr(B_val, 18)} | diff = {mp.nstr(diff, 4)} | I/J = {float(I_q/J_q):.4f}")

    # 2. Exact Fraction clearing check for m = 2^k >= n with refined 2^max(0, M-k) * m^n * d_m
    clearing_checks = []
    mp.mp.dps = 300
    for n, k in [(4, 4), (6, 5), (8, 6), (12, 7), (16, 8)]:
        m = 2**k
        H = harmonic_frac(m + n)
        F2 = Fraction(0)
        F1 = Fraction(0)
        for j in range(n + 1):
            term = Fraction((math.comb(n, j) ** 2) * math.comb(m + j, j) * math.factorial(j), m**j)
            F2 += term
            F1 += term * (H[m + j] + 2 * H[n - j] - 2 * H[j])
        dm = lcm_upto(m)
        assert (F2 * (m**n) * dm).denominator == 1
        assert (F1 * (m**n) * dm).denominator == 1

        M_req = min(m, int(math.ceil(n * (math.log(m / n) + math.log(8 * math.e) + 2.0) / math.log(2.0))))
        L_M = sum(Fraction(1, j * (2**j)) for j in range(1, M_req + 1))
        # Since M_req <= m = 2^k, d_{M_req} | d_m, so 2^{M_req} * m^n * d_m clears F_1, F_2, and L_M * F_2!
        scale_ref = (2**M_req) * (m**n) * dm
        Q_frac = scale_ref * F2
        P_frac = scale_ref * (F1 - k * L_M * F2)
        assert Q_frac.denominator == 1 and P_frac.denominator == 1
        g = math.gcd(P_frac.numerator, Q_frac.numerator)
        Q_red = Q_frac.numerator // g
        P_red = P_frac.numerator // g
        # Both B_{n,m}/F_2 > 0 and k*(ln 2 - L_M) > 0 => P/Q - gamma > 0 strictly!
        diff_gamma = mp.mpf(P_red) / mp.mpf(Q_red) - mp.euler
        assert diff_gamma > 0, f"Expected P/Q - gamma > 0 at n={n}, k={k}"
        neg_ln_dist = float(-mp.log(diff_gamma))
        lnQ_raw = float(mp.log(mp.mpf(Q_frac.numerator)))
        lnQ_red = float(mp.log(mp.mpf(Q_red)))
        clearing_checks.append(
            {
                "n": n,
                "k": k,
                "m": m,
                "M": M_req,
                "refined_scale_OK": True,
                "strict_upper_approx": True,
                "neg_ln_dist": neg_ln_dist,
                "lnQ_raw": lnQ_raw,
                "lnQ_red": lnQ_red,
                "r_raw": neg_ln_dist / lnQ_raw,
                "r_red": neg_ln_dist / lnQ_red,
            }
        )
        print(
            f"  [Thm 5 exact Q] n={n:2d}, m={m:3d}, M={M_req:3d}: REFINED INT OK, P/Q > gamma! "
            f"-ln|dist|={neg_ln_dist:6.2f}, lnQ_raw={lnQ_raw:6.2f} (r={neg_ln_dist/lnQ_raw:.4f}, r_red={neg_ln_dist/lnQ_red:.4f})"
        )

    # 3. Direct 2D Laplace verification across n=40, 80, 120 and beta in [1, 4, 16, 64, 256, 1024]
    laplace_checks = []
    ln8e = math.log(8.0 * math.e)
    for n in [40, 80, 120]:
        for beta in [1, 4, 16, 64, 256, 1024]:
            m = beta * n
            F1, F2, B_val, used_dps = ensure_precision(
                lambda n=n, m=m: eval_Bnm_mp(n, m, m), initial_dps=260, max_dps=2200
            )
            mp.mp.dps = used_dps
            ln_B_obs = float(mp.log(B_val))
            ln_F2_obs = float(mp.log(F2))
            neg_ln_dist_obs = float(-mp.log(B_val / F2))
            sad = exact_2d_laplace_J(n, m)
            laplace_checks.append(
                {
                    "n": n,
                    "beta": beta,
                    "m": m,
                    "dps": used_dps,
                    "ln_B_obs": ln_B_obs,
                    "ln_J_sad": sad["ln_J_sad"],
                    "ln_I_sad": sad["ln_I_sad"],
                    "ln_F2_obs": ln_F2_obs,
                    "ln_F2_sad": sad["ln_F2_sad"],
                    "neg_ln_dist_per_n_obs": neg_ln_dist_obs / n,
                    "neg_ln_dist_per_n_sad": sad["neg_ln_dist_per_n"],
                    "c0_obs": neg_ln_dist_obs / n - math.log(beta),
                    "c0_theory_inf": ln8e,
                    "J_over_I_gap_scaled": sad["J_over_I_gap_scaled"],
                }
            )
            if beta in (4, 64, 1024):
                print(
                    f"  [Laplace n={n:3d}, beta={beta:4d}] ln_B - ln_J_sad={ln_B_obs - sad['ln_J_sad']:+.5f} | "
                    f"ln_F2 diff={ln_F2_obs - sad['ln_F2_sad']:+.5f} | c0={neg_ln_dist_obs/n - math.log(beta):.5f} (ln8e={ln8e:.5f})"
                )

    # 4. Optimal dyadic regime m = 2^k, n = round(m * ln(ln m) / ln m) -> r(n) * ln(n) / ln(ln n) -> 1!
    record_regime = []
    for k in [7, 8, 9, 10, 11, 14, 20, 30, 50, 80, 120]:
        m = 2**k
        ln_m = k * math.log(2.0)
        lln_m = math.log(ln_m)
        n = max(4, int(round(m * lln_m / ln_m)))
        ln_n = math.log(n)
        lln_n = math.log(ln_n)
        beta = m / n
        if k <= 11:
            F1, F2, B_val, used_dps = ensure_precision(
                lambda n=n, m=m: eval_Bnm_mp(n, m, m), initial_dps=400, max_dps=2600
            )
            mp.mp.dps = used_dps
            neg_ln_dist = float(-mp.log(B_val / F2))
            M_req = min(m, int(math.ceil((neg_ln_dist + math.log(k) + 3.0) / math.log(2.0))))
            dm = lcm_upto(m)
            lnQ = float(n * math.log(m) + mp.log(dm) + mp.log(F2)) + M_req * math.log(2.0)
            source = f"direct(dps={used_dps})"
        else:
            sad = exact_2d_laplace_J(n, m)
            neg_ln_dist = sad["neg_ln_dist_sad"]
            M_req = min(m, int(math.ceil((neg_ln_dist + math.log(k) + 3.0) / math.log(2.0))))
            lnQ = n * ln_m + m + sad["ln_F2_sad"] + M_req * math.log(2.0)
            source = "exact-2d-laplace"
        r = neg_ln_dist / lnQ
        r_scaled = r * ln_n / lln_n
        record_regime.append(
            {
                "k": k,
                "m": m if k <= 20 else f"2^{k}",
                "n": n if k <= 20 else f"~10^{math.log10(n):.2f}",
                "ln_n": ln_n,
                "beta": beta,
                "ln_Q": lnQ,
                "r": r,
                "r_ln_n_over_lnln_n": r_scaled,
                "source": source,
            }
        )
        print(f"  [Record k={k:3d}] ln_n={ln_n:6.2f}, beta={beta:6.2f} | r={r:.5f} | r*ln(n)/lnln(n)={r_scaled:.4f} ({source})")

    # 5. Build 7-Method Unified Comparison Table at matched denominator scales L = ln Q
    comp_rows = []
    for L in [500.0, 5000.0, 1e6, 1e12, 1e20]:
        lnL = math.log(L)
        llnL = math.log(lnL)
        n_1 = L / (lnL - llnL)
        ln_n1 = math.log(n_1)
        lln_n1 = math.log(ln_n1)
        n_apt = (0.5 * L) / (math.log(0.5 * L) - math.log(math.log(0.5 * L)))
        r_apt = math.sqrt(2.0) / ((n_apt**0.5) * math.log(n_apt))
        r_riv = 4.5 / ((n_1 ** (1.0 / 3.0)) * ln_n1)
        r_wva = 4.0 / ((n_1 ** 0.25) * ln_n1)
        r_t2 = (2.0 * math.pi**2 * math.log(2.0)) / (ln_n1**2)
        r_t3 = (2.0 * math.pi**2 * lln_n1) / (ln_n1**2)
        r_t4 = (3.0 * math.log(1.0 + math.sqrt(3.0))) / ln_n1
        r_t5 = lln_n1 / ln_n1
        comp_rows.append(
            {
                "ln_Q": L,
                "Aptekarev_2007": r_apt,
                "Rivoal_2009": r_riv,
                "WVA_2025_Thm12": r_wva,
                "Thm2_Log_p": r_t2,
                "Thm3_Shifted_G": r_t3,
                "Thm4_Scaled_Arg": r_t4,
                "Thm5_Double_Int": r_t5,
            }
        )

    out_json = RESULTS_DIR / "exp4_gaussian_peaked_record.json"
    out_csv = RESULTS_DIR / "exp4_comparison_table.csv"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "quad_checks": quad_checks,
                "clearing_checks": clearing_checks,
                "laplace_checks": laplace_checks,
                "record_regime": record_regime,
                "comparison_table": comp_rows,
            },
            f,
            indent=2,
        )
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(comp_rows[0].keys()))
        writer.writeheader()
        writer.writerows(comp_rows)
    print(f"\nSaved Experiment 4 outputs to {out_json} and {out_csv}")


if __name__ == "__main__":
    main()
