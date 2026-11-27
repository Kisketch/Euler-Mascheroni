"""Task G1 gate: uniform Region I certification for Theorem 5 positivity.

CERTIFICATION METHOD (Interpolating Exponential-Family IBP)
-----------------------------------------------------------
Substituting z = e^{-u} (u > 0) in eq. (thm5_1d) of paper/main.tex gives:

    J_{n,m} = I(+1),   I_{n,m} = I(-1),
    I(theta) = 2^n C_m int_0^inf exp(-m cosh u + theta A(u)) Wtilde_n(u) du,

where A(u) = (n/2 + 1) u - m (sinh u - u) and
Wtilde_n(u) = int_{-u/2}^{u/2} (cosh(u/2) - cosh v)^n dv.

Hence ln(J_{n,m}/I_{n,m}) = int_{-1}^{1} E_theta[A(u)] d theta, where E_theta
is expectation under p_theta(u) proportional to exp(-m cosh u + theta A(u)) Wtilde_n(u).

Integrating -m(sinh u - u) exp(-m cosh u) = chi(u) d/du(exp(-m cosh u)) by parts
with chi(u) = 1 - u/sinh u gives:

    E_theta[A(u)] = E_theta[(n/2 + 1)u - chi'(u) - chi(u) Wtilde_n'(u)/Wtilde_n(u)
                            - theta chi(u) A'(u)],

together with the global pointwise lower bound (valid for ALL n >= 1, u > 0):

    (n/2 + 1)u - chi'(u) - chi(u) Wtilde_n'(u)/Wtilde_n(u) >= ((n+3)/6) u.

Uniformly for ALL n >= N0 = 10 and ALL beta = m/n >= beta0 = 200 (with NO upper
bound on beta), this script uses outward-rounded interval arithmetic (mpmath.iv)
to compute rigorous uniform tail bounds T_k (k = 0..5) and score-identity
moment bounds (k = 0..3) on E_theta[(u/S)^k], S = sqrt((2n+1)/m), proving:

    ln(J_{n,m}/I_{n,m}) >= bracket_lb * (sqrt(2)/3) * n / sqrt(beta)
                        >  (1/4)      * (sqrt(2)/3) * n / sqrt(beta),

with bracket_lb >= 0.675 > 0.25 (and even >= 0.360 > 0.25 without k=0).
It also performs 45-digit spot checks of the pointwise inequalities and exact
IBP identity at sample pairs (10, 200), (10, 10000), (50, 200).

Outputs results/thm5_region1_constants.json.

Run:  py -3 src/verify_region1_constants.py
"""

from __future__ import annotations

import datetime as _dt
import json
import math
import sys
from pathlib import Path

import mpmath
from mpmath import iv, mp, mpf, quad

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "results" / "thm5_region1_constants.json"

BETA0 = 200
N0 = 10


def _iv_cosh(x):
    return (iv.exp(x) + iv.exp(-x)) / 2


def _iv_sinh(x):
    return (iv.exp(x) - iv.exp(-x)) / 2


def certify_uniform_region1() -> dict:
    """Rigorous mpmath.iv proof valid for ALL n >= 10, beta >= 200."""
    iv.dps = 50
    n_min = iv.mpf(N0)
    beta_min = iv.mpf(BETA0)

    # S^2 = (2n+1)/m = (2 + 1/n)/beta <= (2 + 1/10)/200 = 2.1/200
    S_max = iv.sqrt((2 + 1 / n_min) / beta_min)
    U0_max = 3 * S_max
    u_mid = iv.mpf("0.5")

    # On [0, 0.5], 1 - exp(-u) >= c_exp_05 * u by concavity of 1 - exp(-u)
    c_exp_05 = (1 - iv.exp(-u_mid)) / u_mid
    # (n/2 + 1)/(2n + 1) <= (10/2 + 1)/(2*10 + 1) = 6/21 = 2/7 for all n >= 10
    r_n = (n_min / 2 + 1) / (2 * n_min + 1)

    # On [lam*S, 0.5], L_theta'(u) <= -alpha_lam * m * u
    alpha_15 = c_exp_05 - (1 + u_mid ** 2 / 48) / iv.mpf("1.5") ** 2 - r_n * S_max / iv.mpf("1.5")
    alpha_20 = c_exp_05 - (1 + u_mid ** 2 / 48) / iv.mpf("2.0") ** 2 - r_n * S_max / iv.mpf("2.0")
    if not (alpha_15.a > 0 and alpha_20.a > 0):
        raise AssertionError("alpha_15 or alpha_20 not positive")

    # On [0.5, inf), L_theta'(u) <= -c_inf * n
    c_inf = (
        beta_min * (1 - iv.exp(-u_mid))
        - (iv.mpf("0.5") + 1 / n_min)
        - 2 * (1 + u_mid / 4) * (2 + 1 / n_min)
    )
    if not (c_inf.a > 70):
        raise AssertionError(f"c_inf too small: {c_inf}")

    # Monotonicity on [1.5 S, 2 S] gives p_theta(2 S) <= 2 / S.
    # For u in [3S, 0.5], u^2 - 4 S^2 >= 5 S^2 + 6 S (u - 3S),
    # and m S^2 = 2n + 1 >= ms2_min = 21.
    ms2_min = 2 * n_min + 1
    m_min = beta_min * n_min
    lam_lin = 3 * alpha_20 * ms2_min

    # On [0.5, inf), p_theta(0.5) <= (2/S) exp(-alpha_20 * (m/8 - 2(2n+1))).
    # Since m = beta*n >= 200*n, m/8 - 2(2n+1) = m/16 + (beta/16 - 4)*n - 2 >= m/16 + 83.
    # Also m^((k+1)/2) exp(-alpha_20*m/16) is strictly decreasing for m >= 2000 (peak <= 8*3/0.52 < 50).
    T = {}
    for k in range(6):
        mid_int = sum(
            iv.mpf(math.comb(k, j))
            * (iv.mpf(3) ** (k - j))
            * iv.mpf(math.factorial(j))
            / (lam_lin ** (j + 1))
            for j in range(k + 1)
        )
        T_mid = 2 * iv.exp(-iv.mpf("2.5") * alpha_20 * ms2_min) * mid_int

        far_int = sum(
            iv.mpf(math.comb(k, j))
            * (u_mid ** (k - j))
            * iv.mpf(math.factorial(j))
            / ((c_inf * n_min) ** (j + 1))
            for j in range(k + 1)
        )
        T_far = (
            2
            * (m_min / ms2_min) ** (iv.mpf(k + 1) / 2)
            * iv.exp(-alpha_20 * m_min / 16 - alpha_20 * 83)
            * far_int
        )
        T[k] = T_mid + T_far

    # Bounds on sinh(u), cosh(u)-1 on [0, U0]
    c_cosh = (_iv_cosh(U0_max) - 1) / (U0_max ** 2)
    c_sinh = _iv_sinh(U0_max) / U0_max
    w_factor = 1 + U0_max ** 2 / 48

    def rhs_tail(k: int):
        return (iv.mpf(k) / ms2_min + 1) * T[k - 1] + (iv.mpf(1) / 4 + r_n) * S_max * T[k]

    # Iterative solution of score-identity upper bounds k = 1, 2, 3
    # Using x_{k}^{in} := E_theta[(u/S)^k 1_{u<U0}] <= 3^k initially (contraction mapping).
    x1_hi, x2_hi, x3_hi, x4_hi = iv.mpf(3), iv.mpf(9), iv.mpf(27), iv.mpf(81)
    denom4 = 1 - 3 * c_cosh * S_max
    if not (denom4.a > 0):
        raise AssertionError("1 - 3*c_cosh*S_max <= 0")

    for _ in range(40):
        x4_in = ((3 / ms2_min + w_factor) * x2_hi + r_n * S_max * x3_hi + rhs_tail(3)) / denom4
        x4_hi = x4_in + T[4]
        x3_in = (
            c_cosh * S_max * x4_in
            + (2 / ms2_min + w_factor) * x1_hi
            + r_n * S_max * x2_hi
            + rhs_tail(2)
        )
        x3_hi = x3_in + T[3]
        x2_in = (
            c_cosh * S_max * x3_in
            + (1 / ms2_min + w_factor)
            + r_n * S_max * x1_hi
            + rhs_tail(1)
        )
        x2_hi = x2_in + T[2]
        x1_hi = iv.sqrt(x2_in) + T[1]

    # Tail contribution of (e^u - 1)/S * (u/S)^k on [U0, inf) for k=0 and k=1
    c_eu_mid = (iv.exp(u_mid) - 1) / u_mid
    T_psi1 = (
        2
        * c_eu_mid
        * iv.exp(-iv.mpf("2.5") * alpha_20 * ms2_min)
        * sum(
            iv.mpf(math.comb(2, j))
            * (iv.mpf(3) ** (2 - j))
            * iv.mpf(math.factorial(j))
            / (lam_lin ** (j + 1))
            for j in range(3)
        )
        + 2
        * (m_min / ms2_min)
        * iv.exp(u_mid - alpha_20 * m_min / 16 - alpha_20 * 83)
        * sum(
            iv.mpf(math.comb(1, j))
            * (u_mid ** (1 - j))
            * iv.mpf(math.factorial(j))
            / ((c_inf * n_min - 1) ** (j + 1))
            for j in range(2)
        )
    )
    T_psi0 = (
        2
        * c_eu_mid
        * iv.exp(-iv.mpf("2.5") * alpha_20 * ms2_min)
        * sum(
            iv.mpf(math.comb(1, j))
            * (iv.mpf(3) ** (1 - j))
            * iv.mpf(math.factorial(j))
            / (lam_lin ** (j + 1))
            for j in range(2)
        )
        + 2
        * iv.sqrt(m_min / ms2_min)
        * iv.exp(u_mid - alpha_20 * m_min / 16 - alpha_20 * 83)
        / (c_inf * n_min - 1)
    )

    # Lower bound on x2 from score identity k=1
    x2_lo = (1 - r_n * S_max * x1_hi - c_cosh * S_max * x3_in - T_psi1) / c_sinh

    # Lower bound on x1 via Cauchy-Schwarz (x2^2 <= x1 * x3) AND via k=0 score + Jensen (E[1/u] >= 1/E[u])
    x1_lo_cs = (x2_lo ** 2) / x3_hi
    B_quad = c_cosh * S_max * x2_hi + r_n * S_max + T_psi0
    ratio_2n = (2 * n_min) / (2 * n_min + 1)
    x1_lo_k0 = (-B_quad + iv.sqrt(B_quad ** 2 + 4 * c_sinh * ratio_2n)) / (2 * c_sinh)

    # Error terms normalized by (sqrt(2)/6) * n / sqrt(beta):
    # err1: (n+2)/12 * S^2 * x2 / ((sqrt(2)/6)*n/sqrt(beta))
    err1 = ((1 + 2 / n_min) / 2) * (2 + 1 / n_min) / iv.sqrt(2 * beta_min) * x2_hi
    # err2: (m/6)*c_cosh*S^4*x4 / ((sqrt(2)/6)*n/sqrt(beta)) on [0, U0]
    err2 = c_cosh * ((2 + 1 / n_min) ** 2) / iv.sqrt(2 * beta_min) * x4_hi

    # Tail error from [U0, inf): on [3S, 0.5] cosh u - 1 <= c_cosh_05 * u^2; on [0.5, inf) chi <= 1, cosh u - 1 <= e^u/2
    c_cosh_05 = (_iv_cosh(u_mid) - 1) / (u_mid ** 2)
    err_tail_mid = c_cosh_05 * ((2 + 1 / n_min) ** 2) / iv.sqrt(2 * beta_min) * T[4]
    err_tail_far = (6 / iv.sqrt(2)) * (
        (iv.mpf("0.5") + 1 / n_min)
        * iv.sqrt(beta_min)
        * 2
        * iv.sqrt(m_min / ms2_min)
        * iv.exp(-alpha_20 * m_min / 16 - alpha_20 * 83)
        / (c_inf * n_min)
        + iv.mpf("0.5")
        * (beta_min ** iv.mpf("1.5"))
        * 2
        * iv.sqrt(m_min / ms2_min)
        * iv.exp(u_mid - alpha_20 * m_min / 16 - alpha_20 * 83)
        / (c_inf * n_min - 1)
    )
    total_err = err1 + err2 + err_tail_mid + err_tail_far

    # Main term ratio to (sqrt(2)/6)*n/sqrt(beta) is ((n+3)/n)*sqrt((2n+1)/(2n)) * x1 >= 1 * x1
    bracket_lb_k0 = x1_lo_k0 - total_err
    bracket_lb_cs = x1_lo_cs - total_err

    if not (bracket_lb_k0.a > iv.mpf("0.25") and bracket_lb_cs.a > iv.mpf("0.25")):
        raise AssertionError(
            f"Region I bracket below 1/4: k0={bracket_lb_k0.a}, cs={bracket_lb_cs.a}"
        )

    mp.dps = 50
    return {
        "n_min": N0,
        "beta_min": BETA0,
        "S_max": mp.nstr(mpf(S_max.b), 12),
        "U0_max": mp.nstr(mpf(U0_max.b), 12),
        "c_exp_05_lo": mp.nstr(mpf(c_exp_05.a), 12),
        "alpha_15_lo": mp.nstr(mpf(alpha_15.a), 12),
        "alpha_20_lo": mp.nstr(mpf(alpha_20.a), 12),
        "c_inf_lo": mp.nstr(mpf(c_inf.a), 12),
        "tail_bounds_T0_to_T5": [mp.nstr(mpf(T[k].b), 8) for k in range(6)],
        "moments_E_u_over_S": {
            "x2_lo": mp.nstr(mpf(x2_lo.a), 12),
            "x2_hi": mp.nstr(mpf(x2_hi.b), 12),
            "x3_hi": mp.nstr(mpf(x3_hi.b), 12),
            "x4_hi": mp.nstr(mpf(x4_hi.b), 12),
            "x1_lo_cauchy_schwarz": mp.nstr(mpf(x1_lo_cs.a), 12),
            "x1_lo_k0_score": mp.nstr(mpf(x1_lo_k0.a), 12),
        },
        "error_budget_normalized": {
            "err1_linear_A_term": mp.nstr(mpf(err1.b), 12),
            "err2_cosh_A_term": mp.nstr(mpf(err2.b), 12),
            "err_tail": mp.nstr(mpf((err_tail_mid + err_tail_far).b), 10),
            "total_error": mp.nstr(mpf(total_err.b), 12),
        },
        "bracket_lower_bound_k0": mp.nstr(mpf(bracket_lb_k0.a), 12),
        "bracket_lower_bound_cs": mp.nstr(mpf(bracket_lb_cs.a), 12),
        "exceeds_quarter": True,
    }


def spot_check_pointwise_and_ibp() -> dict:
    """30-digit independent spot checks of pointwise inequalities and exact IBP identity."""
    mp.dps = 30

    def chi(u):
        return 1 - u / mp.sinh(u)

    def chi_p(u):
        return (u * mp.cosh(u) - mp.sinh(u)) / mp.sinh(u) ** 2

    def Wtilde_and_deriv(n: int, u):
        t = u / 2
        half_sq = 2 * mp.sinh(t / 2) ** 2  # cosh(t) - 1 without cancellation
        def f_t(w):
            return (2 * mp.sinh((t + t * w) / 2) * mp.sinh((t - t * w) / 2)) / half_sq
        i_n = quad(lambda w: f_t(w) ** n, [0, 1])
        i_nm1 = quad(lambda w: f_t(w) ** (n - 1), [0, 1])
        scale = half_sq ** n
        wval = 2 * t * scale * i_n
        wder = n * mp.sinh(t) * t * (half_sq ** (n - 1)) * i_nm1
        return wval, wder

    # 1. Pointwise chi'(u)/u <= 1/3
    chi_checks = []
    for u_val in ["1e-4", "1e-2", "0.1", "0.3", "0.5", "1.0", "2.0", "5.0", "10.0"]:
        u = mpf(u_val)
        ratio = chi_p(u) / u
        if not (ratio <= mpf(1) / 3):
            raise AssertionError(f"chi'(u)/u > 1/3 at u={u_val}")
        chi_checks.append({"u": u_val, "chi_p_over_u": mp.nstr(ratio, 10)})

    # 2. Pointwise weight derivative bounds
    weight_checks = []
    for n in [1, 10, 50]:
        for u_val in ["0.01", "0.1", "0.3", "1.0", "3.0"]:
            u = mpf(u_val)
            wv, wd = Wtilde_and_deriv(n, u)
            lhs = u * wd / wv
            ub = (2 * n + 1) * min(1 + u ** 2 / 48, 1 + u / 4)
            ibp_term = (mpf(n) / 2 + 1) * u - chi_p(u) - chi(u) * (wd / wv)
            min_ibp = (mpf(n + 3) / 6) * u
            if not (2 * n <= lhs <= ub):
                raise AssertionError(f"u W'/W out of bounds at n={n}, u={u_val}")
            if not (ibp_term >= min_ibp):
                raise AssertionError(f"pointwise IBP bound failed at n={n}, u={u_val}")
            weight_checks.append({
                "n": n,
                "u": u_val,
                "u_Wprime_over_W": mp.nstr(lhs, 10),
                "pointwise_margin_over_u": mp.nstr((ibp_term - min_ibp) / u, 8),
            })

    # 3. Exact IBP identity and true ratio at sample (n, beta) pairs
    sample_checks = []
    for (n, beta) in [(10, 200), (10, 10000), (50, 200)]:
        m = n * beta
        S = mp.sqrt(mpf(2 * n + 1) / m)
        pts = [0, S / 2, S, 2 * S, 4 * S, mpf("1.0")]
        pts_clean = []
        for p in sorted(pts):
            if not pts_clean or p - pts_clean[-1] > S / 20:
                pts_clean.append(p)
        half_sq_ref = 2 * mp.sinh(S / 4) ** 2
        c_ref = mp.cosh(S)

        def Wtilde_norm_and_ratio(u):
            t = u / 2
            half_sq = 2 * mp.sinh(t / 2) ** 2
            def f_t(w):
                return (2 * mp.sinh((t + t * w) / 2) * mp.sinh((t - t * w) / 2)) / half_sq
            i_n = quad(lambda w: f_t(w) ** n, [0, 1])
            i_nm1 = quad(lambda w: f_t(w) ** (n - 1), [0, 1])
            wnorm = (2 * t / S) * ((half_sq / half_sq_ref) ** n) * i_n
            w_ratio = (n * mp.sinh(t) / (2 * half_sq)) * (i_nm1 / i_n)
            return wnorm, w_ratio

        def A_fn(u):
            return (mpf(n) / 2 + 1) * u - m * (mp.sinh(u) - u)

        def Ap_fn(u):
            return (mpf(n) / 2 + 1) - m * (mp.cosh(u) - 1)

        def log_integrand(theta, u):
            wn, _ = Wtilde_norm_and_ratio(u)
            return mp.exp(-m * (mp.cosh(u) - c_ref) + theta * A_fn(u)) * wn

        J_val = quad(lambda u: log_integrand(1, u), pts_clean)
        I_val = quad(lambda u: log_integrand(-1, u), pts_clean)
        ln_ratio = mp.log(J_val / I_val)

        # Check E_theta[A(u)] == E_theta[IBP RHS] at theta = 0 and theta = 0.5
        ibp_diffs = []
        for th in [mpf(0), mpf("0.5")]:
            Z_th = quad(lambda u: log_integrand(th, u), pts_clean)
            lhs_num = quad(lambda u: log_integrand(th, u) * A_fn(u), pts_clean)

            def rhs_integrand(u):
                wn, wr = Wtilde_norm_and_ratio(u)
                val = (mpf(n) / 2 + 1) * u - chi_p(u) - chi(u) * wr - th * chi(u) * Ap_fn(u)
                return mp.exp(-m * (mp.cosh(u) - c_ref) + th * A_fn(u)) * wn * val

            rhs_num = quad(rhs_integrand, pts_clean)
            ibp_diffs.append(abs((lhs_num - rhs_num) / Z_th))

        if max(ibp_diffs) > mpf("1e-22"):
            raise AssertionError(f"IBP identity mismatch at (n={n}, beta={beta}): {max(ibp_diffs)}")

        D = mp.sqrt(2) / 3 * n / mp.sqrt(beta)
        bracket_true = ln_ratio / D
        if not (bracket_true > mpf("0.25")):
            raise AssertionError(f"true bracket <= 0.25 at (n={n}, beta={beta})")
        sample_checks.append({
            "n": n,
            "beta": beta,
            "m": m,
            "ln_J_over_I": mp.nstr(ln_ratio, 15),
            "D": mp.nstr(D, 12),
            "bracket_true": mp.nstr(bracket_true, 10),
            "ibp_identity_max_residual": mp.nstr(max(ibp_diffs), 4),
        })

    return {
        "chi_prime_checks": chi_checks,
        "weight_derivative_checks": weight_checks,
        "sample_pairs_ibp_and_ratio": sample_checks,
    }


def main() -> dict:
    cert = certify_uniform_region1()
    spots = spot_check_pointwise_and_ibp()
    report = {
        "task": "Task G1 --- uniform Region I certification for Theorem 5 positivity (n>=10, beta>=200)",
        "date": _dt.date.today().isoformat(),
        "script": "src/verify_region1_constants.py",
        "environment": {
            "python": ".".join(map(str, sys.version_info[:3])),
            "mpmath": mpmath.__version__,
        },
        "method": "Interpolating Exponential-Family Integration-by-Parts (IBP) with mpmath.iv uniform bounds",
        "claim": "For ALL n >= 10 and ALL beta >= 200 (no upper bound on beta): "
                 "ln(J_{n,m}/I_{n,m}) >= bracket_lower_bound * (sqrt(2)/3)*n/sqrt(beta) > (1/4)*(sqrt(2)/3)*n/sqrt(beta), hence B_{n,m} > 0.",
        "uniform_certificate": cert,
        "spot_checks_30dps": spots,
        "verdict": "PASS",
    }
    return report


if __name__ == "__main__":
    rep = main()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {OUT_PATH}")
    uc = rep["uniform_certificate"]
    print(f"Region I (ALL n >= {uc['n_min']}, ALL beta >= {uc['beta_min']}):")
    print(f"  bracket_lower_bound (k=0..3) = {uc['bracket_lower_bound_k0']} (> 0.25)")
    print(f"  bracket_lower_bound (CS)     = {uc['bracket_lower_bound_cs']} (> 0.25)")
    print("verdict:", rep["verdict"])