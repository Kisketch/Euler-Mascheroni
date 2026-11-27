"""Common utilities for high-precision, exact rational, and saddle-point
computations on Euler-Mascheroni and Gompertz rational approximants.
"""

from __future__ import annotations

import math
import os
from fractions import Fraction
from pathlib import Path
from typing import Callable

import mpmath as mp

ROOT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT_DIR / "results"
FIGURES_DIR = ROOT_DIR / "figures"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def lcm_upto(m: int) -> int:
    """Return d_m = lcm(1, 2, ..., m), with d_0 = 1."""
    if m <= 1:
        return 1
    return math.lcm(*range(1, m + 1))


def vp(n: int, p: int) -> int:
    """Return the p-adic valuation v_p(n) for nonzero integer n."""
    if n == 0:
        raise ValueError("v_p(0) is undefined")
    n = abs(n)
    c = 0
    while n % p == 0:
        n //= p
        c += 1
    return c


def vp_factorial(n: int, p: int) -> int:
    """Legendre's formula for v_p(n!)."""
    s = 0
    q = p
    while q <= n:
        s += n // q
        q *= p
    return s


def small_primes(limit: int) -> list[int]:
    """Return all primes <= limit via sieve."""
    if limit < 2:
        return []
    is_p = [True] * (limit + 1)
    is_p[0] = is_p[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if is_p[i]:
            is_p[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
    return [i for i, flag in enumerate(is_p) if flag]


def harmonic_mp(N: int) -> list[mp.mpf]:
    """Return [H_0, H_1, ..., H_N] at current mp.mp.dps."""
    H = [mp.mpf(0)] * (N + 1)
    for k in range(1, N + 1):
        H[k] = H[k - 1] + mp.mpf(1) / k
    return H


def harmonic_frac(N: int) -> list[Fraction]:
    """Return exact Fractions [H_0, H_1, ..., H_N]."""
    H = [Fraction(0)] * (N + 1)
    for k in range(1, N + 1):
        H[k] = H[k - 1] + Fraction(1, k)
    return H


def ensure_precision(
    evaluator: Callable[[], tuple[mp.mpf, mp.mpf, mp.mpf]],
    initial_dps: int = 120,
    max_dps: int = 2400,
    margin_exp: int = 30,
) -> tuple[mp.mpf, mp.mpf, mp.mpf, int]:
    """Run evaluator() at increasing mp.mp.dps until
    abs(err) > 10**margin_exp * mp.eps * max(abs(F1), abs(F2), mp.mpf(1)).
    Returns (F1, F2, err, used_dps).
    """
    dps = initial_dps
    while dps <= max_dps:
        mp.mp.dps = dps
        F1, F2, err = evaluator()
        scale = max(abs(F1), abs(F2), mp.mpf(1))
        threshold = mp.mpf(10) ** margin_exp * mp.eps * scale
        if abs(err) > threshold:
            return F1, F2, err, dps
        dps = int(dps * 1.8) + 60
    raise RuntimeError(
        f"Precision assertion failed even at dps={max_dps}: "
        f"|err|={mp.nstr(abs(err), 10)}, scale={mp.nstr(scale, 10)}"
    )


def newton_saddle(
    f: Callable[[complex], complex],
    df: Callable[[complex], complex],
    z_init: complex,
    tol: float = 1e-13,
    max_iter: int = 300,
    max_step: float = 0.25,
) -> complex:
    """Damped Newton-Raphson solver for complex saddle equations with residual assertion."""
    z = complex(z_init)
    for _ in range(max_iter):
        val = f(z)
        if abs(val) < tol:
            return z
        deriv = df(z)
        if deriv == 0:
            raise ZeroDivisionError(f"Zero derivative at z={z}")
        step = val / deriv
        if abs(step) > max_step:
            step = max_step * step / abs(step)
        z -= step
    val = f(z)
    if abs(val) >= tol:
        raise RuntimeError(
            f"Newton saddle solver did not converge: |f(z)|={abs(val):.3e} at z={z}"
        )
    return z
