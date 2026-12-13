# Analysis plan v1.0: Water sampling in India's waterborne outbreak investigations, 2022-2025

Author: Siddalingaiah H S (single author), Shridevi Institute of Medical Sciences and Research Hospital, Tumkur, Karnataka, India. ORCID 0000-0002-4771-8285.

Status: frozen before any 2022-2025 outbreak note is coded. Date: 13 December 2026. Changes after the freeze go to `docs/DEVIATIONS.md`.

## 1. Questions

Primary
- Q1. Of waterborne outbreaks reported in the National Centre for Disease Control (NCDC) weekly outbreak reports with an outbreak ID year of 2022 to 2025, what share record that drinking-water samples were collected?

Secondary
- Q2. Among outbreaks with water sampling, what share report at least one unsatisfactory sample, and what share of reported samples were unsatisfactory where counts are given?
- Q3. How often are the test method and the laboratory named?
- Q4. How often is a pathogen confirmed in clinical samples, and does this differ between outbreaks with and without water sampling?
- Q5. How do Q1 and Q2 vary by State, disease, year and outbreak size?
- Q6. Reporting delay: days from the recorded start date to the reporting date.

The study measures what the reports record, not what was done in the field. An unsatisfactory sample shows contamination of the sampled source, not the route of transmission.

## 2. Source

- NCDC weekly outbreak reports listed at https://ncdc.mohfw.gov.in/includes/WeeklyOutbreaks.php, one PDF per week. Reports from 2017 to 2026 are archived with SHA-256 hashes in `data/pdf_manifest.csv`; the PDFs are not redistributed in the repository.
- Week coverage (`data/week_coverage.csv`): 2022, 2024 and 2025 have all 52 weeks. 2023 lists 49 weeks; week 15 was found by one retry with the plain file name, and weeks 51 and 52 returned HTTPError and are missing. Missing weeks are listed, not imputed.

## 3. Unit, membership and de-duplication

- Unit: one outbreak, identified by its ID (State/District/Year/Week/Serial).
- Membership: the year inside the ID (ID year) is 2022 to 2025. Appearances of a member ID are collected from all reports of 2022 onwards, 2026 reports included, so a late follow-up is not lost.
- State: the State column, normalised to the 36 States and Union Territories (alias table and close match at 0.85); the ID prefix is used only when the column cannot be resolved. This replaces the design's "State from the ID prefix" because prefixes are ambiguous (AP, CH, KT). In 95 of the 8,111 outbreaks (26 waterborne) the resolved State differs from the State most often reported under the same prefix, mostly ambiguous prefixes and run-on rows (`outputs/state_prefix_mismatch.csv`); they keep the State column, are listed in the supplement, and a sensitivity analysis repeats Q1 by State and the model with them excluded.
- An ID with several districts counts once, under the first district, with `multi_district` = 1.
- The combine rule across appearances of one ID: `water_sampled` is `yes` if any appearance says so, otherwise `stated_not_done` if any says so, otherwise `no_mention`; source and action indicators are 1 if any appearance says so; `n_water_samples`, `n_unsatisfactory`, `test_method` and `water_lab_type` come from the appearance with the largest stated `n_water_samples`; `water_result` takes the most informative value across appearances (`any_unsatisfactory`, then `all_satisfactory`, then `pending`, then `no_result_stated`); `clinical_confirmed` takes `positive`, then `tested_negative`, then `pending`, then `not_stated`. Dates, disease of first report and report section come from the first appearance; the disease class uses the latest appearance.
- Reporting delay is computed only where the first appearance is in the current-week section and both dates parse (the design said "first appearance"; late-section entries have no reporting date). Unparseable dates are left blank and their number is reported.

## 4. Disease sets

- Waterborne primary set, by reported disease name: acute diarrhoeal disease (all spellings), cholera, hepatitis A, hepatitis E, acute viral hepatitis or jaundice without a stated non-enteric cause, typhoid or enteric fever, shigellosis, dysentery, gastroenteritis, norovirus.
- A disease name of hepatitis B, C or D alone is `other`, unless hepatitis A or E is also named. Leptospirosis alone is `other`.
- Comparator: food poisoning (including salmonellosis), shown beside the primary set and never in its denominator.
- Everything else: `other`, not analysed. Every distinct disease name is classed by the written rules of this section (`wot.outbreaks.disease_class`), and each name with its class is listed in `data/disease_review.csv`; no name is classed by hand.

## 5. Coded fields

From the table: ID, State, district, disease, cases, deaths, start date, reporting date, status, report year and week, report section (current, late, follow-up).

From the note, by the rule coder (`src/wot/coder.py`), with fixed vocabularies:
- `water_sampled`: `yes`, `no_mention`, `stated_not_done`. No mention is never coded as not done.
- `n_water_samples`, `n_unsatisfactory`: integers or blank.
- `water_result`: `any_unsatisfactory`, `all_satisfactory`, `pending` (the note says the result is awaited or pending), `no_result_stated` (sampled or sent, no result and no "awaited"), `not_applicable` (water not sampled).
- `test_method`: `mpn`, `h2s`, `culture`, `other`, `not_stated`, `not_applicable`.
- `water_lab_type`: `dphl`, `medical_college`, `phed_jal_shakti`, `other`, `not_stated`, `not_applicable`.
- `clinical_confirmed`: `positive`, `tested_negative`, `pending` (patient samples collected or sent, no result), `not_stated`.
- Source indicators (0/1): `src_pipeline`, `src_well_handpump`, `src_open`, `src_tanker`, `src_other`.
- Action indicators (0/1): `act_chlorination`, `act_pipeline_repair`, `act_source_closure`, `act_other`.

## 6. Rule development and validation

- Development: 250 primary-set entries from 2017-2021 reports with an ID year of 2017-2021, 50 per year, seed 3617, labelled by the designer before any rule was written. Development accuracy (`outputs/dev_accuracy.csv`): `water_sampled` 0.988 (kappa 0.975); every other field 0.94 or above. These figures are optimistic because the rules were tuned on the same notes.
- Validation: 300 primary-set outbreaks from 2022-2025, equal per ID year, seed 3622, excluding the four feasibility weeks. A fresh language-model reader (sonnet subagent) codes each note from the written definitions without seeing the rule output. Every rule-reader disagreement is adjudicated by the designer reading the note. Headline: rule accuracy and Cohen's kappa against the adjudicated reference, per field and per indicator; raw rule-reader agreement is also reported. The reader also checks the table fields of the 300 entries, to measure parsing errors.
- Adjudication: for each disagreement the designer sees the note and the two answers labelled A and B in random order, without knowing which came from the rules.
- The author checks 60 entries drawn at random from the 300 in one batched hold; author-adjudicator differences are reported.
- Thresholds: accuracy 0.90 and kappa 0.80 per field. Counts (`n_water_samples`, `n_unsatisfactory`) are scored as exact matches (blank equals blank) on accuracy alone. Where the reference has fewer than 5 entries in the minority class of a field or indicator, kappa is not used and accuracy alone decides; this is flagged. The thresholds are quality gates, not hypothesis tests, so no multiplicity adjustment is made. `water_result` is expected to be the weakest field (pre-freeze review on constructed wording such as MPN counts without a verdict); no rule is changed before validation. A failing field may have its rule corrected once, logged as a deviation, and re-validated on a fresh random sample of 100 (seed 3623) not in the first 300. A field that fails twice is descriptive only: it is reported with its measured error and kept out of models and the abstract. If `water_sampled` fails, the work stops for the author, who decides whether to switch that field to two-pass language-model extraction.

## 7. Analysis

- Proportions with Wilson 95% intervals: Q1 overall, by disease group (diarrhoeal, cholera, hepatitis, typhoid), by ID year, by State; the food poisoning comparator beside it.
- Q2: share with any unsatisfactory sample, with two denominators: outbreaks with a stated result (`any_unsatisfactory` or `all_satisfactory`, the headline) and all outbreaks with water sampling. Pooled share of unsatisfactory samples: total `n_unsatisfactory` over total `n_water_samples` across outbreaks where both counts are given (per sample), with the number of such outbreaks.
- Q3: shares naming a method and naming a laboratory, denominator all outbreaks with water sampling.
- Q4: share with `clinical_confirmed` = `positive` among all primary-set outbreaks (`pending`, `tested_negative` and `not_stated` count as not confirmed), compared between outbreaks with and without water sampling by chi-squared test (2 x 2).
- Q5 bivariate: share with water sampling by disease group, ID year, case band (under 10, 10-49, 50 or more), any death and State (pooled as below), each with a chi-squared test.
- Q5 model: logistic GEE of `water_sampled` = `yes` on disease group, ID year, log(cases + 1) and any death, exchangeable correlation, clustered by State (statsmodels). This replaces the design's State random intercept because lme4 is not installed on the build machine; odds ratios are population-averaged, and the paper says so. Reference levels: diarrhoeal disease and ID year 2022 (year entered as a linear term). Every resolved State is its own cluster (pooling is for display only). Complete cases on cases and deaths; the number excluded is reported. If the exchangeable fit fails or gives non-finite estimates, the model is refitted with an independence working correlation (robust errors) and this is reported.
- Q6: median and interquartile range of reporting delay by ID year, disease group and State (States pooled as below); negative and over-365-day delays are listed and excluded.
- States with fewer than 10 primary-set outbreaks are pooled into one row in State tables and figures. Every State figure shows its number of outbreaks. States are not ranked as good or bad.

## 8. Outputs

- Table 1: outbreaks by ID year and disease set (primary and comparator), cases, deaths, report section.
- Table 2: water sampling, result, method and laboratory by disease group and ID year.
- Table 3: State table (number of outbreaks, share with water sampling, share unsatisfactory; pooled below 10).
- Fig. 1: share with water sampling by State, dot plot with Wilson intervals and counts.
- Fig. 2: reporting delay distribution by ID year.
- Supplementary material: the State-prefix mismatch list, the reader definitions, development and validation accuracy per field, missing weeks, parse audit, de-duplication counts, the reviewed disease-name list, the deviations log.
- Code (MIT) and the extracted outbreak table on GitHub and Zenodo; weekly PDFs are cited by URL and hash.

## What had been seen before registration

- Feasibility read (idea note, 13 December 2026): four weekly reports were read in full: 2022 week 30, 2023 week 30, 2024 week 20 and 2025 week 30. Of 98 waterborne-looking entries, 55 mentioned water samples and 51 of those stated a result. These four weeks are excluded from development and validation and are disclosed in the paper.
- Table fields of all 2017-2026 reports were parsed and counted before the freeze. Outbreaks with an ID year of 2022-2025: 8,111 in all; waterborne 421 (2022), 670 (2023), 1,484 (2024), 991 (2025), total 3,566; food poisoning 1,095; other 3,450. Nine are multi-district; the State resolved from the State column for all.
- Parse audit, 2022-2025 reports: parsed current plus late entries differed from the report's stated total in 22 of 205 reports that state a total (2022: 3, 2023: 3, 2024: 4, 2025: 12). These are listed in the supplement and checked against the validation entries.
- The 2022-2026 notes were stored unread (`data_local/notes_study.parquet`); the rule coder was never run on them, and no note text from those years was printed or tallied before registration, apart from the four feasibility weeks.
- Literature (PubMed, 13 December 2026): national analyses of the IDSP outbreak reports exist for measles 2019-2023 (PMID 42681612) and dengue 2021-2025 (PMID 42609998); cholera outbreaks 2011-2020 were reviewed from literature and reports (PMID 35565133, PMID 31883807). No national audit of water sampling in waterborne outbreak notes was found. Single-outbreak reports only (for example PMID 41629238, PMID 39382492).

## 9. Limits stated in advance

- Report notes vary in length and style by State and year; a short note may omit testing that was done.
- 2023 weeks 51 and 52 are missing.
- The validation reader is a language model; its errors are measured against the designer's adjudication, not against field records.
- Development accuracy is in-sample.

## 10. Ethics

Not applicable: publicly available government documents with no individual data, within the scope of the ICMR 2017 guidelines.
