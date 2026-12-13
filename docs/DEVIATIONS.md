# Deviations from the analysis plan

The analysis plan (`docs/ANALYSIS_PLAN.md` v1.0) is frozen at release v0.1.0. Any change after that point is logged here as DEV-n, with the date, what changed, why, and whether any 2022-2025 result had been seen.

Changes made before the freeze (development decisions recorded in the build ledger) are not deviations; the main ones are stated in the plan itself: State from the normalised State column instead of the ID prefix, the GEE in place of a State random intercept, and the definition of `pending`.

## DEV-1 (13 December 2026, before the freeze; no 2022-2025 note coded)

Pre-freeze review (sonnet subagent) findings fixed after the plan's first commit:
- Rule coder: negated sampling ("have not been sent", "could not be collected", "water sampling could not be done", "water was not tested") is now `stated_not_done`; negated contamination ("free from contamination", "not contaminated", "no contamination", "absence of") is satisfactory; "X of Y samples" gives Y samples and X unsatisfactory; "bacteriologically contaminated" is unsatisfactory; "nil" counts as satisfactory only next to coliform, MPN or E. coli (not residual chlorine). Tests added for each; development accuracy unchanged (`water_sampled` 0.988).
- Model: complete cases on cases and deaths (previously missing values became 0 silently), reference level diarrhoeal disease, fallback to an independence working correlation if the exchangeable fit fails.
- State: the 95 outbreaks whose State differs from the prefix State are listed (`outputs/state_prefix_mismatch.csv`) with a sensitivity analysis.
- Plan text: Q2-Q5 denominators and tests, adjudicator blinding, kappa rule for sparse classes, count scoring, no multiplicity adjustment, disease-name rule, delay rule wording.
