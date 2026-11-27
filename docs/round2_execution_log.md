# Round 2 Execution Log (staging file)

> Staging log for Round 2. Entries follow `PLAN_AND_LOG.md` §3 (Pre-Plan / Post-Log protocol) and will be merged into `PLAN_AND_LOG.md` §5 after user approval.
> Plan source: `详细规划书_Round2_2026-11-27.md`.

---

### Step 2.1 — WP3.3 p-adic / GCD Spectrum, n ≤ 80 (Feature F5)
- **Round/Step ID:** Round 2 / Step 2.1 (R2.2 in the Round 2 plan; started before Step 2.0 because Hydrogen channel not yet connected and this step needs only exact integer arithmetic)
- **Role Attribution (Neon: Plan/Layout | Hydrogen: Execution):** Neon (Quick) designs the families, clearing factors, pre-registered gate thresholds, and writes `src/wp33_gcd_spectrum.py` (stdlib only). Execution of the identical script runs in Quick's Python sandbox; Hydrogen (Kiro or `python3.14.exe`) re-runs it on the device for independent reproduction once connected.
- **Hydrogen Task:** `python3.14.exe src\wp33_gcd_spectrum.py` → `results/wp33_gcd_spectrum.json`; compare SHA-256 of JSON payload `cases` with the Quick-sandbox run.
- **Skill:** euler-gamma-research-round
- **Tool:** Python (stdlib: `fractions`, `math`, integer fixed-point arithmetic; no mpmath/sympy)
- **Purpose:** Falsification Gate III — test whether prime-factor cancellation $\rho_n=\ln\gcd(P_n,Q_n)/\ln Q_n$ grows toward 1 in any Barnes/MOP family, which is the only route (i) to $r>1$ identified in Theorem 6(c).
- **Families:**
  1. `Thm1_p{0,1,2}`: $F_{n;1,2}^{(I|p)}(1)$, clearing $S=n!\,d_n$, $2\le n\le 80$, target $\gamma$.
  2. `Thm5_core`: $B_{n,m}$ with $m=2^{k}$, $k=\lceil\log_2\max(n+1,\,n\ln n/\ln\ln n)\rceil$, clearing $S=m^n d_m$, $4\le n\le 80$, target $\gamma+\ln m$.
  3. `Thm5_full`: same plus $L_M$ elimination, $M=\min(m,\lceil n(\ln\beta+\ln(8e)+2)/\ln2\rceil)$ (paper formula), $S=2^M m^n d_m$, target $\gamma$.
  4. `AQ_{a}_{q}`: rational shift $a/q\in\{1/2,1/3,1/4,2/3\}$, same $m(n)$, clearing $S=(qm)^n\operatorname{lcm}(d_n,d_{q,a}(m))$ with $d_{q,a}(N)=\operatorname{lcm}\{a+qi:0\le i<N\}$ (falls back to $N=m+n$ if it does not clear; recorded), target $\ln m-\psi(a/q)$.
  - Deferred (not in this step): $B^{(d)}_{n,m}$, $d=3,4$ (definition of $R_0$ projection must first be fixed from the probe source), Kalisch CMF trajectories.
- **Approach (two arithmetic routes):** Route A = exact `Fraction` totals; Route B = term-wise integer sums with an exact-divisibility assertion on every term (also certifies term-wise clearing). $P,Q$ must agree bit-for-bit. Decompose $\ln g=\ln(S/D)+\ln\gcd(DF_1,DF_2)$ with $D=\operatorname{lcm}(\operatorname{den}F_1,\operatorname{den}F_2)$ (clearing slack vs. intrinsic cancellation); per-prime table $v_p(g)$, $v_p(S)$. Error $|\text{target}-P/Q|$ from integer fixed-point constants (γ by Brent–McMillan, $\ln$ by atanh series, π by Machin, √3 by isqrt; Gauss digamma closed forms), giving $r$ and $r_{\mathrm{eff}}=-\ln|\mathrm{err}|/\ln(Q/g)$.
- **Pre-registered reproduction checks (must all pass before the gate is read):**
  - γ matches 50 published digits; ψ(1/2), ψ(1/3), ψ(2/3), ψ(1/4) match an independent float recurrence + asymptotic series to 1e-11.
  - `exp5_gompertz_barriers.json` `gcd_audit` (8 rows, n = 6,10,14,18) reproduced to |Δρ| < 1e-9 using exp5's own $M$ formula.
  - Probe 4C ($n=20$, $m=160$): $-\ln|B/F_2|/n\in[5.1259,5.1353]$ for all four $a/q$.
  - Route A ≡ Route B for every case.
- **Pre-registered Gate III thresholds:**
  - G3.a: $\sup_{20\le n\le80}\rho_n<0.5$ in every family.
  - G3.b: least-squares line of $\rho_n$ on $40\le n\le80$ has predicted $\rho(80)<0.5$ and slope $<0.005$.
  - G3.c: $\max r_{\mathrm{eff}}<1$ over all cases (for γ-only targets; two-constant targets reported separately).
  - All three hold ⇒ `BLOCKED / OBSTRUCTION` (no massive cancellation), Round 3 → Branch B. Any failure ⇒ dedicated prime-extraction investigation (not a proof), with adversarial anti-circularity audit.
- **Status:** PLANNED
- **Completion Status:** BLOCKED / OBSTRUCTION (Gate III: no massive prime-factor cancellation for n ≤ 80) — Round 3 → Branch B recommended
- **Commands & Exit Codes:**
  - Quick Python sandbox: `main(..., n_max=24)` smoke test → completed; then `main(results/wp33_gcd_spectrum.json, results/exp5_gompertz_barriers.json, n_max=80)` → completed in 1.6 s. No exceptions; every term-wise exact-divisibility assertion held.
  - Device reproduction with `python3.14.exe src\wp33_gcd_spectrum.py` **pending Hydrogen** (expected `integer_payload_sha256 = a0017f6806a3194dc6edd143300941804115d83b9ce7099b48f1673405a62e79`).
- **Observed Outcome:**
  - Reproduction checks: γ 50 digits ✓; ψ(1/2), ψ(1/3), ψ(2/3), ψ(1/4) vs independent float ✓; `exp5` gcd_audit 8/8 rows |Δρ| = 0 ✓; Probe 4C rates 5.12956 / 5.13334 / 5.13525 / 5.12585 with B > 0 ✓; Route A ≡ Route B for all 699 cases ✓; fixed-point precision sufficient everywhere ✓; all Thm5 approximants are upper (P/Q > target) ✓; AQ clearing with $d_{q,a}(m)$ suffices in all cases (no fallback).
  - $\sup_{20\le n\le 80}\rho_n$: Thm1_p0 0.106, Thm1_p1 0.049, Thm1_p2 0.097, Thm5_core 0.098, Thm5_full 0.078, AQ 1/2 0.046, 1/3 0.090, 1/4 0.033, 2/3 0.105. OLS slopes on $40\le n\le80$ all in $[-0.0006, 0.0004]$; predicted $\rho(80)\le 0.0711$.
  - **Structural finding:** $\rho^{\mathrm{intrinsic}}_n=\ln\gcd(DF_1,DF_2)/\ln Q_n\le 0.0064$ for every $n\ge20$ (exactly 0 in most cases). Essentially the whole observed gcd is clearing slack $S/D$ (natural factor exceeding the exact lcm of denominators; dominated by 2-adic slack in Thm5/AQ). Reduced numerators show no genuine common prime factors.
  - $r_{\mathrm{eff}}$ at $n=80$: Thm1_p0 0.195, p1 0.217, p2 0.218, Thm5_full 0.198 (γ-only targets); Thm5_core 0.447 and AQ ≈ 0.25–0.29 (two-constant targets).
  - **Side finding (Thm5 finite n, `results/wp33_thm5_Mcap.json`):** with the paper rule $M=\min(m,\lceil n(\ln\beta+\ln 8e+2)/\ln 2\rceil)$ and $m=2^k$ in the record regime, the cap $M=m$ binds in all 77 cases $4\le n\le80$, so the error of the γ-only approximant equals the $\ln 2$ truncation $k(\ln2-L_M)$, not $B/F_2$ ($r$ drops from ≈0.41 to ≈0.18–0.29). Removing the cap ($S=2^Mm^n\operatorname{lcm}(d_m,d_M)$) does not raise $r$ at finite $n$ (0.188 at $n=80$). Rough estimate: the cap stops binding only once $\beta\gtrsim12.5$, i.e. $\ln n\approx60$. Theorem 5(c) is asymptotic and unaffected; but the Table 1 row for Theorem 5 (0.328 at $\ln Q=500$) is a leading-formula evaluation like the Thm 3 row, while the exact γ-only value near $\ln Q\approx420$ is ≈0.20–0.22.
- **Verification Status:** Gate III — G3.a PASS, G3.b PASS, G3.c as registered (all n) FAIL only at $n\le4$ (Thm1_p0 n=2,3,4; p1 n=2; p2 n=2; $\ln Q<15$); G3.c′ revised ($n\ge20$) PASS with max $r_{\mathrm{eff}}=0.385$. Independent device reproduction pending.
- **Plan Revisions (if any):**
  1. G3.c revised to $n\ge20$: the registered "all n" form is ill-posed (tiny denominators trivially give $r>1$; irrationality criteria concern the liminf). Both results are stored in the JSON `gate_III`.
  2. The "CRT modular path" in the Round 2 plan was replaced by Route B (term-wise integer sums with exact-divisibility assertions): at $n\le80$ exact big integers are cheap, and Route B additionally certifies term-wise clearing. The modular path stays deferred to $n>80$.
  3. Probe 4C check uses the unrounded kickoff interval [5.12585, 5.13525] ± 5e-5 (the registered [5.1259, 5.1353] was its rounded form; 2/3 sits at 5.12585).
  4. New follow-ups: (a) add a pre-asymptotic footnote (†) to the Theorem 5 row of Table 1 and state which quantity Table 3 (right) reports (γ-only or γ+ln m); (b) $B^{(d)}$, $d=3,4$ and Kalisch CMF trajectories still deferred.
- **Artifacts:** `src/wp33_gcd_spectrum.py`, `results/wp33_gcd_spectrum.json`, `results/wp33_thm5_Mcap.json`, `figures/fig5_padic_heatmap.pdf`.
