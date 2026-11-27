LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# PREVIOUS_RESEARCH_SUMMARY — Phase 0 inventory (RUN-000)

- Written: 2026-11-27 (America/Vancouver) by Orchestrator (AWS Quick).
- Project root: `C:\Users\Lgnatius\Desktop\Euler–Mascheroni`
- Inputs read: `README.md`, `PLAN_AND_LOG.md`, `详细规划书_含时间预测_2026-11-26.md`, `详细规划书_Round2_2026-11-27.md`, `详细规划书_完整_Round2-4_2026-11-27.md`, `paper/main.tex` (1110 lines, read in full), `docs/MASTER_RESEARCH_PLAN.md` (§3), `docs/stageII_kickoff_report.md` (§3–§7), `docs/superpowers/sdd-progress.md`, `docs/superpowers/plans/2026-11-26-dualtrack.md`, `docs/superpowers/task-1..7-report.md` (status lines), `results/*.json` (verdict fields), `lean/EulerApproximants.lean` (declaration list), `logs/verification/LEAN-BASELINE.log` (Kiro, 2026-11-27).
- Not read in full (TODO for the Judge if needed): `docs/RESEARCH_ROADMAP.md`, `docs/PHASE1_AUDIT.md`, `docs/sprint1_theorem5_positivity_draft.md`, `docs/sprint1_theorems1-4_closure_draft.md` (only status lines), `docs/wp1_3_lean_notes.md`, `tests/*`.
- No `logs/decisions/` or `logs/plans/` existed before this run → no binding Strategist DECISION/TASK; Phase 0 executed.

---

## 1. Problem context (fixed facts, not results of this project)

- The irrationality and transcendence of γ and of δ = eE₁(1) are each **open**. Known: at least one of γ, δ is irrational (Aptekarev; Shidlovskii); at least one is transcendental (Rivoal 2012).
- Classical criterion: integer pairs (P_n, Q_n) with liminf r(n) > 1, r(n) := −ln|x − P_n/Q_n| / ln Q_n, imply x ∉ ℚ.
- Every construction in this project has r(n) → 0 < 1. **No result here implies γ ∉ ℚ.**

## 2. Paper One — `paper/main.tex` (canonical draft, compiled `paper/main.pdf`)

Title: *Sharp Asymptotics, Polylogarithmic Scaling, and Strictly Positive Double-Integral Approximants for Euler's Constant* (Nov 2026, 13 references).

| Unit | Statement (short) | Evidence level in the current draft |
|---|---|---|
| Thm 1 `thm:wva_correction` | WvA §5 iterated family F_n^{(I\|p)}: (a) n!·F₂, n!d_n·F₁ ∈ ℤ[x]; (b) saddle asymptotics via ω_{±1}; (c) one-sided bound r ≥ (p+3)(1−cos 2π/(p+3))/(n^{1/(p+3)} ln n)(1−o(1)) | (a) proved + Lean (clearing lemma). (b) rests on the **open Lemma A5** (global steepest-descent inequality), numerically corroborated (Table 2, \|Δ_sad\| ≤ 0.0047). (c) equality only under **open hypothesis (H)** (Lemma `lem:phase_lb`). |
| Lemma `lem:phase_lb` | (H): \|cos Φ_n\| ≥ n^{−ε} eventually | (i) unconditional envelope; (ii) conditional; (iii) states (H) is not implied and no proof is known. |
| Thm 2 `thm:polylog_x1` | p = ⌊α ln n⌋, phase transition at α_c = 1/ln 2, r = C(α)/(ln n)², sup C = 2π² ln 2 | Draft proof + numerics (Table 4). Uniform large-parameter saddle lemma flagged in Phase 1 audit (A3) — **TODO: confirm current status**. |
| Thm 3 `thm:two_scale_G` | G_{n,m,p}(1), r = 2π² ln ln n/(ln n)² | Draft proof + numerics; Table 1 row marked pre-asymptotic (†). Same A3 caveat — TODO. |
| Thm 4 `thm:scaled_arg` | c* = (9−3√3)/2, κ* = 3 ln(1+√3), r = κ*/ln n | Algebra proved; Lean `ZS3.*` identities (kappa_algebraic etc.). |
| Thm 5 `thm:double_integral_record` (+ `thm:thm5_positivity`, `prop:thm5_fixed_beta`, `prop:thm5_extreme_beta`, `rem:propB_threshold`, `rem:thm5_residual`) | B_{n,m} = 𝒥 − ℐ > 0 for all m ≥ n ≥ 1; upper approximants P/Q > γ with r = (ln ln n/ln n)(1+o(1)) | Round 1 closed the four-region partition with certificates: Region I `results/thm5_region1_constants.json` PASS (bracket ≥ 0.6756), Region II `thm5_region2_constants.json` PASS (N₀(200)=10, c ≥ 0.00655), Region III `propB_uniform_check.json` PASS (m₀(n) ≤ 2(n+1), n ≤ 9), residual 63 pairs `thm5_residual_iv.json` PASS. Interval/exact-rational certificates, **not** Lean. Clearing (Q ∈ ℕ, P ∈ ℤ) in Lean (`Qnm_isNat`, `Pnm_cleared`). |
| Thm 6 `thm:gompertz_barrier` (**last theorem of Paper One**) | (a) n!^p clearing forced for p ≥ 2; (b) r^{(II\|p)} = (p+3)(1−cos 2π/(p+3))/(max(1,p) n^{1/(p+3)} ln n)(1+o(1)); (c) structural n ln n barrier; gcd fraction ≤ 0.22 for n ≤ 18 | (a) exact rational evidence only for n = 2..7 (denominators 6,3,24,72 / 18,16,480,12960); general-n proof **not written**. (b) stated with **unconditional equality** although it "mirrors Theorem 1", whose equality is conditional on (H) → **possible overclaim, OPEN audit item**. (c) informal/empirical; not a theorem in the strict sense. |

## 3. Lean assets

- Single file `lean/EulerApproximants.lean`, 1111 lines, 75 theorem/lemma declarations, Lean 4.36.0 Core `Init` only (no imports, no Mathlib).
- Key theorems: `prime_pow_dvd_binom`, `prime_pow_dvd_fact_lcm`, `prime_pow_dvd_clearing`, `universal_clearing_Bnm`, `universal_clearing_Gnmp`, `Fnm1_cleared`, `Fnm2_cleared_nat`, `Lfrac_cleared`, `Pnm_cleared`, `Qnm_isNat`, `ZS3.kappa_algebraic`, `ZS3.kappa_ratio`, `ZS3.vieta_norm`, `ZS3.cubic_at_optimum`.
- Baseline (Kiro, 2026-11-27, `logs/verification/LEAN-BASELINE.log`): `lean.exe lean\EulerApproximants.lean` exit 0, 4.47 s; source SHA-256 `45992843…411172802`; output SHA-256 `A1C13A7F…B143AF0F`; 29 `#print axioms` lines, axiom set {Classical.choice, propext, Quot.sound}; no sorryAx; the only `sorry` token is in a doc-comment (line 15).
- **Gaps vs. the campaign Lean gate:** no `lakefile`, no pinned `lean-toolchain` file (elan active toolchain is leanprover/lean4:v4.36.0); no Mathlib, so real-analysis statements (Thm 1–5 asymptotics, positivity) are not formalizable in the current setup; lean-lsp-mcp not configured.

## 4. Computational assets

- `src/`: exp1–exp5 (Thm 1–6 numerics), `verify_region1/2_constants.py`, `verify_propB_uniform.py`, `verify_thm5_residual.py`, `verify_a5_lr.py`, `verify_phase_lb.py`, `gamma_approx_bench.py` (self-audit: 229 rows PASS, 5 paper literals), `run_all.py`, `make_figures.py`, `wp33_gcd_spectrum.py` (new, stdlib only).
- `tests/`: Tier 1–4 pytest suites (`conftest.py`, `oracles.py`). Tier 5 not done.
- `results/`: JSON/CSV per experiment; logs under `results/logs/`.
- `figures/`: fig1–fig4 (paper), fig5_padic_heatmap.pdf (new, not in paper).

## 5. Failed / blocked routes (must not be retried without a new idea)

| Route | Outcome | Evidence |
|---|---|---|
| A5 via R1 discrete-Laplace leading-term cancellation | **FAILED** (structural: leading difference ≡ 0) | `docs/superpowers/task-2-report.md` |
| A5 via R2 order-5 recurrence | Machine-verified recurrence only (exact linear algebra mod 4 primes, n ≤ 2400); **not** a creative-telescoping proof; lower orders ≤ 4 have no relation | `results/a5_recurrence_p2.json`, task-2 report |
| (H) explicit lower bound \|cos Φ_n\| ≥ n^{−o(1)} | **BLOCKED** (not established, not refuted; needs effective bound for \|ξ_n − mπ\| with algebraic ξ_n — Baker-type, unknown) | `results/phase_lb_check.json`, task-3 report |
| Massive prime-factor cancellation (Thm 6(c) route (i)) | **BLOCKED / OBSTRUCTION** for n ≤ 80: sup ρ_n ≤ 0.106 over 9 families; intrinsic ρ ≤ 0.0064 for n ≥ 20; r_eff ≤ 0.385 | `results/wp33_gcd_spectrum.json`, `docs/round2_execution_log.md` (device reproduction pending, expected SHA `a0017f68…5a62e79`) |
| Variable dimension d(n) → ∞ as irrationality route | No-Go (Nesterenko/Fischler criteria fail with growing dimension) | `docs/stageII_kickoff_report.md` §4 |
| Probe 2B d=4 sign change between β=8 and 32 | UNRESOLVED (not reproduced) | kickoff report §2.5 |
| sympy Zeilberger | Not available (gosper only) | task-4 report |

## 6. Exploratory (Paper Two candidates, not proved)

- Probe 2C: m^n d_m^{d−1} clears the rational part of d-fold pole families without (d−1)! (84 exact cases, exponent sharp). Go for lemma + Lean.
- Probe 1C: m^n d_n F̃_{n,m;1} ∈ ℤ without d_m (40 cases, n ≤ 10). Moving-target Δ_m dichotomy (Stage III WP3.1).
- Probe 4A: ₃F₁ two-direction recurrences (order 2, degree 4 in n; degree 1 in m), special cases only.
- Probe 4C: rational shifts a/q ∈ {1/2,1/3,1/4,2/3}, B > 0 and rate ≈ ln(8eβ) at n=20, β=8 (reproduced 2026-11-27).
- d ≥ 4 dominant-integral inversion: numerically present; sign/positivity theorem missing (No-Go for record claims until proved).

## 7. Open issues found during this inventory

1. README overclaims Thm 1 ("证明…亚指数增长；反驳…p+3") vs. paper's conditional (H)/A5 wording. Not yet fixed.
2. Thm 6(b) states unconditional equality while Thm 1(c) equality is conditional on (H) — consistency OPEN.
3. Thm 6(a) general-n non-divisibility not proved in the draft; only n ≤ 7 exact evidence.
4. Thm 5(c) finite-n: the cap M = min(m, …) binds for all 77 cases 4 ≤ n ≤ 80 in the record regime, so Table 1's Thm 5 row is a pre-asymptotic leading-formula value without a † footnote (`results/wp33_thm5_Mcap.json`).
5. Thm 2/3 uniform saddle lemma (Phase 1 audit A3): status TODO.
6. Result JSONs (`thm5_*`, `propB`) were rewritten after the 11-26 09:09 gate run (likely by tests) → bench SHA may be stale; Step 2.0 re-verification pending.
7. Branch A/B naming conflict between `PLAN_AND_LOG.md` and `docs/stageII_kickoff_report.md` §5.2.
8. New literature not cited: arXiv:2610.27799 (CMF-based systematic irrationality proofs, Oct 2026); Kalisch et al. arXiv:2610.13919 confirmed to exist.
9. Legacy docs (`docs/*`, `PLAN_AND_LOG.md`, planning files) lack the LOG-ONLY header; left untouched, treated as legacy logs.

## 8. Toolchain state (2026-11-27)

| Tool | Version | Status |
|---|---|---|
| Lean / lake / elan | 4.36.0 / Lake 5.0.0 / active leanprover/lean4:v4.36.0 | OK |
| Python | 3.14.7, mpmath 1.3.0, sympy 1.14.0, pytest 9.1.1 | OK (on device) |
| pdflatex | MiKTeX-pdfTeX 4.27 (MiKTeX 26.5) | OK |
| git | 2.55.0 | installed; **project is not a git repo** |
| uv / uvx | 0.12.19 | OK (lean-lsp-mcp installable) |
| ripgrep | 15.2.0 | OK |
| Execution agent | Kiro (ACP, task `hydrogen`) | connected, signed in |
| Agent SDK subagents | — | **not available in this environment** (see ESCALATION-003) |

## 9. Next steps (as of RUN-000)

- Await Strategist DECISION on P1 (ESCALATION-001), Lean gate infrastructure (ESCALATION-002), subagent mapping (ESCALATION-003).
- Unblocked infrastructure: git baseline, Core-only lake package with pinned toolchain, device reproduction of WP3.3.
