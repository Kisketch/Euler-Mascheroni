"""WP3.3 (Round 2 / Step 2.1): p-adic / GCD spectrum of Barnes/MOP approximants, n <= 80.

Falsification Gate III: does prime-factor cancellation rho_n = ln gcd(P_n,Q_n) / ln Q_n
approach 1 in any family?  Stdlib only (fractions, math, integer fixed-point constants),
so it runs unchanged under python3.14 on the device and in a sandbox without mpmath.

Two arithmetic routes per case:
  Route A: exact Fraction totals F1, F2, then P = S*F1, Q = S*F2 (asserted integral).
  Route B: term-wise integer sums; every single term is asserted exactly divisible,
           which also certifies term-wise clearing.  P, Q must agree bit-for-bit.
Scientific honesty: rho, r and r_eff are diagnostics; nothing here proves or suggests
irrationality of gamma.  All r values satisfy r -> 0 < 1 in every family tested.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from fractions import Fraction
from pathlib import Path

# ----------------------------------------------------------------------------
# Integer fixed-point constants (scale ONE = 2**PREC)
# ----------------------------------------------------------------------------
PREC = 4000
ONE = 1 << PREC


def fx_atanh_rat(p: int, q: int) -> int:
    """atanh(p/q) * ONE for 0 < p/q < 1 (floor-rounded series)."""
    s = 0
    t = (ONE * p) // q
    p2, q2 = p * p, q * q
    k = 1
    while t:
        s += t // k
        t = (t * p2) // q2
        k += 2
    return s


def fx_atan_inv(x: int) -> int:
    """atan(1/x) * ONE."""
    s = 0
    t = ONE // x
    x2 = x * x
    k = 1
    sign = 1
    while t:
        s += sign * (t // k)
        t //= x2
        k += 2
        sign = -sign
    return s


LN2 = 2 * fx_atanh_rat(1, 3)


def fx_ln_int(x: int) -> int:
    """ln(x) * ONE for integer x >= 1."""
    if x < 1:
        raise ValueError
    k = x.bit_length() - 1
    base = 1 << k
    if x == base:
        return k * LN2
    return k * LN2 + 2 * fx_atanh_rat(x - base, x + base)


PI = 16 * fx_atan_inv(5) - 4 * fx_atan_inv(239)
SQRT3 = math.isqrt(3 << (2 * PREC))
LN3 = fx_ln_int(3)


def fx_gamma() -> int:
    """Euler's constant via Brent-McMillan (B1): gamma = A/B - ln N + O(e^{-4N})."""
    N = 700  # e^{-4N} < 2^{-PREC}
    u = ONE  # ONE * N^k / k!
    h = 0  # ONE * H_k
    A = 0
    B = 0
    k = 0
    while True:
        a = u * u
        A += a * h
        B += a
        k += 1
        u = (u * N) // k
        if u == 0:
            break
        h += ONE // k
    return A // B - fx_ln_int(N)


GAMMA = fx_gamma()

PSI = {  # Gauss digamma closed forms, scale ONE
    (1, 2): -GAMMA - 2 * LN2,
    (1, 3): -GAMMA - (PI * ONE) // (2 * SQRT3) - (3 * LN3) // 2,
    (2, 3): -GAMMA + (PI * ONE) // (2 * SQRT3) - (3 * LN3) // 2,
    (1, 4): -GAMMA - PI // 2 - 3 * LN2,
}

GAMMA_REF_50 = "57721566490153286060651209008240243104215933593992"


def fx_to_decimal(x: int, digits: int) -> str:
    return str((abs(x) * 10**digits) >> PREC)


def psi_float(x: float) -> float:
    """Independent float digamma: recurrence to x+60 then asymptotic series."""
    s = 0.0
    y = x
    for _ in range(60):
        s -= 1.0 / y
        y += 1.0
    y2 = 1.0 / (y * y)
    asym = math.log(y) - 0.5 / y - y2 * (1 / 12 - y2 * (1 / 120 - y2 * (1 / 252 - y2 * (1 / 240 - y2 / 132))))
    return s + asym


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
_LN2_F = math.log(2.0)


def ln_big(x: int) -> float:
    x = abs(x)
    if x == 0:
        raise ValueError("ln(0)")
    b = x.bit_length()
    if b <= 900:
        return math.log(x)
    sh = b - 64
    return math.log(x >> sh) + sh * _LN2_F


_lcm_cache: dict[int, int] = {1: 1, 0: 1}


def lcm_upto(m: int) -> int:
    if m in _lcm_cache:
        return _lcm_cache[m]
    v = math.lcm(*range(1, m + 1)) if m > 1 else 1
    _lcm_cache[m] = v
    return v


def primes_upto(n: int) -> list[int]:
    if n < 2:
        return []
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))
    return [i for i in range(n + 1) if sieve[i]]


def vp(x: int, p: int) -> int:
    x = abs(x)
    c = 0
    while x % p == 0:
        x //= p
        c += 1
    return c


_H_cache: dict[int, list[Fraction]] = {}


def harmonic_frac(N: int) -> list[Fraction]:
    best = max((k for k in _H_cache if k >= N), default=None)
    if best is not None:
        return _H_cache[best]
    H = [Fraction(0)] * (N + 1)
    for k in range(1, N + 1):
        H[k] = H[k - 1] + Fraction(1, k)
    _H_cache[N] = H
    return H


def harmonic_int(N: int, L: int) -> list[int]:
    """[L*H_0, ..., L*H_N] as integers (L divisible by lcm(1..N))."""
    out = [0] * (N + 1)
    for k in range(1, N + 1):
        q, r = divmod(L, k)
        assert r == 0
        out[k] = out[k - 1] + q
    return out


def exact_div(num: int, den: int, what: str) -> int:
    q, r = divmod(num, den)
    if r != 0:
        raise AssertionError(f"term-wise clearing failed: {what}")
    return q


# ----------------------------------------------------------------------------
# Families: each returns dict(F1, F2, S, P_B, Q_B, target_fx, meta)
# ----------------------------------------------------------------------------
def fam_thm1(n: int, p: int) -> dict:
    S = math.factorial(n) * lcm_upto(n)
    H = harmonic_frac(2 * n)
    F1 = Fraction(0)
    F2 = Fraction(0)
    for k in range(n + 1):
        w = Fraction(math.comb(n, k) ** 2 * math.comb(n + k, k) ** p, math.factorial(k))
        F2 += w
        F1 += w * ((p + 3) * H[k] - 2 * H[n - k] - p * H[n + k])
    # Route B
    L = lcm_upto(2 * n)
    hi = harmonic_int(2 * n, L)
    dn = lcm_upto(n)
    PB = QB = 0
    nf = math.factorial(n)
    for k in range(n + 1):
        w = math.comb(n, k) ** 2 * math.comb(n + k, k) ** p * (nf // math.factorial(k))
        QB += dn * w
        hnum = (p + 3) * hi[k] - 2 * hi[n - k] - p * hi[n + k]
        PB += exact_div(dn * w * hnum, L, f"thm1 p={p} n={n} k={k}")
    return dict(F1=F1, F2=F2, S=S, P_B=PB, Q_B=QB, target_fx=GAMMA, meta={"p": p}, M_ln_primes=2 * n)


def m_of_n(n: int) -> int:
    x = max(n + 1.0, n * math.log(n) / math.log(math.log(n)))
    return 2 ** math.ceil(math.log2(x))


def fam_thm5(n: int, m: int, M_rule: str = "paper") -> tuple[dict, dict]:
    kexp = m.bit_length() - 1
    assert m == 1 << kexp and m >= n
    dm = lcm_upto(m)
    S = m**n * dm
    H = harmonic_frac(m + n)
    F1 = Fraction(0)
    F2 = Fraction(0)
    for j in range(n + 1):
        w = Fraction(math.comb(n, j) ** 2 * math.comb(m + j, j) * math.factorial(j), m**j)
        F2 += w
        F1 += w * (H[m + j] + 2 * H[n - j] - 2 * H[j])
    L = lcm_upto(m + n)
    hi = harmonic_int(m + n, L)
    PB = QB = 0
    mf = math.factorial(m)
    for j in range(n + 1):
        w = math.comb(n, j) ** 2 * (math.factorial(m + j) // mf) * m ** (n - j)
        QB += dm * w
        PB += exact_div(dm * w * (hi[m + j] + 2 * hi[n - j] - 2 * hi[j]), L, f"thm5 n={n} m={m} j={j}")
    core = dict(F1=F1, F2=F2, S=S, P_B=PB, Q_B=QB, target_fx=GAMMA + kexp * LN2, meta={"m": m}, M_ln_primes=m + n)

    beta = m / n
    if M_rule == "paper":
        M = min(m, math.ceil(n * (math.log(beta) + 3 * math.log(2) + 1 + 2) / math.log(2)))
    else:  # exp5 legacy rule
        M = min(m, int(math.ceil(n * (math.log(m / n) + 5.0) / math.log(2.0))))
    dM = lcm_upto(M)
    L_M = sum(Fraction(1, j * 2**j) for j in range(1, M + 1))
    Sf = 2**M * S
    F1f = F1 - kexp * L_M * F2
    Lint = 0
    for j in range(1, M + 1):
        Lint += exact_div(2**M * dM, j * 2**j, f"L_M j={j}")
    PBf = 2**M * PB - kexp * Lint * exact_div(QB, dM, "Q_core/d_M")
    QBf = 2**M * QB
    full = dict(F1=F1f, F2=F2, S=Sf, P_B=PBf, Q_B=QBf, target_fx=GAMMA, meta={"m": m, "M": M, "M_rule": M_rule}, M_ln_primes=max(m + n, M))
    return core, full


_R_cache: dict[tuple, list[Fraction]] = {}


def fam_aq(n: int, m: int, a: int, q: int) -> dict:
    key = (a, q, m + n)
    if key not in _R_cache:
        R = [Fraction(0)] * (m + n + 1)
        for i in range(m + n):
            R[i + 1] = R[i] + Fraction(q, a + q * i)
        _R_cache[key] = R
    R = _R_cache[key]
    H = harmonic_frac(n)
    F1 = Fraction(0)
    F2 = Fraction(0)
    prod = 1
    for j in range(n + 1):
        if j > 0:
            prod *= q * m + a + q * (j - 1)
        w = Fraction(math.comb(n, j) ** 2 * prod, (q * m) ** j)
        F2 += w
        F1 += w * (R[m + j] + 2 * H[n - j] - 2 * H[j])
    dn = lcm_upto(n)
    E_m = math.lcm(dn, *[a + q * i for i in range(m)])
    S = (q * m) ** n * E_m
    clearing = "lcm(d_n, d_{q,a}(m))"
    if (S * F1).denominator != 1 or (S * F2).denominator != 1:
        E_m = math.lcm(dn, *[a + q * i for i in range(m + n)])
        S = (q * m) ** n * E_m
        clearing = "lcm(d_n, d_{q,a}(m+n)) [fallback]"
    Lh = math.lcm(dn, *[a + q * i for i in range(m + n)])
    rint = [0] * (m + n + 1)
    for i in range(m + n):
        rint[i + 1] = rint[i] + exact_div(q * Lh, a + q * i, "Lh/(a+qi)")
    hi = harmonic_int(n, Lh)
    PB = QB = 0
    prod = 1
    for j in range(n + 1):
        if j > 0:
            prod *= q * m + a + q * (j - 1)
        w = math.comb(n, j) ** 2 * prod * (q * m) ** (n - j)
        QB += E_m * w
        PB += exact_div(E_m * w * (rint[m + j] + 2 * hi[n - j] - 2 * hi[j]), Lh, f"aq {a}/{q} n={n} m={m} j={j}")
    target = fx_ln_int(m) - PSI[(a, q)]
    return dict(F1=F1, F2=F2, S=S, P_B=PB, Q_B=QB, target_fx=target, meta={"m": m, "a": a, "q": q, "clearing": clearing}, M_ln_primes=m + n + q * (m + n))


# ----------------------------------------------------------------------------
# Case analysis
# ----------------------------------------------------------------------------
def analyse(family: str, n: int, d: dict, keep_primes: int = 263) -> dict:
    F1, F2, S = d["F1"], d["F2"], d["S"]
    PA, QA = S * F1, S * F2
    assert PA.denominator == 1 and QA.denominator == 1, f"{family} n={n}: S does not clear"
    P, Q = PA.numerator, QA.numerator
    routes_agree = (P == d["P_B"]) and (Q == d["Q_B"])
    g = math.gcd(P, Q)
    D = math.lcm(F1.denominator, F2.denominator)
    assert S % D == 0
    slack = S // D
    assert g % slack == 0
    intrinsic = g // slack
    lnQ, lng = ln_big(Q), ln_big(g)
    # error vs target
    X = d["target_fx"] * Q - (P << PREC)
    precision_ok = abs(X).bit_length() > Q.bit_length() + 64
    ln_err = ln_big(X) - ln_big(Q) - PREC * _LN2_F if X != 0 else float("-inf")
    upper = X < 0  # P/Q > target
    # prime table
    rest = g
    vp_tab = {}
    for pr in primes_upto(max(d["M_ln_primes"], 3)):
        if rest % pr == 0 or S % pr == 0:
            vg = vp(rest, pr) if rest % pr == 0 else 0
            if vg:
                rest //= pr**vg
            vs = vp(S, pr)
            if (vg or vs) and pr <= keep_primes:
                vp_tab[str(pr)] = [vg, vs]
    return {
        "family": family,
        "n": n,
        **d["meta"],
        "ln_S": ln_big(S),
        "ln_D": ln_big(D),
        "ln_Q": lnQ,
        "ln_gcd": lng,
        "ln_gcd_slack": ln_big(slack),
        "ln_gcd_intrinsic": ln_big(intrinsic),
        "ln_gcd_large_cofactor": ln_big(rest) if rest > 1 else 0.0,
        "rho": lng / lnQ,
        "rho_intrinsic": ln_big(intrinsic) / lnQ,
        "ln_err": ln_err,
        "r": -ln_err / lnQ,
        "r_eff": -ln_err / (lnQ - lng),
        "upper_approximant": upper,
        "precision_ok": precision_ok,
        "routes_agree": routes_agree,
        "vp_gcd_vs_S": vp_tab,
        "_int_digest": hashlib.sha256(f"{P}|{Q}".encode()).hexdigest(),
    }


def ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    return b, my - b * mx


def main(out_path: Path, exp5_path: Path | None, n_max: int = 80) -> dict:
    t0 = time.time()
    checks = {}

    # --- constant checks ---
    checks["gamma_50_digits"] = fx_to_decimal(GAMMA, 50) == GAMMA_REF_50
    psi_ok = {}
    for (a, q), v in PSI.items():
        fx = -int(fx_to_decimal(v, 15)) / 1e15 if v < 0 else int(fx_to_decimal(v, 15)) / 1e15
        psi_ok[f"{a}/{q}"] = abs(fx - psi_float(a / q)) < 1e-11
    checks["psi_closed_forms_vs_float"] = psi_ok

    cases = []
    # --- Thm1 p = 0,1,2 ---
    for p in (0, 1, 2):
        for n in range(2, n_max + 1):
            cases.append(analyse(f"Thm1_p{p}", n, fam_thm1(n, p)))
    # --- Thm5 core/full and AQ ---
    for n in range(4, n_max + 1):
        m = m_of_n(n)
        core, full = fam_thm5(n, m)
        cases.append(analyse("Thm5_core", n, core))
        cases.append(analyse("Thm5_full", n, full))
        for a, q in ((1, 2), (1, 3), (1, 4), (2, 3)):
            cases.append(analyse(f"AQ_{a}_{q}", n, fam_aq(n, m, a, q)))

    # --- reproduction: exp5 gcd_audit ---
    repro = {"available": False}
    if exp5_path is not None and exp5_path.exists():
        base = json.loads(exp5_path.read_text(encoding="utf-8"))["gcd_audit"]
        diffs = []
        for row in base:
            n = row["n"]
            if row["family"] == "Thm1_p1":
                c = analyse("repro", n, fam_thm1(n, 1))
            else:
                _, full = fam_thm5(n, row["m"], M_rule="exp5")
                c = analyse("repro", n, full)
            diffs.append({"family": row["family"], "n": n, "rho_baseline": row["gcd_frac"], "rho_now": c["rho"], "abs_diff": abs(c["rho"] - row["gcd_frac"])})
        repro = {"available": True, "rows": diffs, "pass": all(x["abs_diff"] < 1e-9 for x in diffs)}
    checks["exp5_gcd_audit_reproduced"] = repro.get("pass", None)

    # --- reproduction: Probe 4C (n=20, m=160) ---
    p4c = {}
    for a, q in ((1, 2), (1, 3), (1, 4), (2, 3)):
        c = analyse("probe4C", 20, fam_aq(20, 160, a, q))
        p4c[f"{a}/{q}"] = {"rate": -c["ln_err"] / 20, "B_positive": c["upper_approximant"]}
    checks["probe4C"] = {
        "rates": p4c,
        "pass": all(5.12585 - 5e-5 <= v["rate"] <= 5.13525 + 5e-5 and v["B_positive"] for v in p4c.values()),
        "note": "registered interval [5.1259,5.1353] is the rounded form of kickoff [5.12585,5.13525]; tolerance 5e-5",
    }
    checks["routes_agree_all"] = all(c["routes_agree"] for c in cases)
    checks["precision_ok_all"] = all(c["precision_ok"] for c in cases)
    checks["thm5_upper_all"] = all(c["upper_approximant"] for c in cases if c["family"].startswith("Thm5"))

    # --- summaries & gate ---
    fams = sorted({c["family"] for c in cases})
    summary = {}
    for f in fams:
        rows = [c for c in cases if c["family"] == f]
        tail = [c for c in rows if c["n"] >= 20]
        fit = [c for c in rows if c["n"] >= n_max // 2]
        b, a0 = ols([c["n"] for c in fit], [c["rho"] for c in fit])
        bi, ai = ols([c["n"] for c in fit], [c["rho_intrinsic"] for c in fit])
        smax = max(tail, key=lambda c: c["rho"])
        summary[f] = {
            "n_range": [rows[0]["n"], rows[-1]["n"]],
            "sup_rho_n_ge_20": smax["rho"],
            "argmax_n": smax["n"],
            "mean_rho_last20": sum(c["rho"] for c in rows[-20:]) / 20,
            "ols_window": [n_max // 2, n_max],
            "ols_slope": b,
            "ols_pred_rho_at_nmax": a0 + b * n_max,
            "ols_slope_intrinsic": bi,
            "max_r": max(c["r"] for c in rows),
            "max_r_eff": max(c["r_eff"] for c in rows),
            "max_r_eff_n_ge_20": max(c["r_eff"] for c in tail),
            "cases_r_eff_ge_1": [c["n"] for c in rows if c["r_eff"] >= 1],
            "r_at_nmax": rows[-1]["r"],
            "r_eff_at_nmax": rows[-1]["r_eff"],
            "gamma_only_target": f.startswith("Thm1") or f == "Thm5_full",
        }
    G3a = all(s["sup_rho_n_ge_20"] < 0.5 for s in summary.values())
    G3b = all(s["ols_pred_rho_at_nmax"] < 0.5 and s["ols_slope"] < 0.005 for s in summary.values())
    G3c_registered = all(s["max_r_eff"] < 1 for s in summary.values() if s["gamma_only_target"])
    G3c = all(s["max_r_eff_n_ge_20"] < 1 for s in summary.values() if s["gamma_only_target"])
    repro_ok = bool(checks["gamma_50_digits"]) and all(psi_ok.values()) and checks["probe4C"]["pass"] and checks["routes_agree_all"] and checks["precision_ok_all"] and (repro.get("pass") is not False)
    if not repro_ok:
        verdict = "FAILED (reproduction checks did not all pass; gate not read)"
    elif G3a and G3b and G3c:
        verdict = "BLOCKED / OBSTRUCTION (Gate III: no massive prime-factor cancellation; Round 3 -> Branch B)"
    else:
        verdict = "GATE III TRIGGERED (investigate prime extraction; not a proof)"

    digest = hashlib.sha256("".join(c["_int_digest"] for c in cases).encode()).hexdigest()
    for c in cases:
        c.pop("_int_digest")
    out = {
        "tool": "src/wp33_gcd_spectrum.py",
        "step": "Round 2 / Step 2.1 (WP3.3, Feature F5)",
        "prec_bits": PREC,
        "n_max": n_max,
        "integer_payload_sha256": digest,
        "checks": checks,
        "exp5_reproduction": repro,
        "gate_III": {
            "G3a_sup_rho_lt_half": G3a,
            "G3b_no_trend_to_one": G3b,
            "G3c_registered_all_n": G3c_registered,
            "G3c_revised_n_ge_20": G3c,
            "plan_revision": (
                "G3.c as pre-registered (max r_eff < 1 over all n) is ill-posed: for n <= 4 the denominators are "
                "below e^15 and any good rational trivially has r > 1; irrationality criteria concern liminf. "
                "Revised G3.c' restricts to n >= 20 (ln Q >= ~60). The registered result is kept and reported."
            ),
        },
        "verdict": verdict,
        "summary": summary,
        "not_claimed": [
            "No statement about irrationality of gamma or delta; r -> 0 < 1 in all families.",
            "B^{(d)} (d=3,4) and Kalisch CMF trajectories are deferred.",
            "Finite-n evidence only (n <= 80); not an asymptotic theorem about gcd growth.",
        ],
        "seconds": round(time.time() - t0, 1),
        "cases": cases,
    }
    out_path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__" and "WORKSPACE_DIR" not in globals():
    root = Path(__file__).resolve().parent.parent
    res = main(root / "results" / "wp33_gcd_spectrum.json", root / "results" / "exp5_gompertz_barriers.json")
    print("verdict:", res["verdict"])
    print("integer_payload_sha256:", res["integer_payload_sha256"])
