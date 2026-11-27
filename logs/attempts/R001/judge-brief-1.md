LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# Round 1 — Judge step 1 brief (dispatched verbatim to a fresh math-proof-judge)

ROLE: math-proof-judge, Round 1, step "write queries". You have no other context. Do not assume anything not in the files below.

PROJECT ROOT (filesystem path to use with file tools): /outposts/MSI/C:/Users/Lgnatius/Desktop/Euler–Mascheroni
(below, paths are relative to this root)

YOU MAY READ: anything under the root. Required reading, in order:
1. logs/decisions/DECISION-RUN-000.md — binding target P1 (= Paper One Theorem 6 made rigorous) and acceptance criteria D2.
2. logs/blueprint/blueprint.md — blueprint v0 (definitions D1–D7, lemmas L6.1–L6.11, DAG).
3. logs/ledger/ledger-000.jsonl — current ledger.
4. paper/main.tex — search for `thm:gompertz_barrier` (statement) and the section "Dual Gompertz Obstruction and Structural Barriers" (derivation). Also read Theorem 1 `thm:wva_correction` and Lemma `lem:phase_lb` for the conditional structure that (b) mirrors.
5. src/exp5_type2_gompertz_and_barriers.py — the actual exact computation of F_{n;1}^{(II|p)}, F_{n;2}^{(II|p)} (function `rising_coeffs_poly` and its callers) — use it to pin the exact definitions and normalisations.
6. results/exp5_gompertz_barriers.json (`denom_rows`, `gompertz_asymp`) and results/wp33_gcd_spectrum.json (`summary`, `verdict`) — data only.
Optional: docs/PHASE1_AUDIT.md, docs/stageII_kickoff_report.md, logs/PREVIOUS_RESEARCH_SUMMARY.md.

YOU MAY WRITE (only these):
- logs/attempts/R001/queries.md
- logs/ledger/ledger-001.jsonl (append-only; create if missing)
- logs/blueprint/blueprint-v1.md (only if you revise the blueprint; never edit blueprint.md)
Every .md you write must start with the exact line: LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE
Do NOT write anywhere else. Do NOT answer the queries yourself. Do NOT judge any proof in this step.

TASKS:
A. Granularity review. Decide whether L6.1–L6.11 are the right size for single workers. If you change nodes, write blueprint-v1.md (full new blueprint + a "Changes from v0" section). Keep the P1 target and acceptance criteria exactly as in DECISION-RUN-000 D1–D2.
B. Pin the definitions. From the paper and the script, write in queries.md a "Common definitions" block that fixes, with formulas, F_{n;2}^{(II|p)}, the division (−s)_n^{p+1} = Q_{n,p}(s)(s+1)_{n+1} + R_{n,p}(s), the Pochhammer-basis coefficients c_m, F_{n;1}^{(II|p)}, the linear form F_n^{(II|p)}(1), δ = eE_1(1), r^{(II|p)}(n). If paper and script disagree, record the disagreement explicitly and use the script's convention, flagged.
C. Write 4–6 queries Q-001-01 … Q-001-0k for Round 1. Seed topics (you may merge, split or replace; justify in one line each):
   1. (a1)+(a2): integrality n!F₂ ∈ ℤ (all p ≥ 0) and n!^p F₁ ∈ ℤ (all p ≥ 1) — full proof.
   2. (a3): n!F₁ ∈ ℤ for p ∈ {0,1} — full proof without relying on an unchecked citation (if a citation is used, the query must require the exact statement and its hypotheses).
   3. (a4) data + conjecture: exact minimal denominators of F_{n;1}^{(II|p)} for p ∈ {2,3,4} and n up to as large as feasible (workers have Python 3 stdlib only: fractions, math; no sympy/mpmath), the growth of ln den/(n ln n), and either a proof of a growth statement or a counterexample to the paper's literal claim plus the strongest supported conjecture.
   4. (b1) interface: which parts of Thm 6(b) require an A5-type global contour statement or an (H)-type phase hypothesis; precise unconditional one-sided bound with proof.
   5. (c): a definition of class 𝒞 and a precise theorem for the n ln n natural-clearing barrier, with proof, or a demonstration that no nontrivial true version exists.
   EACH query must be SELF-CONTAINED: it restates every definition it needs (copy the Common definitions it uses into the query), must not refer to other queries, the paper, the ledger, or any file (workers cannot read files), and ends with a section "What counts as a complete answer" and a section "Required final-message format": the worker's final message must begin with exactly one of `COMPLETE PROOF`, `COMPLETE DISPROOF`, `PARTIAL`, `DATA+CONJECTURE`, `NO RESULT`, followed by the full answer (statements, proofs, any code it ran and its output).
D. Ledger. Append to logs/ledger/ledger-001.jsonl one JSON object per line per query, with exactly these keys at least: "Q-ID", "statement", "round" (1), "worker" (null), "status" ("OPEN"), "evidence_path" ("logs/attempts/R001/queries.md"), "checker_1" (null), "checker_1_result" (null), "checker_2" (null), "checker_2_result" (null), "failure_class" (null), "next_action", plus "ts" (ISO 8601 with offset), "writer" ("math-proof-judge R1 step 1"), "blueprint_node". If you also update an inherited Q-000-xx entry, append a new line with "old_status" and "reason". Allowed statuses: PROVED, REFUTED, OPEN, PARTIAL, NEEDS-LEAN — but you must not set PROVED or REFUTED in this step. Allowed failure_class values: route error, granularity error, interface error, missing literature, missing certificate, context drift, premature convergence, Lean unreachable, or null.

FINAL MESSAGE: list the files you wrote; for each query: Q-ID, blueprint node, one-line summary, expected difficulty (low/medium/high); any definition disagreements found; any blueprint changes.
