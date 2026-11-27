LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# ESCALATION-003 — Subagent mechanism differs from the brief

- Filed: 2026-11-27, RUN-000. Trigger: SKILL §9 rule 1 (gate ambiguity: isolation guarantees).

## Facts
- The Agent SDK `agents` parameter (programmatic subagent definitions with per-agent tool lists) is not available to this Orchestrator.
- Available: (1) cloud background tasks with fresh context (`fork=false`), separate workspace, and a tool preset (`file_only`, `file_read_only`, `analysis`, `all`); (2) Kiro on-device sessions, one per task name, with a shell.
- Cloud tasks cannot run `lean`/`lake`; only Kiro can.
- Tool presets are coarser than the brief's per-agent tool lists (e.g. a `file_only` judge can technically write any allowed file).

## Proposed mapping (SKILL §2)
- judge → cloud `file_only`; worker/checker → cloud `analysis`; deep worker → cloud `analysis` with max thinking; fresh-evaluator → cloud `file_read_only` (meets "no Write/Edit"); registry-clerk → cloud `file_only`; lean-formalizer → Kiro in a git worktree.
- Compensating control: canonical-file SHA snapshot before/after every round (`bookkeeping.py snapshot` / `verify-canonical`); any unapproved canonical change → violation + escalation.
- Worker "Bash (lean/lake only)": when a worker needs Lean, the Orchestrator routes the Lean check to a separate Kiro task; the worker itself has no Lean.

## Needed in DECISION-RUN-000
Accept the mapping and the compensating control as equivalent to the brief's isolation requirements, or specify a stricter alternative.

## Resolution
Answered by `logs/decisions/DECISION-RUN-000.md` (delegated Strategist authority, 2026-11-27).
