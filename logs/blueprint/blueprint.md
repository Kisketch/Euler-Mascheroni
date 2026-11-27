LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# blueprint.md — v0 (frozen at RUN-000, 2026-11-27)

**Status of this blueprint: PROVISIONAL.** "P1 = the final theorem of Paper One" is ambiguous (ESCALATION-001). This v0 is built for the Orchestrator's recommended reading **P1-A** (Theorem 6 `thm:gompertz_barrier`, the last theorem in `paper/main.tex`, made rigorous). If the Strategist picks another candidate, v1 replaces the target section and keeps the shared library (§4).

All statements below are restatements of `paper/main.tex` or explicitly marked open targets. The Orchestrator has not proved or checked any of them. The first Judge step must review the granularity of §3 before writing queries.

Versioning: Lean or checker failures create `blueprint-v<k>.md` next to this file plus a diff note in the round handoff. This file is never edited after freezing.

---

## 1. Target (P1-A, provisional)

Paper One, Theorem 6 (`thm:gompertz_barrier`), in the precise form to be fixed by the Strategist from the options below. Current draft wording:

> For the dual Type II Gompertz linear forms F_n^{(II|p)}(1) = n!^{−p} ∫_{Re s=−1/2} Γ(s+1) (−s)_n^{p+1}/(s+1)_{n+1} ds/2πi = e^{−1}(F_{n;2}^{(II|p)} δ − F_{n;1}^{(II|p)}):
> (a) n!F₂ ∈ ℤ for all p ≥ 0, n!F₁ ∈ ℤ for p ∈ {0,1}; for p ≥ 2 "the polynomial quotient fails to be divisible by n!^{p−1}, forcing clearing factor n!^p and ln Q ~ p n ln n";
> (b) r^{(II|p)}(n) = (p+3)(1−cos 2π/(p+3)) / (max(1,p) n^{1/(p+3)} ln n) (1+o(1)); with p = ⌊α ln n⌋, r^{(II)} ≍ (ln n)^{−3};
> (c) every Barnes/MOP linear form whose harmonic residues have denominators of size m+k or k! incurs ln Q ≥ (1+o(1)) n ln n unless massive prime-factor cancellation occurs; empirically ln gcd/ln Q ≤ 0.22 for n ≤ 18.

Acceptance options the Strategist must choose between (Orchestrator does not choose):

| Part | Option 1 (literal) | Option 2 (minimal-denominator form) | Option 3 (conditional form) |
|---|---|---|---|
| (a) | natural clearing factor n!^p is needed for the paper's construction | lim inf ln den(F_{n;1}^{(II\|p)}) / (n ln n) ≥ c_p for an explicit c_p > 1 (or infinitely many n) | — |
| (b) | equality unconditional | one-sided bound unconditional + equality under explicit hypotheses A5-II and H-II (analogues of A5, (H)) | equality under explicit hypotheses only |
| (c) | informal remark (not a theorem) | theorem for an explicitly defined class 𝒞 of linear forms | — |

Data flag (inventory, not a judgment): exact minimal denominators of n!·F_{n;1}^{(II|2)} for n = 3..6 are 6, 3, 24, 72 (`paper/main.tex` §6). Whether ln den(F_{n;1}^{(II|p)}) actually grows like p n ln n is **unverified**.

## 2. Definitions required

| ID | Object |
|---|---|
| D1 | F_{n;2}^{(II\|p)} = Σ_{k=0}^n C(n,k) C(n+k,k)^{p+1}/k! |
| D2 | Q_{n,p}(s), R_{n,p}(s): division (−s)_n^{p+1} = Q_{n,p}(s)(s+1)_{n+1} + R_{n,p}(s) in ℤ[s]; Q_{n,p}(s) = Σ_m c_m (s+1)_m; F_{n;1}^{(II\|p)} = n!^{−p} Σ_m c_m |
| D3 | F_n^{(II\|p)}(1): vertical contour integral on Re s = −1/2 |
| D4 | den(x) = minimal positive denominator of x ∈ ℚ; natural clearing factor S_n^{(p)} of the paper |
| D5 | r^{(II\|p)}(n) = −ln\|δ − P/Q\| / ln Q with P = S F₁, Q = S F₂ |
| D6 | Hypotheses A5-II (global steepest descent for the Type II integrand) and H-II (phase non-degeneracy) — to be stated precisely by the Judge, by analogy with Lemma A5 and `lem:phase_lb` |
| D7 | Class 𝒞 of Barnes/MOP linear forms for part (c) — to be defined (needed only for Option 2 of (c)) |

## 3. Intermediate lemmas (granularity proposal)

| Node | Statement | Paper evidence | Lean reachable now? |
|---|---|---|---|
| L6.1 | Residue identity F_n^{(II\|p)}(1) = e^{−1}(F₂δ − F₁) (contour closed left: double poles at s = −1..−n−1 + simple-pole tail) | §6 derivation | no (analysis) |
| L6.2 | n!·F_{n;2}^{(II\|p)} ∈ ℤ for all n ≥ 1, p ≥ 0 | §6 | **yes** (Core, combinatorial) |
| L6.3 | n!^p·F_{n;1}^{(II\|p)} ∈ ℤ for all n, p | §6 ("always holds"; exact checks) | **yes** (Core) |
| L6.4 | n!·F_{n;1}^{(II\|p)} ∈ ℤ for p ∈ {0,1} | p=1: WvA Prop. 3.3 (literature); p=0: ? | p=0 likely yes; p=1 needs proof or literature check |
| L6.5 | Denominator growth for p ≥ 2 (form per Option 1/2 of (a)) | exact data n = 2..7 only | partially (explicit n) |
| L6.6 | Asymptotics of \|F_n^{(II\|p)}(1)\|: upper envelope (needs A5-II?) and equality (needs H-II?) | "evaluating the residue expansion up to n=100 confirms" | no |
| L6.7 | ln F_{n;2}^{(II\|p)} asymptotics (positive sum, discrete Laplace) | implicit | no |
| L6.8 | r^{(II\|p)} formula (one-sided / equality) from L6.5–L6.7 | numerics n=100 (4.77, 4.06, 1.99, 1.30, 0.94 vs 4.5, 4.0, 1.73, 1.0, 0.66) | no |
| L6.9 | Polylog scaling p = ⌊α ln n⌋ ⇒ r ≍ (ln n)^{−3} | numerics n=120 | no |
| L6.10 | Definition of class 𝒞 + natural clearing lower bound ln S ≥ (1+o(1)) n ln n for 𝒞 | §6.1 informal | partially (valuation part) |
| L6.11 | Barrier inequality: r_eff ≤ (decay exponent)/(ln S − ln gcd) for 𝒞 (form TBD) | §6.1 informal + THM-0011 | no |

## 4. Shared library (independent of the P1 choice)

| Node | Registry | Status |
|---|---|---|
| U1 Universal clearing lemma | THM-0001 | NEEDS-LEAN (lean.exe OK; lake gate missing) |
| U2 Valuation lemmas `prime_pow_dvd_binom`, `prime_pow_dvd_fact_lcm` | THM-0001 | NEEDS-LEAN |
| U3 Frac/IsInt/IsNat clearing framework | lean file | NEEDS-LEAN |
| E1 WP3.3 GCD spectrum (empirical support for L6.11) | THM-0011 | negative result, device reproduction pending |
| E2 Lemma A5 / (H) (Type I) | THM-0003/0004 | BLOCKED — analogues A5-II/H-II likely inherit the obstruction |

## 5. Dependency DAG

```
D1 ─┬─> L6.2 ───────────────┐
D2 ─┼─> L6.3 ──> L6.5 ──────┼─────────────┐
    └─> L6.4 (p=0,1)        │             │
U1,U2 ─────> L6.2, L6.3, L6.10            │
D3 ─> L6.1 ─> L6.6 <── D6 (A5-II, H-II)   │
D1 ─> L6.7                                 │
L6.5 + L6.6 + L6.7 ─> L6.8 ─> L6.9         │
D7 ─> L6.10 ─> L6.11 <── E1 (empirical) <──┘
P1-A(a) = L6.2 ∧ L6.3 ∧ L6.4 ∧ L6.5
P1-A(b) = L6.8 ∧ L6.9            (form per Strategist option)
P1-A(c) = L6.10 ∧ L6.11          (or remark, Option 1)
```

## 6. Known risks for this target

- L6.6 probably needs an A5-type global contour statement, which is BLOCKED for Type I (THM-0003). Option 3 for (b) avoids blocking P1 on it.
- L6.5 may be false in the literal Option 1 sense if minimal denominators are much smaller than n!^p (inventory data flag above).
- L6.10–L6.11 are definitional work; risk of a statement that is either trivial or false — granularity error.
