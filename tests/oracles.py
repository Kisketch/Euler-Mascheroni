"""Pure independent mathematical oracles for E2E verification.

STRICT INVARIANT: ZERO imports from ``src/`` anywhere in this module.
All mathematical objects (harmonic sums, lcm, p-adic valuations, SymPy symbolic
identities, mpmath.iv enclosures, 1D product-kernel quadratures, exact rational
series) are computed directly from first-principles definitions.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Callable

import mpmath as mp
import sympy as sp

BERNOULLI_EVEN: dict[int, Fraction] = {
    2: Fraction(1, 6),
    4: Fraction(-1, 30),
    6: Fraction(1, 42),
    8: Fraction(-1, 30),
    10: Fraction(5, 66),
    12: Fraction(-691, 2730),
    14: Fraction(7, 6),
    16: Fraction(-3617, 510),
    18: Fraction(43867, 798),
    20: Fraction(-174611, 330),
    22: Fraction(854513, 138),
    24: Fraction(-236364091, 2730),
}


def harmonic_frac(k: int) -> Fraction:
    if k < 0:
        raise ValueError(f"harmonic_frac expects k >= 0, got {k}")
    return sum((Fraction(1, j) for j in range(1, k + 1)), Fraction(0))


def harmonic_power_frac(k: int, r: int) -> Fraction:
    if k < 0 or r < 1:
        raise ValueError(f"Invalid harmonic_power_frac({k}, {r})")
    return sum((Fraction(1, j**r) for j in range(1, k + 1)), Fraction(0))


def lcm_upto(m: int) -> int:
    res = 1
    for i in range(1, m + 1):
        res = math.lcm(res, i)
    return res


def vp_factorial(n: int, p: int) -> int:
    if p < 2:
        raise ValueError(f"Prime p >= 2 required, got {p}")
    tot = 0
    pk = p
    while pk <= n:
        tot += n // pk
        pk *= p
    return tot


def vp_int(val: int, p: int) -> int:
    if val == 0:
        raise ValueError("v_p(0) is +infinity")
    val = abs(val)
    cnt = 0
    while val % p == 0:
        val //= p
        cnt += 1
    return cnt


# --------------------------------------------------------------------------- #
# Theorem 1 / Theorem 4 exact rational & symbolic oracles
# --------------------------------------------------------------------------- #
def eval_FIp_frac(n: int, p: int, x: Fraction = Fraction(1)) -> tuple[Fraction, Fraction]:
    """Exact (F1, F2) for Type I iterated MOP linear form F_n^{(I|p)}(x)."""
    F1 = Fraction(0)
    F2 = Fraction(0)
    xk = Fraction(1)
    for k in range(n + 1):
        w = Fraction(math.comb(n, k) ** 2 * (math.comb(n + k, k) ** p), math.factorial(k)) * xk
        F2 += w
        F1 += w * ((p + 3) * harmonic_frac(k) - 2 * harmonic_frac(n - k) - p * harmonic_frac(n + k))
        xk *= x
    return F1, F2


def eval_Fnm2_frac(n: int, m: int) -> Fraction:
    tot = Fraction(0)
    for k in range(n + 1):
        c_k = Fraction(math.comb(n, k) ** 2 * math.prod(range(m + 1, m + k + 1)), m**k)
        tot += c_k
    return tot


def eval_An_m_frac(n: int, m: int) -> Fraction:
    """Exact rational A_{n,m} such that B_{n,m} = A_{n,m} - F_{n,m;2}*(gamma + ln m)."""
    tot = Fraction(0)
    for k in range(n + 1):
        c_k = Fraction(math.comb(n, k) ** 2 * math.prod(range(m + 1, m + k + 1)), m**k)
        tot += c_k * (harmonic_frac(m + k) + 2 * harmonic_frac(n - k) - 2 * harmonic_frac(k))
    return tot


def eval_Bnm_mp(n: int, m: int, dps: int = 80) -> mp.mpf:
    mp.mp.dps = dps
    A_frac = eval_An_m_frac(n, m)
    F2_frac = eval_Fnm2_frac(n, m)
    A = mp.mpf(A_frac.numerator) / mp.mpf(A_frac.denominator)
    F2 = mp.mpf(F2_frac.numerator) / mp.mpf(F2_frac.denominator)
    return A - F2 * (mp.euler + mp.log(m))


def thm4_exact_sympy() -> dict[str, Any]:
    """Symbolic derivation of Theorem 4 algebraic optimum (c*, z0*, z1*, kappa*)."""
    z, c = sp.symbols("z c", positive=True)
    # Envelope optimality gives Re(z1) = z0, Vieta gives z0 + 2 Re(z1) = c => c = 3 z0
    eq = sp.Eq(z**3, 3 * z * (1 - z) ** 2)
    sols = [s for s in sp.solve(eq, z) if s.is_real and 0 < s < 1]
    assert len(sols) == 1
    z0_star = sp.simplify(sols[0])
    c_star = sp.simplify(3 * z0_star)

    # Complex roots of t^3 - c^* (1-t)^2 = 0
    t = sp.Symbol("t")
    poly = sp.expand(t**3 - c_star * (1 - t) ** 2)
    other_quad = sp.simplify(poly / (t - z0_star))
    z1_sols = sp.solve(other_quad, t)
    im_sq = sp.simplify(sp.im(z1_sols[0]) ** 2)
    abs_sq = sp.simplify(sp.Abs(z1_sols[0]) ** 2)

    kappa_exact = sp.simplify(
        sp.log(sp.Abs(1 - z1_sols[0]) ** 2 / (1 - z0_star) ** 2)
    )
    kappa_closed = 3 * sp.log(1 + sp.sqrt(3))
    assert sp.simplify(sp.exp(kappa_exact) - (1 + sp.sqrt(3)) ** 3) == 0
    assert abs(complex(sp.N(kappa_exact - kappa_closed, 80))) < 1e-70

    return {
        "z0_star": z0_star,
        "c_star": c_star,
        "abs_z1_sq": abs_sq,
        "im_z1_sq": im_sq,
        "kappa_exact": kappa_closed,
        "z0_float": float(sp.N(z0_star, 30)),
        "c_float": float(sp.N(c_star, 30)),
        "kappa_float": float(sp.N(kappa_closed, 30)),
    }


def brent_mcmillan_oracle(dps: int = 40) -> dict[str, float]:
    mp.mp.dps = dps
    beta_bm = mp.findroot(lambda b: b * (mp.log(b) - 1) - 1, mp.mpf("3.59"))
    bm_const = 2 / beta_bm
    kappa_star = 3 * mp.log(1 + mp.sqrt(3))
    return {
        "beta_bm": float(beta_bm),
        "bm_const": float(bm_const),
        "improvement_over_bm": float(kappa_star / bm_const),
    }


def thm4_smooth_clearing_frac(
    n: int, a: int, b: int, M2: int, M3: int, dps: int = 200
) -> tuple[int, int, float]:
    """Exact clearing for Theorem 4 with X = 2^a 3^b via L_{M2}(2) and L_{M3}(3/2)."""
    X = Fraction((2**a) * (3**b))
    F1, F2 = eval_FIp_frac(n, 0, X)
    L2 = sum((Fraction(1, j * (2**j)) for j in range(1, M2 + 1)), Fraction(0))
    L3 = sum((Fraction(1, j * (3**j)) for j in range(1, M3 + 1)), Fraction(0))
    L_tilde = (a + b) * L2 + b * L3
    S = (2**M2) * (3**M3) * math.factorial(n) * math.lcm(lcm_upto(n), lcm_upto(M2), lcm_upto(M3))
    P_frac = S * (F1 - F2 * L_tilde)
    Q_frac = S * F2
    assert P_frac.denominator == 1 and Q_frac.denominator == 1
    P_int, Q_int = P_frac.numerator, Q_frac.numerator

    mp.mp.dps = dps
    err = abs(mp.mpf(P_int) / mp.mpf(Q_int) - mp.euler)
    r_val = float(-mp.log(err) / mp.log(mp.mpf(Q_int)))
    return P_int, Q_int, r_val


# --------------------------------------------------------------------------- #
# Theorem 5 residual interval + exact rational bracket + Region I/III oracles
# --------------------------------------------------------------------------- #
def _atanh_enc(z: Fraction, tol: Fraction) -> tuple[Fraction, Fraction]:
    z2 = z * z
    s = Fraction(0)
    p = z
    j = 0
    while True:
        s += p / (2 * j + 1)
        tail = 2 * p * z2 / ((2 * j + 3) * (1 - z2))
        if tail < tol:
            return 2 * s, 2 * (s + tail)
        p *= z2
        j += 1


def _ln_int_enc(K: int, tol: Fraction) -> tuple[Fraction, Fraction]:
    if K == 1:
        return Fraction(0), Fraction(0)
    a = 0
    r = K
    while r % 2 == 0:
        r //= 2
        a += 1
    ln2_lo, ln2_hi = _atanh_enc(Fraction(1, 3), tol / max(1, K.bit_length() + 4))
    if r == 1:
        return a * ln2_lo, a * ln2_hi
    b = r.bit_length() - 1
    t = Fraction(r, 2**b)
    z = (t - 1) / (t + 1)
    lnt_lo, lnt_hi = _atanh_enc(z, tol / 4)
    return (a + b) * ln2_lo + lnt_lo, (a + b) * ln2_hi + lnt_hi


def _gamma_rational_enc(K: int = 300, R: int = 30) -> tuple[Fraction, Fraction]:
    """Rigorous Euler-Maclaurin rational bracket for gamma."""
    Hk = harmonic_frac(K)
    tol = Fraction(1, 10**90)
    lnK_lo, lnK_hi = _ln_int_enc(K, tol)
    em_sum = Fraction(-1, 2 * K)
    # Using mp.bernfrac locally for arbitrary order
    for r in range(1, R + 1):
        b2r = mp.bernfrac(2 * r)
        b_frac = Fraction(int(b2r[0]), int(b2r[1]))
        em_sum += b_frac / (2 * r * (K ** (2 * r)))
    # Next neglected term bounds remainder with same sign
    b_next = mp.bernfrac(2 * R + 2)
    b_next_frac = Fraction(int(b_next[0]), int(b_next[1]))
    rem_bound = b_next_frac / ((2 * R + 2) * (K ** (2 * R + 2)))
    # DLMF 2.10.8: H_K - ln K = gamma + 1/(2K) - sum_{r>=1} B_{2r}/(2r K^{2r})
    # Careful with sign: psi(K+1) - ln K = 1/(2K) - sum_{r=1}^R B_{2r}/(2r K^{2r}) - rem
    # Check signs: B_2 = 1/6, so H_K - ln K = gamma + 1/(2K) - 1/(12 K^2) + 1/(120 K^4) - ...
    sum_corr = Fraction(1, 2 * K)
    for r in range(1, R + 1):
        b2r = mp.bernfrac(2 * r)
        b_frac = Fraction(int(b2r[0]), int(b2r[1]))
        sum_corr -= b_frac / (2 * r * (K ** (2 * r)))
    # Neglected term has opposite sign from -B_{2R+2}/((2R+2)K^{2R+2})
    neglected = -rem_bound
    base = Hk - sum_corr
    # base - lnK - neglected encloses gamma; bracket with endpoints sorted
    e1 = base - lnK_hi
    e2 = base - lnK_lo - neglected
    return (min(e1, e2), max(e1, e2))


def certify_63_pairs_iv(dps: int = 80, gamma_shift: Fraction = Fraction(0)) -> dict[str, Any]:
    """Independent mpmath.iv + exact rational bracket + 200-dps digamma check on all 63 residual pairs."""
    pairs = [(n, m) for n in range(1, 10) for m in range(n, 2 * n + 2)]
    assert len(pairs) == 63

    g_lo, g_hi = _gamma_rational_enc()
    g_lo += gamma_shift
    g_hi += gamma_shift
    ln_tol = Fraction(1, 10**90)
    ln_cache: dict[int, tuple[Fraction, Fraction]] = {}

    mp.iv.dps = dps
    mp.mp.dps = 200
    g_iv = mp.iv.euler + (mp.iv.mpf(gamma_shift.numerator) / mp.iv.mpf(gamma_shift.denominator))

    rows: list[dict[str, Any]] = []
    tightest: dict[str, Any] | None = None
    for n, m in pairs:
        A_f = eval_An_m_frac(n, m)
        F2_f = eval_Fnm2_frac(n, m)
        if m not in ln_cache:
            ln_cache[m] = _ln_int_enc(m, ln_tol)
        lm_lo, lm_hi = ln_cache[m]
        lo_q = A_f - F2_f * (g_hi + lm_hi)
        hi_q = A_f - F2_f * (g_lo + lm_lo)

        A_iv = mp.iv.mpf(A_f.numerator) / mp.iv.mpf(A_f.denominator)
        F2_iv = mp.iv.mpf(F2_f.numerator) / mp.iv.mpf(F2_f.denominator)
        B_iv = A_iv - F2_iv * (g_iv + mp.iv.log(m))

        digamma_val = (
            mp.mpf(A_f.numerator) / mp.mpf(A_f.denominator)
            - (mp.mpf(F2_f.numerator) / mp.mpf(F2_f.denominator))
            * (mp.euler + mp.mpf(gamma_shift.numerator) / mp.mpf(gamma_shift.denominator) + mp.log(m))
        )
        lo_q_mp = mp.mpf(lo_q.numerator) / mp.mpf(lo_q.denominator)
        hi_q_mp = mp.mpf(hi_q.numerator) / mp.mpf(hi_q.denominator)

        row = {
            "n": n,
            "m": m,
            "lo_iv_pos": bool(B_iv.a > 0),
            "lo_q_pos": bool(lo_q > 0),
            "lo_q": float(lo_q_mp),
            "digamma_in_bracket": bool(lo_q_mp <= digamma_val <= hi_q_mp),
        }
        rows.append(row)
        if tightest is None or lo_q_mp < tightest["lo_q_mp"]:
            tightest = {"n": n, "m": m, "lo_q_mp": lo_q_mp, "lo_q": lo_q}

    return {
        "count": len(rows),
        "all_iv_positive": all(r["lo_iv_pos"] for r in rows),
        "all_q_positive": all(r["lo_q_pos"] for r in rows),
        "all_digamma_inside": all(r["digamma_in_bracket"] for r in rows),
        "tightest": tightest,
        "rows": rows,
    }


def region1_window_oracle(n: int, beta: int, exact_1d: bool = True, dps: int = 45) -> dict[str, Any]:
    """Independent Region I (C1)-(C4) + 1D product-kernel oracle."""
    mp.mp.dps = dps
    m = mp.mpf(n) * mp.mpf(beta)
    S = mp.sqrt((2 * n + 1) / m)
    s_lo = mp.mpf("0.90") * S
    s_hi = mp.mpf("1.00") * S
    s_hi_I = mp.mpf("1.03") * S
    D = mp.sqrt(2) / 3 * n / mp.sqrt(beta)

    PhiJp0 = lambda s: (m + n + 2) / (1 - s) - m / (1 - s) ** 2 + (2 * n + 1) / s

    c1_ok = (
        PhiJp0(s_lo) + (n + 1) / 2 > 0
        and PhiJp0(s_hi) + (n + 1) / (1 - s_hi) < 0
    )
    sigma = 1 / mp.sqrt(2 * m)
    sig_ratio = sigma / s_lo
    c2_ok = s_lo - 4 * sigma > 0

    res: dict[str, Any] = {
        "n": n,
        "beta": beta,
        "S": float(S),
        "D": float(D),
        "c1_ok": bool(c1_ok),
        "c2_ok": bool(c2_ok),
        "sig_ratio": float(sig_ratio),
    }

    if exact_1d:
        cn = mp.beta(n + 1, n + 1)
        def Zratio(s):
            return mp.quad(lambda w: (w * (1 - w)) ** n * (1 - s * (1 - w)) ** (-(n + 1)), [0, mp.mpf("0.5"), 1]) / cn
        u = 1 / mp.sqrt(m)
        J = mp.quad(lambda t: t ** (2 * n + 1) * mp.exp(-(m + n + 2) * mp.log(1 - t * u) - m / (1 - t * u) + m) * Zratio(t * u), [0, 1, 2, 4, 8, 14, 20])
        I = mp.quad(lambda t: t ** (2 * n + 1) * mp.exp(m * mp.log(1 - t * u) - m * (1 - t * u) + m) * Zratio(t * u), [0, 1, 2, 4, 8, 14, 20])
        ln_ratio = mp.log(J / I)
        res["ln_ratio"] = float(ln_ratio)
        res["ln_ratio_over_D"] = float(ln_ratio / D)
    return res


def region3_Cn_oracle(n: int) -> Fraction:
    return Fraction((n + 3) * (math.factorial(n) ** 3), 3 * (2 ** (n + 1)) * math.factorial(2 * n))


def region3_series_check(n: int, max_pow: int | None = None) -> list[Fraction]:
    """Exact 1/m expansion coefficients b_0..b_M of B_{n,m}."""
    if max_pow is None:
        max_pow = n + 1
    deg = max_pow

    def poly_mul(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
        out = [Fraction(0)] * (deg + 1)
        for i, ai in enumerate(a):
            if ai == 0:
                continue
            for j, bj in enumerate(b):
                if i + j <= deg:
                    out[i + j] += ai * bj
        return out

    # Precompute 1/(m + a)^r = eps^r / (1 + a*eps)^r expansion
    # psi(m+k+1) - ln m = ln(1 + (k+1)eps) - 1/(2(m+k+1)) - sum B_{2r}/(2r (m+k+1)^{2r})
    def inv_shifted_pow(a: int, power: int) -> list[Fraction]:
        # (1 + a*eps)^(-power) * eps^power
        base = [Fraction(0)] * (deg + 1)
        # (1 + a*eps)^(-power) = sum_{j>=0} binom(-power, j) (a*eps)^j
        # Actually easier: 1/(1 + a*eps) = sum (-a)^j eps^j, multiply `power` times
        inv1 = [Fraction((-a) ** j) for j in range(deg + 1)]
        cur = [Fraction(1)] + [Fraction(0)] * deg
        for _ in range(power):
            cur = poly_mul(cur, inv1)
        # shift by `power`
        return [Fraction(0)] * min(power, deg + 1) + cur[: max(0, deg + 1 - power)]

    total = [Fraction(0)] * (deg + 1)
    for k in range(n + 1):
        # c_k(eps) = binom(n,k)^2 * prod_{j=1}^k (1 + j*eps)
        ck = [Fraction(math.comb(n, k) ** 2)] + [Fraction(0)] * deg
        for j in range(1, k + 1):
            ck = poly_mul(ck, [Fraction(1), Fraction(j)] + [Fraction(0)] * (deg - 1))

        # Bracket = ln(1 + (k+1)eps) - (1/2) eps/(1+(k+1)eps) - sum_{r>=1} B_{2r}/(2r) eps^{2r}/(1+(k+1)eps)^{2r} + 2H_{n-k} - 2H_k
        br = [Fraction(0)] * (deg + 1)
        br[0] = 2 * harmonic_frac(n - k) - 2 * harmonic_frac(k)
        for p_idx in range(1, deg + 1):
            br[p_idx] += Fraction(((-1) ** (p_idx + 1)) * ((k + 1) ** p_idx), p_idx)
        t1 = inv_shifted_pow(k + 1, 1)
        for p_idx in range(deg + 1):
            br[p_idx] -= Fraction(1, 2) * t1[p_idx]
        r = 1
        while 2 * r <= deg:
            b2r = mp.bernfrac(2 * r)
            b_frac = Fraction(int(b2r[0]), int(b2r[1]))
            tr = inv_shifted_pow(k + 1, 2 * r)
            for p_idx in range(deg + 1):
                br[p_idx] -= (b_frac / (2 * r)) * tr[p_idx]
            r += 1

        prod_poly = poly_mul(ck, br)
        for p_idx in range(deg + 1):
            total[p_idx] += prod_poly[p_idx]

    return total


# --------------------------------------------------------------------------- #
# Theorem 6 Type II Gompertz exact SymPy / Fraction oracle
# --------------------------------------------------------------------------- #
def eval_FIIp_frac(n: int, p: int) -> tuple[Fraction, Fraction]:
    """Independent SymPy polynomial division oracle for F_n^{(II|p)}(1)."""
    s = sp.Symbol("s")
    num = sp.Poly(sp.prod((-s + j for j in range(n))) ** (p + 1), s, domain="QQ")
    den = sp.Poly(sp.prod((s + 1 + j for j in range(n + 1))), s, domain="QQ")
    q_poly, _ = sp.div(num, den)

    # Expand q_poly in rising Pochhammer basis (s+1)_m
    p_cur = q_poly
    c_list: list[sp.Rational] = []
    m = 0
    while not p_cur.is_zero:
        val = p_cur.eval(-(m + 1))
        c_list.append(sp.Rational(val))
        p_cur, rem = sp.div(p_cur - val, sp.Poly(s + m + 1, s, domain="QQ"))
        assert rem.is_zero
        m += 1

    sum_c = sp.Rational(sum(c_list))
    F2 = Fraction(0)
    F1_tail = Fraction(0)
    for k in range(n + 1):
        term = Fraction(math.comb(n, k) * (math.comb(n + k, k) ** (p + 1)), math.factorial(k))
        F2 += term
        inner = sum(((-1) ** j) * math.factorial(k - 1 - j) for j in range(k))
        F1_tail += ((-1) ** k) * term * inner
    F1 = -(Fraction(int(sum_c.p), int(sum_c.q)) / (math.factorial(n) ** p) + F1_tail)
    return F1, F2


# --------------------------------------------------------------------------- #
# Stage II / Stage III / M2 independent oracles (F5-F9)
# --------------------------------------------------------------------------- #
def moving_target_tilde_F1_frac(n: int, m: int) -> Fraction:
    """WP3.1 moving-target rational part: tilde{F}_{n,m;1} = A_{n,m} - H_m * F_{n,m;2}."""
    return eval_An_m_frac(n, m) - harmonic_frac(m) * eval_Fnm2_frac(n, m)


def d_order_R0_frac(d: int, n: int, m: int) -> Fraction:
    """WP2.1 exact rational part R_0 for d-fold pole residue sum (no zeta/gamma)."""
    tot = Fraction(0)
    for k in range(n + 1):
        j = n - k
        C: dict[int, Fraction] = {
            1: d * (harmonic_frac(j) - harmonic_frac(k)) + harmonic_frac(m + k)
        }
        for r in range(2, d):
            C[r] = (
                d * ((-1) ** r) * math.factorial(r - 1) * (harmonic_power_frac(k, r) - harmonic_power_frac(j, r))
                + ((-1) ** (r + 1)) * math.factorial(r - 1) * harmonic_power_frac(m + k, r)
            )
        A = [Fraction(0)] * d
        for r in range(1, d):
            A[r] = C[r] / math.factorial(r)
        cur = [Fraction(0)] * d
        cur[0] = Fraction(1)
        exp_poly = [Fraction(0)] * d
        exp_poly[0] = Fraction(1)
        for t in range(1, d):
            nxt = [Fraction(0)] * d
            for a_deg in range(d):
                if cur[a_deg] == 0:
                    continue
                for b_deg in range(1, d - a_deg):
                    nxt[a_deg + b_deg] += cur[a_deg] * A[b_deg]
            cur = nxt
            for a_deg in range(d):
                exp_poly[a_deg] += cur[a_deg] / math.factorial(t)
        pref = Fraction((math.comb(n, k) ** d) * math.prod(range(m + 1, m + k + 1)), m**k)
        tot += pref * exp_poly[d - 1]
    return tot


def probe2b_saddle_gap(d: int, beta: float, dps: int = 40) -> dict[str, float]:
    """Asymptotic symmetric saddle gap phi_J - phi_I for d-fold integral."""
    mp.mp.dps = dps
    b = mp.mpf(str(beta))
    xJ = mp.findroot(lambda x: x ** (-d) - 1 - 1 / (b * (1 - x)), (mp.mpf("0.5"), mp.mpf("0.9999")), solver="anderson")
    xI = mp.findroot(lambda x: x**d - 1 + x / (b * (1 - x)), (mp.mpf("0.5"), mp.mpf("0.9999")), solver="anderson")
    phiJ = -d * (b + 1) * mp.log(xJ) - b * (xJ ** (-d)) + d * mp.log(1 - xJ) + b
    phiI = d * b * mp.log(xI) - b * (xI**d) + d * mp.log(1 - xI) + b
    return {
        "xJ": float(mp.re(xJ)),
        "xI": float(mp.re(xI)),
        "phiJ_minus_phiI": float(mp.re(phiJ - phiI)),
    }


def cmf_3F1_eval_F2(n: int, m: int, X: Fraction) -> Fraction:
    """F_{n,m;2}(X) = sum_{k=0}^n C(n,k)^2 (m+k)!/m! X^{-k} = 3F1(-n,-n,m+1;1;1/X)."""
    tot = Fraction(0)
    for k in range(n + 1):
        tot += Fraction(math.comb(n, k) ** 2 * math.prod(range(m + 1, m + k + 1))) / (X**k)
    return tot


def cmf_3F1_zero_curvature_check(
    M_n_func: Callable[[Any, Any, Any], sp.Matrix],
    M_m_func: Callable[[Any, Any, Any], sp.Matrix],
) -> bool:
    """Verify M_n(n,m+1,X)*M_m(n,m,X) == M_m(n+1,m,X)*M_n(n,m,X) symbolically over Q(n,m,X)."""
    n, m, X = sp.symbols("n m X")
    lhs = M_n_func(n, m + 1, X) * M_m_func(n, m, X)
    rhs = M_m_func(n + 1, m, X) * M_n_func(n, m, X)
    diff = sp.simplify(lhs - rhs)
    return diff == sp.zeros(*diff.shape)


def ap_lcm(q: int, a: int, m: int) -> int:
    """Arithmetic-progression lcm d_{q,a}(m) = lcm{q*j + a : 0 <= j <= m}."""
    res = 1
    for j in range(m + 1):
        val = q * j + a
        if val > 0:
            res = math.lcm(res, val)
    return res


def gamma_aq_B_mp(a: int, q: int, n: int, m: int, dps: int = 120) -> dict[str, Any]:
    """Evaluate shifted B^{(a/q)}_{n,m} and -ln|B/F2|/n at arbitrary rational shift a/q."""
    mp.mp.dps = dps
    alpha = mp.mpf(a) / mp.mpf(q)
    F2 = mp.mpf(0)
    F1 = mp.mpf(0)
    for k in range(n + 1):
        ck = mp.binomial(n, k) ** 2 * mp.gamma(m + k + alpha) / mp.gamma(m + alpha) * (mp.mpf(m) ** (-k))
        F2 += ck
        F1 += ck * (mp.digamma(m + k + alpha) + 2 * float(harmonic_frac(n - k)) - 2 * float(harmonic_frac(k)))
        # Exact harmonic terms via mpf
    F2_ex = mp.mpf(0)
    F1_ex = mp.mpf(0)
    for k in range(n + 1):
        ck = mp.binomial(n, k) ** 2 * mp.gamma(m + k + alpha) / mp.gamma(m + alpha) * (mp.mpf(m) ** (-k))
        h_nk = sum((mp.mpf(1) / j for j in range(1, n - k + 1)), mp.mpf(0))
        h_k = sum((mp.mpf(1) / j for j in range(1, k + 1)), mp.mpf(0))
        F2_ex += ck
        F1_ex += ck * (mp.digamma(m + k + alpha) + 2 * h_nk - 2 * h_k)
    B = F1_ex - F2_ex * mp.log(m)
    return {
        "B": B,
        "F2": F2_ex,
        "B_positive": bool(B > 0),
        "rate": float(-mp.log(abs(B / F2_ex)) / n),
    }


def sondow_k2_linear_form(
    coeffs: dict[tuple[int, int], Fraction],
) -> tuple[Fraction, Fraction, dict[int, Fraction]]:
    """Exact linear form for int_{[0,1]^2} P(x,y) / ((1-xy)(-ln(xy))) dx dy, where P(1,1)=0.

    Returns (gamma_coeff, rational_part, {k: coeff_of_ln_k}).
    """
    if sum(coeffs.values()) != 0:
        raise ValueError("P(1,1) must be 0 for convergence of the Sondow double integral")
    gamma_coeff = sum((v for (a, b), v in coeffs.items() if a == b), Fraction(0))
    rat_part = Fraction(0)
    log_coeffs: dict[int, Fraction] = {}
    for (a, b), c in coeffs.items():
        if c == 0:
            continue
        if a == b:
            rat_part -= c * harmonic_frac(a)
        else:
            lo, hi = min(a, b), max(a, b)
            w = c / (hi - lo)
            for j in range(lo, hi):
                log_coeffs[j + 1] = log_coeffs.get(j + 1, Fraction(0)) - w
    log_coeffs = {k: v for k, v in log_coeffs.items() if v != 0}
    return gamma_coeff, rat_part, log_coeffs


def sondow_beukers_monomial_frac(a: int, b: int) -> Fraction:
    """Exact Fraction value of int_{[0,1]^2} (-ln(xy))/(1-xy) x^a y^b dx dy for a != b."""
    if a == b:
        raise ValueError("Diagonal a == b involves zeta(3), not a pure rational")
    lo, hi = min(a, b), max(a, b)
    return sum((Fraction(1, j * j) for j in range(lo + 1, hi + 1)), Fraction(0)) / (hi - lo)


def gcd_bnm_exact(n: int, k_pow: int) -> tuple[int, int, int, float]:
    """Exact P_{n,m}, Q_{n,m}, gcd(P,Q), ln(gcd)/ln(Q) for m = 2^k_pow."""
    m = 2**k_pow
    beta = m / n
    M = min(m, math.ceil(n * (math.log(beta) + math.log(8 * math.e) + 2) / math.log(2)))
    F2 = eval_Fnm2_frac(n, m)
    # F1 = A_{n,m} - k_pow * ln2_approx? Actually F_{n,m;1} = A_{n,m} - F2 * H_?
    # Wait: in Theorem 5, F_{n,m;1} = A_{n,m} - F2 * k_pow * ln 2 (because psi(m+k+1) = H_{m+k} - gamma)
    # And P_{n,m} = S * (A_{n,m} - F2 * k_pow * L_M), Q_{n,m} = S * F2, where S = 2^M m^n d_m.
    L_M = sum((Fraction(1, j * (2**j)) for j in range(1, M + 1)), Fraction(0))
    A = eval_An_m_frac(n, m)
    S = (2**M) * (m**n) * lcm_upto(m)
    P_f = S * (A - F2 * k_pow * L_M)
    Q_f = S * F2
    assert P_f.denominator == 1 and Q_f.denominator == 1
    P_i, Q_i = P_f.numerator, Q_f.numerator
    g = math.gcd(abs(P_i), Q_i)
    ratio = math.log(g) / math.log(Q_i) if g > 1 else 0.0
    return P_i, Q_i, g, ratio
