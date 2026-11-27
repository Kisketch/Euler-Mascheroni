LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# SKILL.md — Operating manual for the P1 / Paper Two siege campaign

Version 0.1 (RUN-000, 2026-11-27). Owner: Orchestrator. Changes to gates or to the P1 definition require a Strategist DECISION in `logs/decisions/`. Everything else in this manual may be revised by the Orchestrator, with the change recorded in the next handoff.

---

## 0. Roles and authority

| Role | Who | Authority |
|---|---|---|
| Strategist | the user's Strategist (writes `logs/decisions/DECISION-*.md`, `logs/plans/TASK-*.md`) | Defines P1 and its acceptance criteria, approves gate changes, decides escalations. Binding. |
| Orchestrator | AWS Quick (this chat) | Dispatches subagents, keeps files in order, runs the bookkeeping script, merges canonical results only after all gates pass. **Does no mathematics**: does not write proofs, does not judge correctness, does not choose which claim is true. |
| Subagents | see §2 | Each sees only what its dispatch brief gives it. |

Session start: read the newest file in `logs/decisions/` and `logs/plans/` (by file name: `DECISION-<RUN|ROUND>-<id>.md`, `TASK-<id>.md`), then the newest `logs/handoffs/ROUND-*.md`, then `logs/MEMORY.md`. Start from the handoff, not from a restatement of the problem.

---

## 1. Siege loop (one round)

Steps are executed in this order, every round, without skipping or merging:

1. **Snapshot.** `python logs/tools/bookkeeping.py snapshot --round <R>` records SHA-256 of all canonical files (`paper/`, `lean/`, `registry/results.csv`, `registry/TASKS.csv`) to `logs/verification/CANON-<R>-pre.json`.
2. **Judge step.** Dispatch a fresh `math-proof-judge` with: the current blueprint (`logs/blueprint/blueprint.md`), the ledger files (`logs/ledger/*.jsonl`), the target statement, and the round number. It writes:
   - `logs/attempts/R<R>/queries.md`: a small set (default 3–6) of self-contained queries Q-<R><nn>. Each query restates every definition it needs, says exactly what counts as a complete answer, and does not refer to other queries or to the conversation.
   - New ledger lines in `logs/ledger/ledger-<R>.jsonl` (status OPEN for new queries).
   One step per launch: the Judge does not also answer queries.
3. **Worker wave.** For each query, dispatch a fresh `math-proof-worker` in the background with only (a) the problem statement block from the blueprint and (b) that query's text. Workers never see each other's output, the ledger, or the chat. Their final message is saved verbatim by the Orchestrator to `logs/attempts/R<R>/<Q-ID>-worker-<k>.md`.
4. **Double-check gate.** If a worker's final message contains a complete written proof or disproof of a query (the worker must label it `COMPLETE PROOF` / `COMPLETE DISPROOF`), the Orchestrator does not accept it. It dispatches **two** fresh checkers (`math-proof-worker` with a checking brief), each receiving only the query text and the exact proof text, with the instruction to check line by line and end with `VERDICT: PASS` or `VERDICT: FAIL` plus the first failing line. Saved as `<Q-ID>-check-1.md`, `<Q-ID>-check-2.md`.
5. **Judge update.** Dispatch a fresh Judge with the ledger and the round's attempt files. It appends ledger lines: PROVED only if both checkers returned PASS; REFUTED only for a double-checked disproof; PARTIAL / OPEN / NEEDS-LEAN otherwise, with `failure_class` and `next_action`.
6. **Lean step** (for ledger items marked NEEDS-LEAN). Dispatch `lean-formalizer` in its own git worktree with the statement and the double-checked proof. Gate per §4.
7. **Evaluation.** For every item proposed for a status upgrade to LEAN_VERIFIED / EVALUATED / MERGED_P2 / P1_LEMMA, dispatch a fresh `fresh-evaluator` with only `statement.md` and evidence paths. Result saved to `logs/evaluations/EVAL-<THM-ID>-<n>.md`.
8. **Registry.** Dispatch `registry-clerk` to merge `registry/shards/*.csv` into `registry/results.csv` and regenerate `RESULTS_REGISTRY.md`.
9. **Bookkeeping verdict.** `python logs/tools/bookkeeping.py check --round <R>`; the Orchestrator acts only on its mechanical verdict (§7). Then `snapshot --round <R> --post` and `verify-canonical --round <R>`: any canonical change not produced by an approved merge is a violation → ESCALATION.
10. **Handoff.** Write `logs/handoffs/ROUND-<R>.md` (§6), update `logs/MEMORY.md`, commit to git.

**Escalation round** (from the round number set in the current DECISION; default proposal: Round 3): if no complete proof of the goal is in hand, the round may include `math-proof-worker-deep` dispatches; all but at most two of their queries must target the single statement still missing.

**Finalization** (after the last round): Judge writes `artifacts/<THM-ID>/proof.md` with a `## Status` section (what is and is not proved); one fresh worker checks it; Judge finalizes. Unless the final goal was PROVED with a passed double-check during the rounds, run extra revision passes and one last wave of full proof attempts.

---

## 2. Subagent definitions and how they are deployed here

The Agent SDK `agents` parameter is **not available** in this environment (ESCALATION-003). Equivalent isolation is built from the two dispatch mechanisms that exist:

- **Cloud tasks** (`start_task`): `fork=false` (no chat history), `share_workspace=false` (separate workspace), a tool preset, and a self-contained brief.
- **Kiro tasks** (on-device coding agent via ACP): each distinct `task_name` is a separate session with its own context; it has a shell (lean, lake, python3.14, git, rg, uvx).

| Name | Mechanism | Tools | Isolation | Must not |
|---|---|---|---|---|
| `math-proof-judge` | cloud task, preset `file_only`, smart model | read/write files | fresh context per launch | answer queries; edit `paper/`, `lean/`, `registry/` |
| `math-proof-worker` | cloud task, preset `analysis` (read + code execution for exact arithmetic) | read, run code | fresh context, own workspace | write anywhere under the project root (enforced by canonical snapshot check) |
| `math-proof-worker-deep` | as worker, `thinking_effort=max` | same | same | same |
| `lean-formalizer` | Kiro task `lean-<THM-ID>` | shell, edit, lake, lean, lean-lsp-mcp | git worktree `../EM-wt/<THM-ID>` on branch `thm/<THM-ID>` | touch the main worktree; add `sorry`/`admit`/`axiom` |
| `fresh-evaluator` | cloud task, preset `file_read_only` | read only | fresh context; receives only `statement.md` + evidence paths, never logs of the build or reasoning | write anything |
| `registry-clerk` | cloud task, preset `file_only` | read, write `registry/shards/` + regenerate registry files | fresh context | edit anything outside `registry/` |

Checkers for the double-check gate are `math-proof-worker` dispatches with a checking brief.

Every brief starts with: role name, the files it may read, the files it may write (explicit list), required final-message format, and "you see no other context; do not assume any".

---

## 3. Default-FAIL

Every acceptance criterion starts false. No status is upgraded by assertion — not by the Orchestrator, not by a worker's self-report. Upgrades need the evidence named in §4/§5 plus a fresh-evaluator PASS. Inherited results from earlier phases (Round 1, Sprint 1) enter the ledger as PARTIAL or NEEDS-LEAN, never PROVED.

## 4. Lean verification gate (a THM enters canonical Paper Two or the P1 lemma library only if ALL hold)

1. `lean-toolchain` pinned in the Lean package root and recorded in the log.
2. `lake build` exits 0 (no warnings treated as errors are ignored silently; the full output is logged).
3. `rg -n "\bsorry\b|\badmit\b" lean/` returns nothing outside the registered exceptions list `lean/EXCEPTIONS.md` (comments must be registered too, e.g. the doc-comment on line 15 of `EulerApproximants.lean`).
4. `#print axioms <key theorem>` lists only registered axioms. Registered set (v0.1): `propext`, `Quot.sound`, `Classical.choice`. Anything else (including `sorryAx`) fails.
5. The Lean statement maps one-to-one to `artifacts/<THM-ID>/statement.md` (a mapping table, hypothesis by hypothesis).
6. `logs/verification/LEAN-<THM-ID>.log`: header line, command, exit code, SHA-256 of sources and of the output, axiom list, evidence paths.
7. `fresh-evaluator` returns PASS.

LSP evidence (goal states, lean_hammer, leansearch, loogle) is process evidence only; the gate is `lake build` + axiom audit.

**Current infrastructure gap (ESCALATION-002):** the Lean code is a single Core-only file checked with `lean.exe`; there is no lake package or `lean-toolchain` file, and no Mathlib. Until the Strategist decides, nothing can pass gate items 1–2.

## 5. Ledger format (append-only)

File `logs/ledger/ledger-<R>.jsonl` (R zero-padded to 3 digits), one JSON object per line, never edited or deleted. Required keys:

`Q-ID, statement, round, worker, status, evidence_path, checker_1, checker_1_result, checker_2, checker_2_result, failure_class, next_action`

Optional keys: `ts` (ISO 8601), `blueprint_node`, `thm_id`, `old_status`, `reason`, `writer`.

- `status` ∈ {PROVED, REFUTED, OPEN, PARTIAL, NEEDS-LEAN}.
- A status change is a new line with `old_status` and `reason`.
- `PROVED`/`REFUTED` require `checker_1_result == checker_2_result == "PASS"` (enforced by the bookkeeping script).
- `failure_class` ∈ taxonomy §8 or `null`.
- The current status of a Q-ID is that of its last line across all ledger files in round order.

## 6. Handoff template — `logs/handoffs/ROUND-<R>.md`

```
LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE
# ROUND-<R> handoff
## Round goal
## Ledger delta (Q-ID: old → new, evidence)
## Gates closed / still open (and why)
## Failure taxonomy counts
route error | granularity error | interface error | missing literature | missing certificate | context drift | premature convergence | Lean unreachable
## Blueprint changes triggered by Lean failures
## fresh-evaluator verdicts
## Bookkeeping verdict (paste the JSON summary)
## Items requiring Strategist decision
## Next-round recommendation
```

## 7. Bookkeeping script — `logs/tools/bookkeeping.py`

Stdlib only; run with `python3.14.exe logs\tools\bookkeeping.py <cmd>` (or by the Orchestrator's on-device Python).

- `check [--round R]`: validates every ledger line (keys, status values, failure classes), the double-check rule for PROVED/REFUTED, the registry CSV header and status vocabulary, `TASKS.csv`, and the LOG-ONLY header on every `logs/**/*.md` (except legacy files listed in the script). Prints a JSON verdict `{"verdict": "PASS"|"FAIL", "violations": [...], "current_status": {...}}`.
- `snapshot --round R [--post]`: SHA-256 manifest of canonical files.
- `verify-canonical --round R`: compares pre/post manifests; lists changed canonical files.

The Orchestrator does what the verdict says: FAIL → fix the bookkeeping or escalate; it never edits a ledger line to make the check pass.

## 8. Failure taxonomy (record, never delete)

| Class | Meaning |
|---|---|
| route error | The proof strategy cannot work (structural obstruction, counterexample to an intermediate claim). |
| granularity error | Query too large or too small for one worker; must be split or merged. |
| interface error | Lemma statements do not fit together (mismatched hypotheses, constants, normalizations). |
| missing literature | Needs a known result not available or not verified. |
| missing certificate | Numerical/symbolic evidence exists but no proof-grade certificate. |
| context drift | Worker answered a different question than the one posed. |
| premature convergence | A claim was accepted or a route abandoned before the evidence justified it. |
| Lean unreachable | The statement cannot be formalized with the current Lean setup (e.g. needs Mathlib analysis). |

Negative results get their own registry row (type `negative-result`), may feed a Paper Two negative-results section, and remove the route from later rounds unless a DECISION reopens it.

## 9. Escalation rules

File `logs/escalations/ESCALATION-<nnn>.md` (context, exact question, options, Orchestrator recommendation, what continues meanwhile) when:
1. P1 or a gate is ambiguous;
2. the same task fails the Lean or evaluator gate twice in a row;
3. a major negative result changes the route;
4. a worker conflict cannot be resolved mechanically (e.g. checkers disagree);
5. required materials are missing.

Continue on the unblocked portion while waiting. Never lower a gate or reinterpret P1 to keep moving.

## 10. File partitioning

- Canonical prose: `paper/` (= Paper One; see ESCALATION-002 on renaming to `paper1/`), `paper2/` (to be created when the first P2 merge is approved).
- Canonical Lean: `lean/`.
- Theorem units: `artifacts/<THM-ID>/{statement.md, proof.md, paper_draft.tex, evaluation.md, log.md, dependencies.md, Lean/}`.
- Logs: `logs/{SKILL.md, PREVIOUS_RESEARCH_SUMMARY.md, MEMORY.md, ledger/, handoffs/, blueprint/, verification/, evaluations/, decisions/, plans/, attempts/, escalations/, submissions/, tools/}`.
- Every non-canonical file starts with `LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE`.
- At submission: archive `logs/` and this manual into `paper1/supplement/research_logs/` and `paper2/supplement/research_logs/`, physically separate from the body and key Lean files.
- Legacy pre-campaign logs (`PLAN_AND_LOG.md`, `docs/`, `详细规划书_*.md`) are read-only history and keep their current names.

## 11. Scientific honesty (inherited charter)

γ and δ irrationality/transcendence are open. r(n) → 0 < 1 for every construction here. No document in this campaign may present a finite-n value, a pre-asymptotic table entry, or a conditional result as evidence of irrationality.
