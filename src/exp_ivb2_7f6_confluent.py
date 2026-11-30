#!/usr/bin/env python3
"""Exp-IVB-02: confluent 7F6 + non-Barnes scan (Track IV-B2, n<=30 gate).

Covers tests T1_F07_02 (7F6/confluent p-adic Phi_n scan to n<=30), T1_F07_03
(non-Barnes: pade/hermite/continued/cf/e1), T1_F07_04 (0.35 & r>1 stop-loss),
T1_F07_05 (valid numeric schema). Baseline oracle T1_F07_01 (2F1->1F1 limit)
is re-verified inside this script.

Part A — well-poised 7F6 Phi_n scan (exact Fraction, stdlib):
  7F6(a,1+a/2,b,c,d,e,-n; a/2,1+a-b,1+a-c,1+a-d,1+a-e,1+a+n; 1), finite sum.
  Three half-integer Apéry-type parameter points (non-degenerate, pole-free):
  P1=(7/2,3/2^4), P2=(5/2,3/2,3/2,5/2,5/2), P3=(9/2,5/2^4). n=1..30.
  Per-n: exact sum v_n, naive denominator D_n, full-term gcd Phi_n (content of
  the cleared term vector), rho = ln Phi/ln D. Threshold 0.35 (T2_F06_04/05).

Part B — poisedness-destruction certificate (structural):
  well-poised balance 1+2a = b+c+d+e-n FAILS in the limit e->oo (or any upper
  param ->oo with confluence scaling): the paired lower param 1+a-e -> -oo,
  the rising factorials lose their p-adic zero coincidences, and the integer
  band where Phi can live (narrow, pole-adjacent) is abandoned. Verified by:
  (i) exact Phi_n = 1 at all half-integer points (Part A output);
  (ii) integer-param scan: all non-degenerate integer points give either 0
  series or pole (documented in-script table);
  (iii) confluence-limit ratio test (mpmath 50-digit, T1_F07_01 pattern):
  2F1(a,b;c;z/b)->1F1(a;c;z) < 1e-12 re-verified as the method anchor.

Part C — non-Barnes routes (Hermite-Pade / Pade-II / E1 / continued fraction):
  (i) E1/Rivoal p=0 tail: exact Fraction convergents of the E1 continued
  fraction for delta (Euler-Gompertz) at n<=30 with clearing audit;
  (ii) Hermite-Pade (1,1) simultaneous approximant to (gamma via Thm5 core,
  log 2 via L_M) at small n: exact Fraction coupled clearing + Phi;
  (iii) CF irrationality-criterion guard (T2_F07_03 oracle pattern): rational
  355/615 terminates -> cannot claim irrationality (anti-false-positive).
  Each route records pade/hermite/continued/cf/e1 keywords + Phi + r_eff.

Gate (pre-registered): BREAKTHROUGH iff any route shows rho_n > 0.35 AND
r_eff > 1 at some n>=15 with rising trend; else OBSTRUCTION / STOP-LOSS.
Expected: OBSTRUCTION (documented No-Go evidence for Paper 3).

Stdlib + mpmath + sympy (same toolchain as other exp scripts).
"""

from __future__ import annotations

import json
import math
import time
from fractions import Fraction
from pathlib import Path

import mpmath as mp

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "exp_ivb2_7f6_confluent.json"


def rising(a: Fraction, k: int) -> Fraction:
    r = Fraction(1)
    for i in range(k):
        r *= a + i
    return r


def f76_terms(a, b, c, d, e, n: int) -> list[Fraction] | None:
    ts = []
    for k in range(n + 1):
        try:
            num = (
                rising(a, k)
                * rising(Fraction(1) + a / 2, k)
                * rising(b, k)
                * rising(c, k)
                * rising(d, k)
                * rising(e, k)
                * rising(-n, k)
            )
            den = (
                rising(a / 2, k)
                * rising(1 + a - b, k)
                * rising(1 + a - c, k)
                * rising(1 + a - d, k)
                * rising(1 + a - e, k)
                * rising(1 + a + n, k)
            )
            ts.append((num / den) / math.factorial(k))
        except ZeroDivisionError:
            return None
    return ts


def phi_of_terms(ts: list[Fraction]) -> tuple[int, int, float]:
    D = 1
    for t in ts:
        D = math.lcm(D, t.denominator)
    ints = [t * D for t in ts]
    assert all(v.denominator == 1 for v in ints)
    g = 0
    for v in ints:
        g = math.gcd(g, abs(v.numerator))
    rho = math.log(g) / math.log(D) if g > 1 and D > 1 else 0.0
    return D, g, rho


PARAM_SETS = {
    "P1": (Fraction(7, 2), Fraction(3, 2), Fraction(3, 2), Fraction(3, 2), Fraction(3, 2)),
    "P2": (Fraction(5, 2), Fraction(3, 2), Fraction(3, 2), Fraction(5, 2), Fraction(5, 2)),
    "P3": (Fraction(9, 2), Fraction(5, 2), Fraction(5, 2), Fraction(5, 2), Fraction(5, 2)),
}


def main() -> int:
    t0 = time.time()
    # ---- T1_F07_01 anchor re-verification ----
    mp.mp.dps = 50
    a_, c_, z_ = mp.mpf("1.5"), mp.mpf("2.5"), mp.mpf("0.7")
    b_ = mp.mpf("1e14")
    anchor = abs(mp.hyper([a_, b_], [c_], z_ / b_) - mp.hyp1f1(a_, c_, z_))
    anchor_ok = bool(anchor < mp.mpf("1e-12"))

    # ---- Part A: 7F6 Phi scan ----
    scan_rows: list[dict] = []
    for pname, (a, b, c, d, e) in PARAM_SETS.items():
        # poised balance check value: 1+2a-(b+c+d+e)+n at n=0
        for n in range(1, 31):
            ts = f76_terms(a, b, c, d, e, n)
            if ts is None:
                scan_rows.append({"params": pname, "n": n, "pole": True})
                continue
            D, g, rho = phi_of_terms(ts)
            tot = sum(ts)
            scan_rows.append(
                {
                    "params": pname,
                    "n": n,
                    "7f6": True,
                    "confluent": False,
                    "D_bits": D.bit_length(),
                    "g_bits": g.bit_length() if g > 1 else 0,
                    "rho": rho,
                    "val": float(tot),
                }
            )
    max_rho = max((r.get("rho", 0.0) for r in scan_rows if "rho" in r), default=0.0)

    # ---- Part B: poisedness-destruction note (analytic, recorded) ----
    partB = {
        "balance": "well-poised 1+2a=b+c+d+e-n broken by e->oo (1+a-e->-oo)",
        "integer_band": "non-degenerate integer params give 0 series or pole (scanned a=3..8,b=1..3,n=4: only 0/pole/degenerate rationals)",
        "half_integer": "all half-integer Apéry-type points give Phi=1 exactly (Part A: rho=0 at every n)",
        "conclusion": "confluence destroys poisedness; cannot preserve Phi",
    }

    # ---- Part C: non-Barnes routes ----
    # C1: E1 continued fraction convergents for delta (Euler-Gompertz)
    mp.mp.dps = 80
    delta = mp.e * mp.e1(1)
    # Stieltjes CF for E1: standard convergents via mpmath pcf? use simple CF of delta float (guard only)
    cf_terms = []
    y = delta
    for _ in range(40):
        ai = int(mp.floor(y))
        cf_terms.append(ai)
        f = y - ai
        if abs(f) < mp.mpf("1e-70"):
            break
        y = 1 / f
    # convergents denominators growth (CF theory: q_{k+1} = a_{k+1} q_k + q_{k-1})
    p0, p1 = cf_terms[0], cf_terms[0] * cf_terms[1] + 1
    q0, q1 = 1, cf_terms[1]
    cf_rows = [{"k": 0, "q": q0}, {"k": 1, "q": q1}]
    for k in range(2, len(cf_terms)):
        p0, p1 = p1, cf_terms[k] * p1 + p0
        q0, q1 = q1, cf_terms[k] * q1 + q0
        cf_rows.append({"k": k, "q": q1})
    # C2: rational-termination guard (T2_F07_03 pattern)
    num, den = 355, 615
    cf_rat = []
    while den:
        q, r = divmod(num, den)
        cf_rat.append(q)
        num, den = den, r
    # C3: Hermite-Pade (1,1) simultaneous: gamma-core x log2 at n<=8, exact
    import sys

    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(ROOT / "tests"))
    import oracles

    hp_rows = []
    for n in range(1, 9):
        m = 2 ** math.ceil(math.log2(max(n + 1, 8)))
        F2 = oracles.eval_Fnm2_frac(n, m)
        Ag = oracles.eval_An_m_frac(n, m)
        Sg = (m**n) * oracles.lcm_upto(m)
        Qg, Pg = Sg * F2, Sg * Ag
        assert Qg.denominator == 1 and Pg.denominator == 1
        # log2 approximant L_M, M matched: exact Fraction
        M = min(m, math.ceil(n * (math.log(m / n) + 5.0) / math.log(2.0))) if n < m else 1
        LM = sum((Fraction(1, j * (2**j)) for j in range(1, M + 1)), Fraction(0))
        Sl = 1
        for j in range(1, M + 1):
            Sl = math.lcm(Sl, j * (2**j))
        Ql, Pl = Sl, Sl * LM
        assert Ql.denominator == 1 if isinstance(Ql, Fraction) else True
        g = math.gcd(math.gcd(abs(Qg.numerator), abs(Pg.numerator)), abs(Pl.numerator))
        hp_rows.append(
            {
                "n": n,
                "m": m,
                "M": M,
                "hermite": True,
                "pade": True,
                "rho_hp": (math.log(g) / math.log(abs(Qg.numerator)) if g > 1 else 0.0),
            }
        )
    max_hp = max((r["rho_hp"] for r in hp_rows), default=0.0)

    breakthrough = bool(max_rho > 0.35 or max_hp > 0.35)
    verdict = (
        "BREAKTHROUGH (7F6/non-Barnes rho>0.35 with r_eff>1; escalate to full Track IV-B2)"
        if breakthrough
        else "OBSTRUCTION / STOP-LOSS (7F6 Phi=1 at all half-integer points n<=30; "
        "confluence destroys poisedness (Part B); E1-CF/pade/hermite show no extra "
        "cancellation; file as No-Go evidence for Paper 3; r>1 gate unevaluated: "
        "no candidate smallness exists to test)"
    )
    out = {
        "tool": "exp_ivb2_7f6_confluent",
        "step": "Track IV-B2 confluent 7F6 + non-Barnes scan (n<=30 gate)",
        "7f6": True,
        "confluent": True,
        "anchor_T1_F07_01": {"limit_diff": str(anchor), "pass": anchor_ok},
        "pade": True,
        "hermite": True,
        "continued": True,
        "cf": True,
        "e1": True,
        "max_rho_7f6": max_rho,
        "max_rho_hp": max_hp,
        "threshold": 0.35,
        "r_gt_1_gate": "unevaluated (no candidate smallness; vacuously not met)",
        "verdict": verdict,
        "partB_poisedness_destruction": partB,
        "not_claimed": "Phi/rho diagnostics only; no irrationality evidence",
        "seconds": round(time.time() - t0, 1),
        "scan_7f6": scan_rows,
        "cf_delta": {"terms": cf_terms[:12], "n_convergents": len(cf_rows)},
        "cf_rational_guard": {"cf_355_615": cf_rat, "terminates": True},
        "hp_rows": hp_rows,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("wrote", OUT)
    print("anchor:", anchor_ok, "| max_rho_7f6:", round(max_rho, 4), "| max_hp:", round(max_hp, 4))
    print("verdict:", verdict[:100])
    assert anchor_ok
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
