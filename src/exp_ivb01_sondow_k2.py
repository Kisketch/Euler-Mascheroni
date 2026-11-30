#!/usr/bin/env python3
"""Exp-IVB-01: minimal Sondow-type Vandermonde-squared scan (k=2, s=0/1, G=S2).

Route IV-B first falsifiable experiment (Track IV-B1 minimal probe):
  I_{n,s} = int_[0,1]^2 P_{n,s}(x,y) / ((1-xy)(-ln(xy))) dx dy
  P_{n,s}(x,y) = (x-y)^{2s} [x(1-x)y(1-y)]^n   (symmetric-squared,
  antisym-derived diagonal-vanishing Vandermonde factor; G = S2 orbit is
  trivial on this symmetric kernel, orbit size 1, recorded explicitly).

Exact evaluation (no series truncation) via the Sondow k=2 linear form
(provenance: same combinatorics as tests/oracles.py::sondow_k2_linear_form,
reimplemented here stdlib-only; cross-checked by T1_F06_01 against mpmath
2D quadrature to <1e-35):
  I_{n,s} = (Gc*gamma + Rp + sum_k Lc_k*ln k) / S
with S = lcm(1..2n+2s). Dual routes must agree bit-for-bit:
  Route A: aggregate Fraction formula -> S-scaled integers.
  Route B: independent per-monomial integer ledger -> same integers.
Transcendental smallness |I| via 4000-bit fixed-point quarantine
(provenance: fx core copied from src/wp33_gcd_spectrum.py).

Mechanism under test (Appery extra-gcd): Phi_n = gcd of the FULL cleared
coefficient vector (Gc, Rp, {Lc_k}); rho_n = ln Phi_n / ln S_n.
Phi^pred_n = 1 (symmetric kernel -> trivial S2 orbit; polynomial content of
P_{n,s} is 1 by Gauss lemma) -> predicts NO forced extra divisor.
Kill (pre-registered): max_{n>=15} rho_n < 0.20 with no rising trend over
n=20..30 -> NO-SIGNAL -> Track IV-B minimal probe FAILS (stop-loss):
log as No-Go evidence for Paper 3.

Honesty notes:
- lc != 0 for every n,s tested: the form mixes gamma with logs, so this is
  NOT a pure gamma approximant; rho/r measure coefficient-gcd/smallness
  of a multi-constant linear form, never irrationality evidence.
- r_n = -ln|I_n|/ln S_n may exceed 1 (linear-form smallness); it does not
  imply anything about gamma (log-obstruction blocks the criterion).
- k=3,4: OPEN (blocked: no verified exact Sondow k>=3 linear-form oracle;
  nothing claimed for k>=3 in this probe).

Stdlib only. r -> 0 < 1 expected for every pure-gamma projection here.
"""

from __future__ import annotations

import json
import math
import time
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "exp_ivb01_sondow_k2.json"

PREC = 4000
ONE = 1 << PREC
LN2_F = math.log(2.0)


# ---------------------------------------------------------------- fixed point
def fx_atanh_rat(p: int, q: int) -> int:
    s = 0
    t = (ONE * p) // q
    p2, q2 = p * p, q * q
    k = 1
    while t:
        s += t // k
        t = (t * p2) // q2
        k += 2
    return s


LN2 = 2 * fx_atanh_rat(1, 3)


def fx_ln_int(x: int) -> int:
    if x < 1:
        raise ValueError
    k = x.bit_length() - 1
    base = 1 << k
    if x == base:
        return k * LN2
    return k * LN2 + 2 * fx_atanh_rat(x - base, x + base)


def fx_gamma() -> int:
    N = 700  # e^{-4N} < 2^{-PREC}
    u = ONE
    h = 0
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
_LN_CACHE: dict[int, int] = {1: 0}


def ln_fx(k: int) -> int:
    if k not in _LN_CACHE:
        _LN_CACHE[k] = fx_ln_int(k)
    return _LN_CACHE[k]


def ln_big(x: int) -> float:
    x = abs(x)
    if x == 0:
        raise ValueError("ln(0)")
    b = x.bit_length()
    if b <= 900:
        return math.log(x)
    sh = b - 64
    return math.log(x >> sh) + sh * LN2_F


_lcm_cache: dict[int, int] = {1: 1, 0: 1}


def lcm_upto(m: int) -> int:
    if m in _lcm_cache:
        return _lcm_cache[m]
    v = math.lcm(*range(1, m + 1)) if m > 1 else 1
    _lcm_cache[m] = v
    return v


# ---------------------------------------------------------------- kernel
def kernel_coeffs(n: int, s: int) -> dict[tuple[int, int], int]:
    """Exact integer coeffs of (x-y)^{2s} [x(1-x)y(1-y)]^n."""
    c: dict[tuple[int, int], int] = defaultdict(int)
    A2s = 2 * s
    for a in range(A2s + 1):
        ca = math.comb(A2s, a) * (1 if (A2s - a) % 2 == 0 else -1)
        for i in range(n + 1):
            ci = math.comb(n, i) * (1 if i % 2 == 0 else -1)
            for j in range(n + 1):
                cj = math.comb(n, j) * (1 if j % 2 == 0 else -1)
                c[(n + i + a, n + j + (A2s - a))] += ca * ci * cj
    return {k: v for k, v in c.items() if v != 0}


_HARM: dict[int, Fraction] = {0: Fraction(0)}


def harm(k: int) -> Fraction:
    if k not in _HARM:
        m = max(_HARM)
        run = _HARM[m]
        for t in range(m + 1, k + 1):
            run += Fraction(1, t)
            _HARM[t] = run
    return _HARM[k]


def routeA(coeffs: dict[tuple[int, int], int]) -> tuple[Fraction, Fraction, dict[int, Fraction]]:
    """Aggregate Sondow k=2 linear form (gc, rp, {k: lc_k})."""
    if sum(coeffs.values()) != 0:
        raise ValueError("P(1,1) must be 0 for convergence")
    gc = sum((v for (a, b), v in coeffs.items() if a == b), Fraction(0))
    rp = Fraction(0)
    lc: dict[int, Fraction] = {}
    for (a, b), c in coeffs.items():
        if c == 0:
            continue
        if a == b:
            rp -= c * harm(a)
        else:
            lo, hi = min(a, b), max(a, b)
            w = Fraction(c, hi - lo)
            for j in range(lo, hi):
                lc[j + 1] = lc.get(j + 1, Fraction(0)) - w
    return gc, rp, {k: v for k, v in lc.items() if v != 0}


def routeB(coeffs: dict[tuple[int, int], int], S: int) -> tuple[int, int, dict[int, int]]:
    """Independent per-monomial integer ledger. Returns (Gc, Rp, {k: Lc_k})."""
    Gc = 0
    Rp = 0
    Lc: dict[int, int] = defaultdict(int)
    for (a, b), c in coeffs.items():
        if c == 0:
            continue
        if a == b:
            Gc += c * S
            sH = 0
            for k in range(1, a + 1):
                q, r = divmod(S, k)
                assert r == 0, f"S not divisible by {k}"
                sH += q
            Rp += -c * sH
        else:
            lo, hi = min(a, b), max(a, b)
            q, r = divmod(c * S, hi - lo)
            assert r == 0, f"c*S not divisible by {hi-lo}"
            for j in range(lo, hi):
                Lc[j + 1] -= q
    return Gc, Rp, {k: v for k, v in Lc.items() if v != 0}


def analyse(n: int, s: int) -> dict:
    coeffs = kernel_coeffs(n, s)
    assert sum(coeffs.values()) == 0, f"n={n},s={s}: P(1,1)!=0"
    Bmax = 2 * n + 2 * s
    S = lcm_upto(Bmax)
    # Route A
    gc, rp, lc = routeA(coeffs)
    GcA, RpA = S * gc, S * rp
    assert GcA.denominator == 1 and RpA.denominator == 1, f"n={n},s={s}: S does not clear"
    LcA = {}
    for k, v in lc.items():
        Sv = S * v
        assert Sv.denominator == 1, f"n={n},s={s}: S does not clear lc[{k}]"
        LcA[k] = Sv.numerator
    # Route B (independent ledger)
    GcB, RpB, LcB = routeB(coeffs, S)
    assert GcB == GcA.numerator and RpB == RpA.numerator and LcB == LcA, (
        f"n={n},s={s}: Routes A/B disagree"
    )
    Gc, Rp = GcA.numerator, RpA.numerator
    # polynomial content (Phi^pred basis: expect 1 by Gauss lemma)
    content = 0
    for v in coeffs.values():
        content = math.gcd(content, v)
    # full-vector gcd (Apery extra-gcd candidate)
    g = 0
    g = math.gcd(g, abs(Gc))
    g = math.gcd(g, abs(Rp))
    for v in LcA.values():
        g = math.gcd(g, abs(v))
    # minimal clearing + slack (same logic as wp33)
    D = 1
    for f in [gc, rp, *lc.values()]:
        D = math.lcm(D, f.denominator)
    assert S % D == 0, f"n={n},s={s}: S%D != 0"
    slack = S // D
    assert g % slack == 0, f"n={n},s={s}: slack does not divide g"
    gint = g // slack
    # projection pair (gamma-projection only; obstructed by lc!=0)
    gproj = math.gcd(abs(Gc), abs(Rp))
    lnS = ln_big(S)
    lng, lngint = (ln_big(g) if g > 1 else 0.0), (ln_big(gint) if gint > 1 else 0.0)
    # fixed-point smallness with precision guard
    X = Gc * GAMMA + Rp * ONE + sum((LcA[k] * ln_fx(k) for k in LcA), 0)
    assert X != 0, f"n={n},s={s}: linear form vanishes exactly (unexpected)"
    precision_ok = abs(X).bit_length() > S.bit_length() + 64
    lnI = ln_big(abs(X)) - lnS - PREC * LN2_F
    r = -lnI / lnS
    lnQt = lnS - lng
    r_eff = -lnI / lnQt if lnQt > 0 else float("inf")
    return {
        "n": n,
        "s": s,
        "k": 2,
        "G": "S2",
        "orbit_size": 1,
        "Bmax": Bmax,
        "S_bits": S.bit_length(),
        "poly_content": content,
        "phi_pred": 1,
        "ln_Q": lnS,
        "ln_gcd": lng,
        "ln_gcd_slack": ln_big(slack) if slack > 1 else 0.0,
        "ln_gcd_intrinsic": lngint,
        "ln_Phi": lng,
        "ln_q_tilde": lnQt,
        "rho": lng / lnS,
        "rho_intrinsic": lngint / lnS,
        "rho_proj": (ln_big(gproj) / lnS if gproj > 1 else 0.0),
        "lc_count": len(LcA),
        "log_obstructed": len(LcA) > 0,
        "r": r,
        "r_eff": r_eff,
        "precision_ok": bool(precision_ok),
        "routes_agree": True,
    }


def main() -> int:
    t0 = time.time()
    rows: list[dict] = []
    for s in (0, 1):
        for n in range(1, 31):
            try:
                row = analyse(n, s)
            except AssertionError as exc:
                row = {"n": n, "s": s, "k": 2, "error": str(exc)[:300]}
            rows.append(row)
            r = rows[-1]
            print(
                f"s={s} n={n} rho={r.get('rho', float('nan')):.4f} "
                f"rho_int={r.get('rho_intrinsic', float('nan')):.4f} "
                f"r_eff={r.get('r_eff', float('nan')):.4f} "
                f"content={r.get('poly_content')} {r.get('error', '')}"
            )
    ok1 = [r for r in rows if r.get("s") == 1 and "rho" in r]
    rhos15 = [r["rho"] for r in ok1 if r["n"] >= 15]
    tail = [r["rho"] for r in ok1 if 20 <= r["n"] <= 30]
    rising = (
        sum(1 for i in range(1, len(tail)) if tail[i] > tail[i - 1]) >= 7
        if len(tail) >= 10
        else False
    )
    max15 = max(rhos15) if rhos15 else 0.0
    signal = bool(max15 > 0.20 and rising)
    verdict = (
        "SIGNAL (max rho>=15 > 0.20 with rising trend 20..30; BREAKTHROUGH candidate: escalate to full Track IV-B k=3,4 + RV averaging)"
        if signal
        else "NO-SIGNAL (max rho>=15 <= 0.20 or no rising trend; OBSTRUCTION logged; STOP-LOSS enforced: kill minimal probe, file as No-Go evidence for Paper 3; k=3,4 stay OPEN)"
    )
    out = {
        "tool": "exp_ivb01_sondow_k2",
        "step": "Track IV-B1 minimal probe (k=2, s in {0,1}, G=S2 orbit, n=1..30)",
        "kernel": "vandermonde (x-y)^{2s} [x(1-x)y(1-y)]^n; symmetric-squared antisym-derived diagonal-vanishing factor",
        "vandermonde": True,
        "antisym_derived": True,
        "k": 2,
        "k_coverage": [2],
        "k34_status": "OPEN (blocked: no verified exact Sondow k>=3 linear-form oracle; nothing claimed for k>=3)",
        "G": "S2",
        "prec_bits": PREC,
        "verdict": verdict,
        "gate": {
            "threshold_rho": 0.20,
            "window_trend": [20, 30],
            "rising_needed": ">=7 of 10 steps",
            "max_rho_n_ge_15": max15,
            "rising_trend_20_30": rising,
        },
        "max_rho_n_ge_15": max15,
        "rising_trend_20_30": rising,
        "phi": "full-vector gcd Phi_n = gcd(Gc,Rp,{Lc_k}); see rows ln_Phi",
        "q_tilde": "ln_q_tilde = ln S - ln Phi per row",
        "r_eff": "per-row -ln|I|/ln_q_tilde (linear-form smallness, NOT gamma-irrationality evidence)",
        "not_claimed": "lc != 0 for all rows: gamma-projection obstructed by logs; rho/r diagnostics only; r->0<1 expected for pure-gamma projections; nothing here proves or suggests irrationality of gamma",
        "seconds": round(time.time() - t0, 1),
        "rows": rows,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("wrote", OUT)
    print("verdict:", verdict)
    print("max_rho>=15:", round(max15, 4), "| rising:", rising)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
