LOG-ONLY / NON-CANONICAL / EXPLORATORY / DO NOT CITE

# MEMORY — cross-round failure patterns and effective strategies

Updated after each PDCA review. Version 0 (RUN-000).

## Failure patterns inherited from pre-campaign work
- Saddle-point arguments whose global contour step is not proved (Lemma A5) keep reappearing as hidden dependencies; any asymptotic claim must state whether it uses A5 or (H).
- Equality statements copied between analogous theorems (Thm 1 ↔ Thm 6) can silently drop a hypothesis.
- Pre-asymptotic evaluation of leading formulas in tables looks like data; always label (†) and give the exact finite-n value next to it.
- Natural clearing factors overstate denominators; compare against the exact lcm of denominators (WP3.3: almost all observed gcd was clearing slack).
- sympy has no Zeilberger; machine-verified recurrences are certificates of a relation, not proofs of a closed form.
- Result JSONs rewritten by tests after a gate run make SHA checks stale.

## Effective strategies
- Two independent arithmetic routes with bit-for-bit comparison (exact Fraction totals vs term-wise integer sums with divisibility assertions).
- Pre-register gate thresholds before computing; when a registered threshold proves ill-posed, keep the registered result and report the revision.
- Product-kernel reduction (2D → 1D) for positivity of B_{n,m}.
