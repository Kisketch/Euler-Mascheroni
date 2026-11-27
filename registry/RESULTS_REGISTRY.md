# RESULTS_REGISTRY

Generated from `registry/results.csv` (canonical machine record; this file is a rendering). Version 0.1 — RUN-000, 2026-11-27. Statuses follow `logs/SKILL.md`; nothing here is LEAN_VERIFIED or EVALUATED yet (Default-FAIL).

| ID | Type | Title | Status | Belongs to | Verification status | Next step |
|---|---|---|---|---|---|---|
| THM-0001 | lemma | Universal clearing lemma | NEEDS-LEAN | P1 | lean.exe exit 0, axioms {propext,Quot.sound,Classical.choice} (LEAN-BASELINE.log); lake gate not met; no evaluator | T-002 lake package then Lean gate |
| THM-0002 | theorem | Thm 1: one-sided correction of Wolfs-Van Assche §5 | PAPER_DRAFT | P1 | (a) Lean; (b) rests on open A5; (c) equality conditional on (H); numerics n=400 | audit query on A5 dependence of the unconditional part |
| THM-0003 | lemma | Lemma A5: global steepest-descent inequality | BLOCKED | P1 | R2 recurrence verified mod 4 primes n<=2400; no proof | only if P1 = P1-B |
| THM-0004 | hypothesis | Hypothesis (H): phase non-degeneracy | BLOCKED | P1 | BLOCKED (not established, not refuted) | only if P1 = P1-B |
| THM-0005 | theorem | Thm 2: polylog phase transition at alpha_c = 1/ln 2 | PAPER_DRAFT | P1 | draft proof + numerics n=640; uniform saddle lemma (audit A3) status TODO | audit A3 status |
| THM-0006 | theorem | Thm 3: two-scale shifted Barnes G_{n,m,p}(1) | PAPER_DRAFT | P1 | draft proof + saddle tracking; A3 TODO | audit A3 status |
| THM-0007 | theorem | Thm 4: closed-form optimum c* = (9-3 sqrt3)/2 | PAPER_DRAFT | P1 | algebraic identities in Lean (lean.exe); asymptotic part not Lean | lake gate for ZS3 |
| THM-0008 | theorem | Thm 5 positivity: B_{n,m} > 0 for all m >= n >= 1 | PAPER_DRAFT | P1 | 4 certificate JSONs PASS (Round 1); JSONs rewritten after gate run -> re-verify (T-005); not double-checked; not Lean | T-005 gate re-run |
| THM-0009 | theorem | Thm 5 record: P/Q > gamma with r = (ln ln n/ln n)(1+o(1)) | PAPER_DRAFT | P1 | clearing in Lean; asymptotic not Lean; finite-n M-cap binds n<=80 (THM-0016) | Table 1 footnote (T-008) |
| THM-0010 | theorem | Thm 6: dual Type II Gompertz obstruction and n ln n barrier (last theorem of Paper One) | SCOPED | P1 | (a) exact evidence n=2..7 only; (b) unconditional equality stated, consistency with Thm1 OPEN; (c) not a precise statement | Round 1 siege if P1-A approved |
| THM-0011 | negative-result | No massive prime-factor cancellation (WP3.3, n<=80) | FAILED | P1 | cloud run + independent device reproduction MATCH (logs/verification/WP33-REPRO.log); empirical, finite n | extend to d=3,4 and CMF families |
| THM-0012 | lemma | d-fold pole clearing without (d-1)! (Probe 2C) | IDEA | P2 | numerical evidence only | scope as P2 unit |
| THM-0013 | lemma | Moving-target clearing without d_m (Probe 1C) | IDEA | P2 | numerical evidence only | scope as P2 unit |
| THM-0014 | negative-result | R1 discrete-Laplace route to Lemma A5 | FAILED | P1 | inherited, not double-checked | none |
| THM-0015 | negative-result | Variable dimension d(n) -> infinity as irrationality route | FAILED | exploration | argument only | none |
| THM-0016 | audit-finding | Thm 5(c) finite-n: M-cap binds for all n<=80 | SCOPED | P1 | cloud run | T-008 footnote (needs approval) |
