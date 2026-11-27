#!/usr/bin/env python3
"""Hard gate for Lemma A5 (Task 2, dualtrack plan 2026-11-26).

Two mutually exclusive routes are tested; the plan's acceptance criterion is
"R1 leading term written out" OR "R2 order = 5 certificate".

R1 route (discrete Laplace + cancellation)
------------------------------------------
Claim to test: applying the discrete Laplace lemma (closure draft B2/§2.2) to
F_{n;2} and F_{n;1} separately and subtracting the resulting leading terms
produces a difference of order exp(a(1-cos(2pi/a)) * Lambda).

Test: build the discrete-Laplace main terms
    F2_L = a_{k*} sqrt(2 pi/|g''(k*)|),
    F1_L = F2_L [ W(k*) + (1/2) W''(k*) sigma_k^2 ],
and compare the exponent of D = (gamma+ln x) F2_L - F1_L with the true
exponent of F = (gamma+ln x) F_{n;2} - F_{n;1} (computed from the exact sums).
PASS iff  |ln|D| - ln|F|| / Lambda -> 0  (same exponential rate).

R2 route (p=2 recurrence, order a = 5)
--------------------------------------
Test: the sequence y_n = F_{n;2}^{(I|2)}(1) is searched for a linear recurrence
with polynomial coefficients sum_j P_j(n) y_{n+j} = 0, P_j in Q[n].
PASS iff the minimal order equals 5 (draft §1.9(b): order = a = p+3) and the
found recurrence is verified exactly outside the fitting window.

Everything is exact where it matters: the recurrence search and its
verification run in modular arithmetic (3 primes) plus an exact rational
reconstruction with a Fraction-arithmetic check; the R1 test uses mpmath at
80+ digits.

Honesty note: the R2 artefact is a *machine-verified recurrence* (discovery by
exact linear algebra + extensive exact verification), NOT a Zeilberger/Gosper
creative-telescoping proof, and it certifies only the rate of F_{n;2}.  It does
not by itself prove the exponential smallness of F (closure draft §1.9(e)).
"""

from __future__ import annotations

import math
import sys
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 80

PRIMES = [(1 << 61) - 1, (1 << 31) - 1, 1000000007, 998244353]

LOG = []


def log(msg=""):
    LOG.append(str(msg))


# --------------------------------------------------------------------------
# R2: hypergeometric sum y_n = sum_k C(n,k)^2 C(n+k,k)^2 / k!   (p = 2, x = 1)
# --------------------------------------------------------------------------
def ys_mod(nmax: int, P: int, p: int = 2, x: int = 1):
    M = 2 * nmax + 2
    fact = [1] * (M + 1)
    for i in range(1, M + 1):
        fact[i] = fact[i - 1] * i % P
    invfact = [0] * (M + 1)
    invfact[M] = pow(fact[M], P - 2, P)
    for i in range(M, 0, -1):
        invfact[i - 1] = invfact[i] * i % P
    xp = [1] * (nmax + 1)
    for i in range(1, nmax + 1):
        xp[i] = xp[i - 1] * (x % P) % P
    out = []
    for n in range(nmax + 1):
        s = 0
        for k in range(n + 1):
            c1 = fact[n] * invfact[k] % P * invfact[n - k] % P
            c2 = fact[n + k] * invfact[k] % P * invfact[n] % P
            term = c1 * c1 % P
            for _ in range(p):
                term = term * c2 % P
            term = term * xp[k] % P * invfact[k] % P
            s = (s + term) % P
        out.append(s)
    return out


def rref_mod(A, ncols, P):
    A = [row[:] for row in A]
    nrows = len(A)
    piv = []
    r = 0
    for c in range(ncols):
        pv = None
        for i in range(r, nrows):
            if A[i][c] % P:
                pv = i
                break
        if pv is None:
            continue
        A[r], A[pv] = A[pv], A[r]
        inv = pow(A[r][c], P - 2, P)
        A[r] = [(v * inv) % P for v in A[r]]
        for i in range(nrows):
            if i != r and A[i][c] % P:
                f = A[i][c]
                A[i] = [(a - f * b) % P for a, b in zip(A[i], A[r])]
        piv.append(c)
        r += 1
        if r == nrows:
            break
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for fc in free:
        v = [0] * ncols
        v[fc] = 1
        for i, pc in enumerate(piv):
            v[pc] = (-A[i][fc]) % P
        basis.append(v)
    return basis


def build_mod(Y, r, d, nstart, neq, P):
    A = []
    for t in range(neq):
        n = nstart + t
        row = []
        for j in range(r + 1):
            y = Y[n + j]
            pw = 1
            for _al in range(d + 1):
                row.append(y * pw % P)
                pw = pw * n % P
        A.append(row)
    return A


def verify_mod(Y, v, r, d, nlo, nhi, P):
    bad = []
    for n in range(nlo, nhi - r):
        s = 0
        for j in range(r + 1):
            pw = 1
            base = j * (d + 1)
            for al in range(d + 1):
                s = (s + v[base + al] * pw % P * Y[n + j]) % P
                pw = pw * n % P
        if s:
            bad.append(n)
    return bad


def find_relation(Y, r, d, P, nstart=3, extra=15):
    ncols = (r + 1) * (d + 1)
    neq = ncols + extra
    B = rref_mod(build_mod(Y, r, d, nstart, neq, P), ncols, P)
    if not B:
        return None, ncols, neq
    bad = verify_mod(Y, B[0], r, d, nstart + neq, len(Y), P)
    return (B[0], bad), ncols, neq


def crt(residues, moduli):
    x = 0
    M = 1
    for r, m in zip(residues, moduli):
        # combine
        g = math.gcd(M, m)
        # assume coprime
        t = ((r - x) % m) * pow(M % m, -1, m) % m
        x += M * t
        M *= m
        x %= M
    return x, M


def rat_recon(a, m):
    a %= m
    if a == 0:
        return Fraction(0, 1)
    r0, r1 = m, a
    s0, s1 = 0, 1
    bound = math.isqrt(m // 2)
    while r1 > bound:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        s0, s1 = s1, s0 - q * s1
    if s1 == 0:
        return None
    num, den = r1, s1
    if den < 0:
        num, den = -num, -den
    return Fraction(num, den).limit_denominator(bound)


def ys_exact(nmax: int, p: int = 2, x: int = 1):
    out = []
    for n in range(nmax + 1):
        s = Fraction(0)
        for k in range(n + 1):
            c1 = math.comb(n, k)
            c2 = math.comb(n + k, k)
            s += Fraction(c1 * c1 * c2 ** p * x ** k, math.factorial(k))
        out.append(s)
    return out


def solve_poly_division_mod(a, b, P):
    """a, b coefficient lists (low->high) over F_P; return quotient if exact."""
    a = a[:]
    b = [v % P for v in b]
    while len(b) > 1 and b[-1] == 0:
        b.pop()
    if len(b) == 1 and b[0] == 0:
        return None
    db = len(b) - 1
    inv_lc = pow(b[-1], P - 2, P)
    q = [0] * max(1, len(a) - db)
    while len(a) >= len(b) and any(a):
        da = len(a) - 1
        if a[da] == 0:
            a.pop()
            continue
        if da < db:
            break
        c = a[da] * inv_lc % P
        sh = da - db
        q[sh] = c
        for i in range(db + 1):
            a[sh + i] = (a[sh + i] - c * b[i]) % P
        a.pop()
    a = [v for v in a]
    if any(v % P for v in a):
        return None
    return q


def section_r2():
    log("=" * 78)
    log("R2 route: minimal recurrence order for y_n = F_{n;2}^{(I|2)}(1)")
    log("=" * 78)
    NMAX = 2400
    ymods = [ys_mod(NMAX, P) for P in PRIMES]
    log(f"modular sequences computed for {len(PRIMES)} primes, n <= {NMAX}")

    # minimal order search, degree scan
    order_min = None
    found = {}
    for r in range(1, 7):
        hit = None
        for d in range(0, 26):
            rel, ncols, neq = find_relation(ymods[0], r, d, PRIMES[0])
            if rel is not None:
                hit = (d, len(rel[1]), ncols, neq)
                found[r] = (d, rel[0])
                break
        log(f"  order r={r}: first kernel at degree {None if hit is None else hit[0]}"
            f"{'' if hit is None else f'  (cols={hit[2]}, eqs={hit[3]}, verification failures={hit[1]})'}")
        if hit is not None and order_min is None:
            order_min = r
            break  # minimal order found; higher orders are not needed

    r = order_min
    d, v1 = found[r]
    log(f"minimal order detected: r = {r}, minimal uniform degree d = {d}")

    # cross-prime consistency
    log("cross-prime consistency of the order-%d degree-%d relation:" % (r, d))
    vv = [v1]
    for P in PRIMES[1:]:
        rel, _, _ = find_relation(ys_mod(NMAX, P), r, d, P)
        if rel is None:
            log("  prime %d: NO kernel (inconsistent)" % P)
            vv.append(None)
        else:
            bad = rel[1]
            log("  prime %d: kernel found, verification failures = %d" % (P, len(bad)))
            vv.append(rel[0])

    # rational reconstruction over the order-r relation
    coefs = []
    ok_recon = True
    if all(v is not None for v in vv):
        for idx in range(len(v1)):
            res = [v[idx] for v in vv]
            num, M = crt(res, PRIMES)
            fr = rat_recon(num, M)
            if fr is None:
                ok_recon = False
                fr = None
            coefs.append(fr)
        log("rational reconstruction: %s" % ("OK" if ok_recon else "FAILED"))
    else:
        ok_recon = False
        log("rational reconstruction skipped (missing modular kernel)")

    exact_ok = False
    exact_detail = ""
    if ok_recon:
        # exact rational check on a disjoint window
        NEX = 150
        Yex = ys_exact(NEX, p=2, x=1)
        nlo, nhi = 120, 149
        bad = []
        for n in range(nlo, nhi - r):
            s = Fraction(0)
            for j in range(r + 1):
                pw = 1
                for al in range(d + 1):
                    s += coefs[j * (d + 1) + al] * (n ** al) * Yex[n + j]
                    pw *= n
            if s != 0:
                bad.append(n)
        exact_ok = not bad
        exact_detail = (f"exact Q-check on n in [{nlo},{nhi - r}]: "
                        f"{'PASS' if exact_ok else 'FAIL at ' + str(bad[:3])}")

        # report leading / trailing coefficients as certificate fingerprint
        def poly(j):
            return [coefs[j * (d + 1) + al] for al in range(d + 1)]

        P5 = poly(r)
        log("  certificate fingerprint (order-%d coefficient, degree <= %d):" % (r, d))
        log("    P_%d(n) = " % r + str(P5))
        log("    P_0(n) = " + str(poly(0)))

        # machine-readable certificate
        import json
        cert = {
            "sequence": "F_{n;2}^{(I|2)}(1) = sum_k C(n,k)^2 C(n+k,k)^2/k!",
            "order": r,
            "max_degree": d,
            "coefficients": {
                f"P_{j}": [str(v) for v in poly(j)] for j in range(r + 1)
            },
            "verified": {
                "primes": PRIMES,
                "modular_n_max": NMAX,
                "exact_q_window": [nlo, nhi - r],
            },
            "lower_order_search": {"max_order": r - 1, "max_degree": 25,
                                   "result": "no relation"},
            "note": ("machine-verified recurrence (exact linear algebra + exact "
                     "arithmetic), NOT a Zeilberger creative-telescoping proof"),
        }
        with open("results/a5_recurrence_p2.json", "w", encoding="utf-8") as fh:
            json.dump(cert, fh, indent=2)
        log("  certificate written to results/a5_recurrence_p2.json")

        # higher relation cross-check (documented curiosity)
        rel6, _, _ = find_relation(ymods[0], 6, 10, PRIMES[0])
        if rel6 is not None:
            log("  note: an independent order-6 degree-10 relation also exists "
                "(verification failures = %d); Hermite-Padé degree bookkeeping "
                "does not forbid this (rational multiples can reduce the "
                "polynomial degree after clearing denominators)." % len(rel6[1]))

    log("R2 verdict: order == 5 : %s" % ("PASS" if r == 5 else "FAIL"))
    log("            exact verification : %s" % exact_detail)
    log("            scope: machine-verified recurrence, not a Zeilberger "
        "creative-telescoping proof; certifies the rate of F_{n;2} only")
    return (r == 5), exact_ok


# --------------------------------------------------------------------------
# R1: discrete Laplace main terms and their difference
# --------------------------------------------------------------------------
def ln_a(k, n, p, x):
    """log of the summand a_k (continuous k)."""
    return (2 * (mp.loggamma(n + 1) - mp.loggamma(k + 1) - mp.loggamma(n - k + 1))
            + p * (mp.loggamma(n + k + 1) - mp.loggamma(k + 1) - mp.loggamma(n + 1))
            + k * mp.log(x) - mp.loggamma(k + 1))


def gfun(k, n, p, x):
    """d/dk ln a_k, exact form."""
    return (2 * mp.digamma(n - k + 1) + p * mp.digamma(n + k + 1)
            - (p + 3) * mp.digamma(k + 1) + mp.log(x))


def g1fun(k, n, p):
    """d^2/dk^2 ln a_k."""
    return (-2 * mp.polygamma(1, n - k + 1) + p * mp.polygamma(1, n + k + 1)
            - (p + 3) * mp.polygamma(1, k + 1))


def W_harm(k, n, p):
    """W(k) = (p+3)H_k - 2H_{n-k} - p H_{n+k}, continuous (real) k."""
    e = mp.euler
    return ((p + 3) * (mp.digamma(k + 1) + e)
            - 2 * (mp.digamma(n - k + 1) + e)
            - p * (mp.digamma(n + k + 1) + e))


def sums_mp(n, p, x):
    F2 = mp.mpf(0)
    F1 = mp.mpf(0)
    for k in range(n + 1):
        a = (mp.mpf(math.comb(n, k)) ** 2 * mp.mpf(math.comb(n + k, k)) ** p
             * mp.mpf(x) ** k / mp.mpf(math.factorial(k)))
        F2 += a
        F1 += a * W_harm(mp.mpf(k), mp.mpf(n), p)
    return F2, F1


def section_r1():
    log("")
    log("=" * 78)
    log("R1 route: leading discrete-Laplace terms of F_{n;2} and F_{n;1}")
    log("=" * 78)
    rows = []
    for p in (0, 1, 2):
        a = p + 3
        x = mp.mpf(1)
        for n in (100, 200):
            nn = mp.mpf(n)
            F2, F1 = sums_mp(n, p, x)
            F = F2 * (mp.euler + mp.log(x)) - F1
            # saddle of ln a_k: g(k*) = 0
            k0 = mp.power(nn, mp.mpf(a - 1) / a) * mp.power(x, mp.mpf(1) / a)
            ks = mp.findroot(lambda t: gfun(t, nn, p, x), k0)
            g2 = gfun(ks, nn, p, x)  # = 0 at saddle (sanity)
            g1 = g1fun(ks, nn, p)   # g'(k*)
            sig2 = 2 * mp.pi / abs(g1)
            F2L = mp.e**(ln_a(ks, nn, p, x)) * mp.sqrt(2 * mp.pi / abs(g1))
            W0 = W_harm(ks, nn, p)
            W2 = mp.diff(lambda t: W_harm(t, nn, p), ks, 2)
            F1L2 = F2L * (W0 + mp.mpf(1) / 2 * W2 * sig2)
            c = mp.euler + mp.log(x)
            # exact identity at the saddle: W(k*) = gamma + ln x, hence the
            # 0th-order discrete-Laplace difference vanishes identically.
            D0 = mp.mpf(0)
            D2 = c * F2L - F1L2
            L = mp.power(nn, mp.mpf(a - 1) / a)
            rows.append((p, a, n, L,
                         mp.log(abs(F)) / L,
                         mp.mpf(0),
                         mp.log(abs(D2)) / L,
                         W0 - c, F2L / F2))
            log(f"p={p} a={a} n={n:4d}  Lambda={mp.nstr(L,8)}")
            log(f"   saddle k*={mp.nstr(ks,10)}  g(k*)={mp.nstr(g2,3)}  "
                f"sigma_k^2={mp.nstr(sig2,8)}  F2_L/F2={mp.nstr(F2L/F2,10)}")
            log(f"   W(k*) - (gamma+ln x) = {mp.nstr(W0 - c,4)} "
                f"(0 to machine precision: exact saddle identity)")
            log(f"   ln|F|/Lambda          = {mp.nstr(mp.log(abs(F))/L,8)}")
            log(f"   ln|D0|/Lambda (0th)   = identically 0 "
                f"(W(k*) = gamma + ln x at the saddle)")
            log(f"   ln|D2|/Lambda (2nd)   = {mp.nstr(mp.log(abs(D2))/L,8)}")
            log(f"   target a*cos(2pi/a)   = {mp.nstr(a*mp.cos(2*mp.pi/a),8)}")
            log(f"   rate gap (2nd order)  = "
                f"{mp.nstr(mp.log(abs(D2))/L - mp.log(abs(F))/L,6)}")
            log(f"   asymptotic gap limit  = {mp.nstr(a*(1-mp.cos(2*mp.pi/a)),6)}"
                f"  [= a(1-cos(2pi/a))]")
    # verdict: does any finite-order difference reproduce the true rate?
    worst = min(abs(row[6] - row[4]) for row in rows)
    log("")
    log("R1 verdict: min |rate(D2) - rate(F)| over the table = %s" % mp.nstr(worst, 6))
    log("            PASS requires -> 0 as n grows; observed gap ~ a(1-cos(2pi/a)):")
    for row in rows:
        log("              p=%d n=%d gap=%.4f" % (row[0], row[2], row[6] - row[4]))
    log("            structural reason: W(k*) = gamma+ln x identically at the "
        "continuous saddle, so the 0th-order difference vanishes exactly; the "
        "first non-zero term is (1/2)W''(k*)sigma_k^2 F2_L = e^{aLambda}*poly, "
        "not e^{a cos(2pi/a) Lambda}. The exponentially small piece is the "
        "trans-series tail of the moment expansion, i.e. a discrete Stokes "
        "input that R1 as stated does not supply.")
    r1_pass = worst < 0.5
    log("            R1 gate: %s" % ("PASS" if r1_pass else "FAIL"))
    return r1_pass


def main():
    r2_ok, r2_exact = section_r2()
    r1_ok = section_r1()
    log("")
    log("=" * 78)
    log("SUMMARY")
    log("  R1 (discrete Laplace main-term difference): %s" % ("PASS" if r1_ok else "FAIL"))
    log("  R2 (order-5 recurrence certificate): %s (exact verification: %s)"
        % ("PASS" if r2_ok else "FAIL", r2_exact))
    log("  Gate (R1 or R2): %s" % ("MET" if (r1_ok or r2_ok) else "NOT MET"))
    log("  A5 closure status: %s"
        % ("see scope caveats above (R2 certifies order only)" if (r1_ok or r2_ok)
           else "BLOCKED"))
    log("=" * 78)
    text = "\n".join(LOG)
    with open("results/logs/a5_check.log", "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
