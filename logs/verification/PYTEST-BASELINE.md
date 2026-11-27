LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# PYTEST-BASELINE (2026-11-27)

Command: `python3.14.exe -m pytest -q tests` at HEAD `2a1c6e6`: **25 failed, 108 passed** (362.65 s). Same 25 fail at `baseline-run000` (`a177e90`), checked by Kiro in a separate worktree; `test_T3_07` (bench SHA) failed only at baseline and was fixed by the Gate I re-run. No failure was introduced by RUN-000 infrastructure.

## Category a — artifacts of the legacy Round 2–4 plan not yet built (18)
- test_T1_F05_03
- test_T1_F06_02
- test_T1_F06_04
- test_T1_F06_05
- test_T1_F07_02
- test_T1_F07_03
- test_T1_F07_04
- test_T1_F07_05
- test_T1_F09_05
- test_T1_F10_05
- test_T3_02
- test_T3_10
- test_T3_11
- test_T3_12
- test_T3_13
- test_T3_14
- test_T4_03
- test_T4_04

## Category b — real checks failing on existing artifacts (7 tests, 4 causes)
- T1_F01_05, T3_01, T4_01: PLAN_AND_LOG.md Round 1 / Step 1.5 Role Attribution credits Neon with execution -> T-013
- T1_F03_04: paper phrase 'with an unspecified $m_0(n)$' (Prop B, general n) -> T-015 (honest scope; do not remove without proof)
- T1_F04_01, T4_02: paper line 434 phi_n expansion sign/coefficients -> T-011 (Judge query + double-check)
- T3_03: test reads r1['constants']['beta0'], JSON has no 'constants' key -> T-012 (test/schema drift)

## Category c — environment (0)

Note: the first gate log kept only the last 25 lines, which cut 2 FAILED ids; `run_gates.ps1` now logs all FAILED/ERROR lines.
