LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# ESCALATION-002 — Lean gate and repository infrastructure missing

- Filed: 2026-11-27, RUN-000. Trigger: SKILL §9 rule 5 (required materials missing) + rule 1 (gate ambiguity).

## Facts (LEAN-BASELINE.log, Kiro)
- `lean/EulerApproximants.lean` is a single Core-only file (no imports), checked with `lean.exe` (exit 0, 4.47 s, axioms {Classical.choice, propext, Quot.sound}).
- No `lakefile`, no `lean-toolchain` file → gate items 1–2 (`lean-toolchain` pinned, `lake build` clean) cannot pass.
- No Mathlib → analytic statements (asymptotics, contour integrals, real inequalities) are `Lean unreachable`.
- `rg` for `sorry|admit` hits the doc-comment on line 15 (the sentence "zero `sorry`") → needs a registered exception, or the comment reworded.
- The project is not a git repository → worktree isolation and handoff commits are impossible.
- The brief's command `claude mcp add lean-lsp uvx lean-lsp-mcp` is for the Claude CLI; the connected executor is Kiro, which needs its own MCP configuration (uvx 0.12.19 is installed).
- Folder naming: canonical Paper One is `paper/`, the brief expects `paper1/`.

## Options
| Item | Option A (minimal) | Option B (full) |
|---|---|---|
| Lean package | Core-only lake package: `lean/lakefile.toml` + `lean/lean-toolchain` = `leanprover/lean4:v4.36.0`, library `EulerApproximants` | same + Mathlib dependency (pinned rev compatible with v4.36.0); large download/build, enables analytic statements |
| Exceptions | register line 15 doc-comment in `lean/EXCEPTIONS.md` | reword the comment (touches canonical Lean) |
| git | `git init`, `.gitignore` (aux, log, pdf, __pycache__), baseline commit | same + tag `baseline-run000` |
| lean-lsp-mcp | configure for Kiro | skip; LSP is process evidence only |
| paper1/ | keep `paper/` as Paper One, map in SKILL §10 | rename to `paper1/` (breaks run_all.py paths) |

## Orchestrator recommendation
Option A for everything except Mathlib, which the Strategist should decide only if P1-C (or analytic parts of P1-A(b)) must be LEAN_VERIFIED. Keep `paper/` (no rename).

## Resolution
Answered by `logs/decisions/DECISION-RUN-000.md` (delegated Strategist authority, 2026-11-27).
