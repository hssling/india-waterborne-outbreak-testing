# Deviations from the analysis plan

The analysis plan (`docs/ANALYSIS_PLAN.md` v1.0) is frozen at release v0.1.0. Any change after that point is logged here as DEV-n, with the date, what changed, why, and whether any 2022-2025 result had been seen.

Changes made before the freeze (development decisions recorded in the build ledger) are not deviations; the main ones are stated in the plan itself: State from the normalised State column instead of the ID prefix, the GEE in place of a State random intercept, and the definition of `pending`.

## DEV-1 (13 December 2026, before the freeze; no 2022-2025 note coded)

Pre-freeze review (sonnet subagent) findings fixed after the plan's first commit:
- Rule coder: negated sampling ("have not been sent", "could not be collected", "water sampling could not be done", "water was not tested") is now `stated_not_done`; negated contamination ("free from contamination", "not contaminated", "no contamination", "absence of") is satisfactory; "X of Y samples" gives Y samples and X unsatisfactory; "bacteriologically contaminated" is unsatisfactory; "nil" counts as satisfactory only next to coliform, MPN or E. coli (not residual chlorine). Tests added for each; development accuracy unchanged (`water_sampled` 0.988).
- Model: complete cases on cases and deaths (previously missing values became 0 silently), reference level diarrhoeal disease, fallback to an independence working correlation if the exchangeable fit fails.
- State: the 95 outbreaks whose State differs from the prefix State are listed (`outputs/state_prefix_mismatch.csv`) with a sensitivity analysis.
- Plan text: Q2-Q5 denominators and tests, adjudicator blinding, kappa rule for sparse classes, count scoring, no multiplicity adjustment, disease-name rule, delay rule wording.

## DEV-2 (13 December 2026, after validation of the 300; pre-registered correction route)

Validation on the 300 blind-read outbreaks (`outputs/validation_accuracy.csv`, scored against the adjudicated reference) passed for 13 of the 16 fields, including the primary field `water_sampled` (accuracy 0.997, kappa 0.993). Three fields failed a threshold: `clinical_confirmed` (accuracy 0.877), `src_other` (kappa 0.708) and `act_other` (kappa 0.246). As the plan allows, each had its rule corrected once:
- `clinical_confirmed`: negative results worded as "normal (gut) flora", "sterile", "none of the samples", or "no <word> pathogenic organism/bacteria" are read as tested negative; rectal samples and serology samples count as clinical samples; a clause naming both clinical and water samples, a result clause following such a sentence, and a clause naming a clinical organism (hepatitis, cholera, typhoid and the like) with a positive result are read for the clinical field; a clinical sample in a sentence that says samples were sent or collected is pending.
- `src_other`: "contaminated food and water" and "water consumed from" name water as the unspecified source.
- `act_other`: cleaning of tanks, sources, wells or hand pumps in either word order, alternative water supply given or provided, and provision of tankers.

The correction is confined to these three fields: recoding all 8,111 outbreaks changed only `clinical_confirmed` (384 outbreaks), `act_other` (37) and `src_other` (6). The water attribution rules used by the other 13 fields were not changed. Development-set accuracy did not fall (`outputs/dev_accuracy_dev2.csv`). The corrected rules were written after seeing the 300 validation notes, so their scores on those 300 (`outputs/validation_accuracy_300_after_dev2_insample.csv`) are in-sample and are not used as evidence. The three corrected fields are re-validated on a fresh random 100 waterborne outbreaks (seed 3623, 25 per ID year, excluding the 300 and the feasibility weeks) with the same blind reading and blinded adjudication. A field that fails again is reported descriptively only.

## DEV-3 (13 December 2026, after the full analysis; post hoc, prompted by an accuracy review of the draft)

All coding stays as frozen (v0.1.0 plus DEV-2). Added analyses and outputs, each labelled post hoc in the paper:
- Confusion matrices of the frozen rule answers against the adjudicated reference for the categorical fields of the 300 (`outputs/validation_confusion_*.csv`). They show that the rules over-assign "no result stated" to `water_result`: 33 of the 300 against 7 in the reference, including 17 of 117 reference "any unsatisfactory" results (sensitivity for an unsatisfactory result 98/117). The field passed the frozen gate (accuracy 0.900), so it was not recoded; the paper reports the share without a stated result as an upper bound and gives the reference-sample comparison.
- Q4 stratified by disease group (Mantel-Haenszel odds ratio, `outputs/q4_stratified.csv`), because the crude comparison is confounded by disease group.
- The Q5 model refitted with ID year as categories (`outputs/gee_year_categorical.csv`), because the year pattern is not monotonic; the number of State clusters is now written to the model outputs.
- Q1 by State repeated without the 95 State-prefix mismatches (`outputs/table3_sensitivity.csv`). This was promised in plan section 3 and had been omitted; it is not post hoc.
- The disease names in each disease group (`outputs/disease_group_names.csv`).
No 2022-2025 coding rule, threshold or denominator was changed.

## DEV-4 (14 December 2026, after the full analysis; the pre-registered author check, with post hoc additions)

The author checked 60 of the 300 validation outbreaks (seed 3624; plan section 6) and agreed with the adjudicated reference for 55 (`data/author_check_marks.csv`). The five differences (`data/author_check_corrections.csv`), in each of which the author agreed with the blind reader and not with the adjudicator:
- `test_method`, four outbreaks: the note reports E. coli (or "chemical and bacteriological testing") without naming an assay, which the adjudicator had coded `culture`; the author's values are `not_stated` (three) and `other` (one).
- `n_unsatisfactory`, one outbreak (OR/SON/2024/17/776): "Three water samples ... both were H2S positive" is 2, not blank.

Post hoc, results already seen:
- The author's reading (`culture` only when the note names a culture, isolation or growth) was applied to all 21 reference outbreaks the adjudicator had coded `culture`, row by row (`data/author_reading_test_method.csv`; 8 stay `culture`, 11 become `not_stated`, 2 `other`), giving `data/validation_reference_author.csv` (14 of 300 rows changed). Against it the frozen rules score `test_method` accuracy 0.933, kappa 0.891 (passes; 0.977 and 0.963 against the adjudicated reference) and `n_unsatisfactory` 0.897 (one outbreak below the 0.90 threshold; 0.900 before). `outputs/author_check_accuracy.csv`.
- Q3 under the author's reading (`src/wot/coder.py`, `strict_culture=True`, which changes only `test_method`; 245 of 8,111 outbreaks): a test method named for 418 of 2,233 sampled waterborne outbreaks (18.7%), culture for 128 (5.7%), against 562 (25.2%) and 275 (12.3%) under the frozen rules. `outputs/q3_strict_sensitivity.csv`.

The primary coding (v0.1.0 + DEV-2) is unchanged (`outputs/outbreaks_coded.csv` is byte-identical when recoded); the validation is still scored against the adjudicated reference as pre-registered. The paper reports the author-adjudicator differences, the rescored accuracy and the stricter Q3 figure beside the primary one. `n_unsatisfactory` feeds only the descriptive pooled-sample share.
