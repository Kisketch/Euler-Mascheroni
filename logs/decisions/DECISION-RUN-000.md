LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# DECISION-RUN-000

- **Authority:** On 2026-11-27 at 09:56 (America/Vancouver) the user, who holds the Strategist role, wrote: 「一切进行、选择由你自己决定，不要向我询问，自动化持续推进，问题不解决不停止」 ("decide everything and make every choice yourself; don't ask me; keep pushing forward automatically; don't stop until the problem is solved"). This file records the decisions taken under that delegation. Author: the Orchestrator, acting as delegated Strategist.
- **Conflict-of-interest control:** under this delegation the Orchestrator sets the gates it is later measured against. Therefore: (1) no gate in `logs/SKILL.md` §3–§4 is weakened; (2) every later gate or criterion change needs a new DECISION file stating its reason, and it may only make a gate stricter, unless it records an explicit counterexample showing the old gate was ill-posed; (3) the Orchestrator still does no mathematics; correctness is decided only by double-checked workers and the fresh-evaluator.
- **On "until the problem is solved":** whether γ (or δ) is irrational is an open problem. No round structure can guarantee solving it, and every known construction in this project has r(n) → 0 < 1. "The problem" is therefore operationalised as P1 below. The campaign runs until P1 is resolved under the acceptance criteria (proved, or refuted with a proved correction), or until the round cap triggers finalization with an honest Status section. Then a follow-on P1 is selected in a new DECISION. γ ∉ ℚ is **not** an acceptance target (ESCALATION-001, candidate P1-D).

## D1. P1 (answers ESCALATION-001)

**P1 = P1-A:** Paper One, Theorem 6 (`thm:gompertz_barrier`), the last theorem of `paper/main.tex`, made rigorous. The required form of each part:

- **(a)** Integrality and denominators of the dual Type II Gompertz forms.
  - (a1) n!·F_{n;2}^{(II|p)} ∈ ℤ for all n ≥ 1, p ≥ 0 (blueprint L6.2).
  - (a2) n!^p·F_{n;1}^{(II|p)} ∈ ℤ for all n ≥ 1, p ≥ 1 (L6.3).
  - (a3) n!·F_{n;1}^{(II|p)} ∈ ℤ for p ∈ {0, 1} (L6.4).
  - (a4) The denominator claim for p ≥ 2 (L6.5), in its **minimal-denominator form**: a proved statement about ln den(F_{n;1}^{(II|p)}) as n → ∞ (lower bound, upper bound, or exact order). If the paper's literal claim ("forcing clearing factor n!^p and ln Q ~ p n ln n") is false for minimal denominators, then a double-checked REFUTED entry plus a proved corrected statement satisfies (a4).
- **(b)** Decay and quality.
  - (b1) An unconditional one-sided bound for r^{(II|p)}(n) with all hypotheses explicit (L6.6–L6.8).
  - (b2) The equality case, either proved outright or stated under explicitly named hypotheses (A5-II, H-II) whose status is recorded honestly. An equality proved outright exceeds this requirement.
  - (b3) The polylog scaling statement (L6.9): proved, or downgraded to a clearly labelled numerical observation.
- **(c)** A precise definition of a class 𝒞 of linear forms and a proved theorem stating the n ln n natural-clearing barrier for 𝒞 (L6.10–L6.11). Alternatively: a double-checked proof that the informal claim cannot be made into a nontrivial true theorem for any reasonable 𝒞, together with the paper text rewritten as a remark.

## D2. Acceptance criteria for "P1 solved"

1. Every part (a1)–(a4), (b1)–(b3), (c) has a ledger entry with status PROVED or REFUTED (with its proved replacement) that passed the double-check gate, i.e. two fresh checkers returned PASS on the exact text.
2. Purely algebraic or combinatorial parts — (a1), (a2), (a3), and any finite-n or valuation statements in (a4) and (c) that are expressible in Core Lean — must pass the **full Lean gate** (`logs/SKILL.md` §4, Core-only lake package) and a fresh-evaluator PASS. They can then become P1_LEMMA.
3. Analytic parts ((b), asymptotic halves of (a4) and (c)) are `Lean unreachable` with the Core-only setup (D3). They are accepted at: ledger PROVED, double-check PASS, fresh-evaluator PASS on `artifacts/<THM-ID>/statement.md` + `proof.md`. Their registry status stays PAPER_DRAFT, with `verification_status = "paper-proved, double-checked, evaluator PASS; Lean unreachable (Core)"`. They do **not** receive LEAN_VERIFIED, EVALUATED or P1_LEMMA status. The Lean gate is unchanged.
4. Paper One's Theorem 6 text is replaced by the accepted statements. After the edit, all paper gates are green (pdflatex 2 passes: 0 errors, 0 overfull, 0 hyperref warnings, 0 LaTeX warnings; `gamma_approx_bench.py` PASS with refreshed SHA; Lean check exit 0).
5. A final `artifacts/THM-0010/proof.md` with a `## Status` section, checked by a fresh worker and finalized by the Judge.

## D3. Infrastructure (answers ESCALATION-002)

- Approved: T-001 (git init, `.gitignore`, baseline commit, tag `baseline-run000`); T-002 (Core-only lake package `lean/lakefile.toml` + `lean/lean-toolchain` = `leanprover/lean4:v4.36.0`); T-007 (`lean/EXCEPTIONS.md` registering the line-15 doc-comment and the axioms {propext, Quot.sound, Classical.choice}).
- Mathlib: **not now**. Revisit only if a later P1 needs analytic formalization.
- lean-lsp-mcp (T-003): optional. Kiro may configure it, but LSP output is process evidence only.
- `paper/` stays the Paper One folder (no rename). `paper2/` is created at the first approved Paper Two merge.

## D4. Subagent mapping (answers ESCALATION-003)

The mapping in `logs/SKILL.md` §2 is accepted, together with its compensating control: canonical SHA snapshots before and after each round plus `verify-canonical`. Workers and checkers must not write to the project folder. Their final messages are saved by the Orchestrator. A canonical change not produced by an approved merge counts as a violation, and the round's results are quarantined until it is explained.

## D5. Rounds

- Round 1 design as proposed in `logs/submissions/RUN-000.md` §5 (one Judge, ≈5 queries, one worker per query, double-check gate, Lean step via Kiro in a git worktree, evaluator, clerk, bookkeeping, handoff).
- Escalation round: Round 3. Round cap for P1: 8 rounds, then finalization. If P1 is still unresolved at the cap, a new DECISION decides whether to continue on the missing statement or to switch P1.

## D6. Canonical-adjacent edits

- T-005 (Gate I re-run) is approved and runs in pre-round infrastructure.
- T-006 (README Thm 1 wording) and T-008 (Table 1 Thm 5 pre-asymptotic footnote) are approved. They are applied as one commit between rounds, with paper gates re-run and the change recorded in the handoff.
- Edits to `paper/main.tex` beyond those two require the D2.4 acceptance pipeline.

## D7. Escalations from now on

Escalation conditions (`logs/SKILL.md` §9) still produce ESCALATION files. The Orchestrator, acting as delegated Strategist, answers them in a new DECISION file under the D0 conflict-of-interest control, and does not wait for the user. The user can revoke the delegation at any time by writing in the chat.
