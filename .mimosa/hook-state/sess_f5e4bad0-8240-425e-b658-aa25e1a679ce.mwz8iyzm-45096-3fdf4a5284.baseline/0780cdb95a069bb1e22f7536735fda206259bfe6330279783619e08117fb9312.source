"""Experiment 1 (Theorem 1): Exact identity, Diophantine clearing, and sharp
saddle-point asymptotics for Wolfs-Van Assche (2025, Section 5) iterated
approximants F_n^{(I|p)}(x), refuting the claimed O(exp(-(p+3) n^((p+2)/(p+3))))
error decay for all p >= 2.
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


def eval_FIp_mp(n: int, p: int, x: mp.mpf | int = 1) -> tuple[mp.mpf, mp.mpf, mp.mpf]:
    """Compute (F1, F2, err = F2*(gamma + ln x) - F1) at current mp.mp.dps."""
    H = harmonic_mp(2 * n)
    x_mp = mp.mpf(x)
    F2 = mp.mpf(0)
    F1 = mp.mpf(0)
    term = mp.mpf(1)
    F2 += term
    F1 += term * (-2 * H[n] - p * H[n])
    for k in range(1, n + 1):
        term = term * ((n - k + 1) ** 2) * ((n + k) ** p) * x_mp / (mp.mpf(k) ** (p + 3))
        F2 += term
        F1 += term * ((p + 3) * H[k] - 2 * H[n - k] - p * H[n + k])
    err = F2 * (mp.euler + mp.log(x_mp)) - F1
    return F1, F2, err


def contour_integral_FIp(n: int, p: int, x: float | int = 1, dps: int = 80) -> mp.mpc:
    """Evaluate n!^(2-p) * int_Sigma ((t+1)_n^p / ((-t)_{n+1}^2 * Gamma(t+1))) x^t dt/(2pi i)
    where Sigma is a counterclockwise rectangle enclosing [0, n].
    """
    mp.mp.dps = dps
    x_mp = mp.mpf(x)
    pref = mp.factorial(n) ** (2 - p)

    def integrand(t: mp.mpc) -> mp.mpc:
        num = mp.mpf(1)
        for j in range(1, n + 1):
            num *= t + j
        den = mp.mpf(1)
        for j in range(n + 1):
            den *= -t + j
        return pref * (num**p) / ((den**2) * mp.gamma(t + 1)) * (x_mp**t)

    # Counterclockwise rectangle: (-0.5 - i*h) -> (n+0.5 - i*h) -> (n+0.5 + i*h) -> (-0.5 + i*h) -> (-0.5 - i*h)
    a, b, h = mp.mpf("-0.5"), mp.mpf(n) + mp.mpf("0.5"), mp.mpf("1.5")
    c1 = mp.quad(lambda s: integrand(mp.mpc(s, -h)), [a, b])
    c2 = 1j * mp.quad(lambda y: integrand(mp.mpc(b, y)), [-h, h])
    c3 = -mp.quad(lambda s: integrand(mp.mpc(s, h)), [a, b])
    c4 = -1j * mp.quad(lambda y: integrand(mp.mpc(a, y)), [-h, h])
    return (c1 + c2 + c3 + c4) / (2 * mp.pi * 1j)


def exact_saddle_FIp(n: int, p: int, sign: int = 1) -> tuple[complex, complex]:
    """Solve exact saddle point for t = n^((a-1)/a) * s in F_n^{(I|p)}(1), a = p + 3.
    Uses exact Stirling logarithm of:
      n!^(2-p) * Gamma(t+n+1)^p / (Gamma(t+1)^(p+3) * Gamma(n+1-t)^2) * (-4*pi^2 * exp(sign*2*pi*i*t)).
    Returns (t_saddle, log_val_with_stirling_prefactors).
    """
    a = p + 3
    m_scale = n ** ((a - 1) / a)

    def f(s: complex) -> complex:
        t = m_scale * s
        # Digamma asymptotic: ln(t+n) - ln(t) etc., use exact ratio derivatives
        # p*ln(n + t) - (p+3)*ln(t) + 2*ln(n - t) + sign*2*pi*i = 0
        # Wait: include exact +1/2 corrections from Gamma(z+1) = sqrt(2pi z) (z/e)^z?
        # Leading log derivative is exact for Gamma(t+n+1)^p / (Gamma(t+1)^(p+3) * Gamma(n+1-t)^2):
        return (
            p * complex(math.log(abs(n + t)), math.atan2((n + t).imag, (n + t).real))
            - a * complex(math.log(abs(t)), math.atan2(t.imag, t.real))
            + 2 * complex(math.log(abs(n - t)), math.atan2((n - t).imag, (n - t).real))
            + sign * 2j * math.pi
        )

    def df(s: complex) -> complex:
        t = m_scale * s
        return m_scale * (p / (n + t) - a / t - 2 / (n - t))

    if sign == 0:
        s0 = complex(1.0, 0.0)
    else:
        s0 = complex(math.cos(2 * math.pi / a), sign * math.sin(2 * math.pi / a))
    s_star = newton_saddle(f, df, s0, tol=1e-13, max_iter=300)
    t_star = m_scale * s_star

    # Exact Stirling log of integrand (without pi^2/sin^2 oscillation phase except 4*pi^2)
    def lg_stirling(z: complex) -> complex:
        # ln Gamma(z+1) ~ (z + 0.5)*ln(z) - z + 0.5*ln(2*pi)
        lz = complex(math.log(abs(z)), math.atan2(z.imag, z.real))
        return (z + 0.5) * lz - z + 0.5 * math.log(2 * math.pi)

    ln_nf = (n + 0.5) * math.log(n) - n + 0.5 * math.log(2 * math.pi)
    log_int = (
        (2 - p) * ln_nf
        + p * lg_stirling(n + t_star)
        - a * lg_stirling(t_star)
        - 2 * lg_stirling(n - t_star)
    )
    if sign != 0:
        log_int += math.log(4 * math.pi**2) + sign * 2j * math.pi * t_star
    # Gaussian prefactor: 1/sqrt(2*pi * (-W''(t_star)))  (note: contour integral divides by 2pi i)
    wpp = p / (n + t_star) - a / t_star - 2 / (n - t_star)
    if sign == 0:
        # discrete sum: sqrt(2*pi / (-wpp))
        log_pref = 0.5 * math.log(2 * math.pi) - 0.5 * complex(
            math.log(abs(-wpp)), math.atan2((-wpp).imag, (-wpp).real)
        )
    else:
        # contour integral / (2*pi*i) with two conjugate saddles (factor 2 * Re(...))
        log_pref = -0.5 * math.log(2 * math.pi) - 0.5 * complex(
            math.log(abs(wpp)), math.atan2(wpp.imag, wpp.real)
        )
    return t_star, log_int + log_pref


def main() -> None:
    print("=== Experiment 1: Verification of Theorem 1 (Wolfs-Van Assche Sec 5 Correction) ===")

    # 1. Contour integral orientation & exact identity check
    contour_checks = []
    for n, p, x in [(3, 0, 1), (3, 1, 1), (3, 2, 1), (4, 3, 1), (3, 2, 2)]:
        mp.mp.dps = 80
        F1, F2, err = eval_FIp_mp(n, p, x)
        c_val = contour_integral_FIp(n, p, x, dps=80)
        diff = abs(c_val - err)
        assert diff < mp.mpf("1e-50"), f"Contour mismatch at n={n}, p={p}, x={x}: {diff}"
        contour_checks.append(
            {
                "n": n,
                "p": p,
                "x": x,
                "contour_real": mp.nstr(c_val.real, 30),
                "residue_err": mp.nstr(err, 30),
                "abs_diff": mp.nstr(diff, 6),
            }
        )
        print(f"  [Contour OK] n={n}, p={p}, x={x}: |I_contour - (F2*(gamma+ln x)-F1)| = {mp.nstr(diff, 4)}")

    # 2. Exact Fraction clearing check (n! * d_n) and GCD audit
    clearing_checks = []
    for p in [0, 1, 2, 3, 4, 5]:
        for n in range(1, 21):
            H = harmonic_frac(2 * n)
            F2 = Fraction(0)
            F1 = Fraction(0)
            for k in range(n + 1):
                term = Fraction((math.comb(n, k) ** 2) * (math.comb(n + k, k) ** p), math.factorial(k))
                F2 += term
                F1 += term * ((p + 3) * H[k] - 2 * H[n - k] - p * H[n + k])
            M = math.factorial(n) * lcm_upto(n)
            P = F1 * M
            Q = F2 * M
            assert P.denominator == 1 and Q.denominator == 1, f"Clearing failed at n={n}, p={p}"
            assert (F2 * math.factorial(n)).denominator == 1, f"n!*F2 failed at n={n}, p={p}"
            if n in (4, 8, 12, 16, 20):
                Pi, Qi = P.numerator, Q.numerator
                g = math.gcd(Pi, Qi)
                clearing_checks.append(
                    {
                        "p": p,
                        "n": n,
                        "log_Q_raw": round(math.log(Qi), 6),
                        "log_gcd": round(math.log(g), 6),
                        "gcd_ratio": round(math.log(g) / math.log(Qi), 6),
                    }
                )
    print("  [Clearing OK] Exact n!*d_n clearing verified for all p in 0..5, n in 1..20.")

    # 3. High-precision asymptotics sweep: p in 0..6, n in [10, 20, 40, 80, 120, 200, 300, 400]
    n_list = [10, 20, 40, 80, 120, 200, 300, 400]
    p_list = [0, 1, 2, 3, 4, 5, 6]
    asymp_rows = []
    for p in p_list:
        a = p + 3
        cos1 = math.cos(2 * math.pi / a)
        cos2 = math.cos(4 * math.pi / a)
        print(f"\n  --- p = {p} (a = {a}, a*cos(2pi/a) = {a*cos1:+.5f}, a*(1-cos(2pi/a)) = {a*(1-cos1):.5f}) ---")
        for n in n_list:
            F1, F2, err, used_dps = ensure_precision(
                lambda n=n, p=p: eval_FIp_mp(n, p, 1), initial_dps=160, max_dps=1600
            )
            dn = lcm_upto(n)
            mp.mp.dps = used_dps
            log_M = float(mp.log(mp.factorial(n)) + mp.log(dn))
            logF2 = float(mp.log(abs(F2)))
            logF = float(mp.log(abs(err)))
            neg_log_dist = float(-mp.log(abs(err / F2)))
            logQ = log_M + logF2
            r_n = neg_log_dist / logQ

            # Exact complex saddle prediction (for F and F2)
            _, log_F2_sad = exact_saddle_FIp(n, p, sign=0)
            _, log_F_sad = exact_saddle_FIp(n, p, sign=1)
            pred_F2 = log_F2_sad.real
            # 2*Re(exp(log_F_sad)) = 2 * exp(Re) * cos(Im)
            pred_F_env = math.log(2.0) + log_F_sad.real
            pred_F_signed = pred_F_env + math.log(max(abs(math.cos(log_F_sad.imag)), 1e-12))

            n1 = n ** ((a - 1) / a)
            n2 = n ** ((a - 2) / a)
            pref_pow = -((a - 1) ** 2) / (2 * a)
            two_term_F2 = a * n1 + ((p - 2) / 2.0) * n2 + pref_pow * math.log(n)
            two_term_F = a * cos1 * n1 + ((p - 2) / 2.0) * cos2 * n2 + pref_pow * math.log(n)

            row = {
                "p": p,
                "a": a,
                "n": n,
                "dps": used_dps,
                "ln_F2": logF2,
                "ln_F2_sad": pred_F2,
                "ln_F_abs": logF,
                "ln_F_sad_env": pred_F_env,
                "ln_F_sad_cos": pred_F_signed,
                "cos_phase": math.cos(log_F_sad.imag),
                "ln_F_norm": logF / n1,
                "th_F_norm": a * cos1,
                "neg_ln_dist_norm": neg_log_dist / n1,
                "th_dist_norm": a * (1 - cos1),
                "wva_claimed_dist_norm": float(a),
                "two_term_F2_err": logF2 - two_term_F2,
                "two_term_F_err": logF - two_term_F,
                "ln_Q": logQ,
                "r_n": r_n,
                "r_scaled": r_n * (n ** (1.0 / a)) * math.log(n),
                "th_r_scaled": a * (1.0 - cos1),
                "wva_claimed_r_scaled": float(a),
            }
            asymp_rows.append(row)
            if n in (40, 120, 400):
                print(
                    f"    n={n:3d}: ln|F|/n^((a-1)/a)={row['ln_F_norm']:+7.4f} (th:{a*cos1:+7.4f}) | "
                    f"-ln|dist|/n^((a-1)/a)={row['neg_ln_dist_norm']:6.4f} (th:{a*(1-cos1):6.4f}, WVA:{a}) | "
                    f"saddle_diff_F={logF - pred_F_signed:+.3f} | r*n^(1/a)*ln(n)={row['r_scaled']:6.4f}"
                )

    out_json = RESULTS_DIR / "exp1_wva_correction.json"
    out_csv = RESULTS_DIR / "exp1_wva_correction.csv"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "contour_checks": contour_checks,
                "clearing_checks": clearing_checks,
                "asymptotics": asymp_rows,
            },
            f,
            indent=2,
        )
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(asymp_rows[0].keys()))
        writer.writeheader()
        writer.writerows(asymp_rows)
    print(f"\nSaved Experiment 1 outputs to {out_json} and {out_csv}")


if __name__ == "__main__":
    main()
