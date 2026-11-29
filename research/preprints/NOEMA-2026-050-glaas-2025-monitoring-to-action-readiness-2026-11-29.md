# NOEMA-2026-050 — GLAAS 2024/2025: monitoring, surveillance and accountability gaps

- **Study ID:** NOEMA-2026-050
- **Portfolio stream:** NOEMA-2026-009 (global WASH)
- **Date:** 2026-11-29
- **Status:** preliminary; not independently peer-reviewed
- **Evidence snapshot:** `data/noema-009/glaas-2025-system-readiness.json`
- **Schema:** `data/noema-009/glaas-2025-system-readiness.schema.json`
- **Validator:** `noema_core/glaas_readiness.py`
- **Test:** `tests/test_noema009_glaas_2025_system_readiness.py`

## Research question

What weaknesses are visible across national WASH monitoring, independent drinking-water surveillance, public reporting, regulatory enforcement and decision use in the GLAAS 2024/2025 country survey, and how can they be described without treating different question denominators as one sequential funnel or interpreting country self-reports as population outcomes?

## Human benefit and priority

The GLAAS survey covers 105 countries and territories representing 5 billion people (62% of the world population); Georgia is listed as a participant. Better separation of monitoring, surveillance, reporting, enforcement and resource-allocation evidence could help governments and partners identify where operational support is needed. This report does **not** estimate the health benefit of any intervention or Georgia's national performance.

## Evidence classification

### FACT

The pinned WHO/UNICEF *State of systems for drinking-water, sanitation and hygiene — Global update 2025* reports 105 participating countries and territories, representing 62% of the world's population, and 21 development-partner survey submissions. Georgia is listed among the participating countries. The report explicitly states that not every participant answered every question; denominators therefore vary across analyses.

Selected country-survey results are stored with their reported numerator, denominator, rounded percentage and printed report page in the evidence snapshot:

| Survey measure | Reported share | Numerator / denominator |
|---|---:|---:|
| Defined national WASH monitoring indicators | 75% | 76 / 101 |
| Process to regularly monitor indicators and include results in reviews | 61% | 46 / 76 |
| Subnational data consolidated nationally for one or more indicators | 84% | 65 / 77 |
| Drinking-water data used for most planning/sector-review decisions | 69% | 68 / 99 |
| WASH data used for most resource-allocation decisions | 60% | 60 / 100 |
| Urban drinking-water surveillance performed at 95–100% of required frequency | 21% | 21 / 102 |
| Publicly accessible urban drinking-water quality reports | 43% | 40 / 94 |
| Urban regulators fully enforce planning/action for non-compliance | 61% | 57 / 94 |
| At least 75% of needed human resources available for drinking-water regulation | 24% | 23 / 95 |
| Urban water safety plans included in policies/regulations | 79% | 81 / 103 |
| Rural water safety plans included in policies/regulations | 75% | 76 / 102 |
| National WASH management information system reported | 71% | 71 / 100 |
| Drinking-water quality data included among countries with an MIS | 85% | 60 / 71 |
| Health-care-facility WASH data collected through an MIS | 62% | 43 / 69 |
| Joint sector review conducted | 73% | 73 / 100 |
| Joint sector review at least every two years, among JSR countries | 60% | 44 / 73 |
| Joint sector review held ad hoc, among JSR countries | 32% | 23 / 73 |

The report describes a quality-assurance process in which submissions are checked for missing data and internal/external inconsistencies, then shared with country focal points for review. It reports a median of seven government ministries/institutions and two nongovernmental entities involved per country in the validation process.

### REPRODUCED RESULT

No underlying GLAAS country dataset was downloaded or re-analysed in this run. The repository validator only checks that each transcribed reported percentage is consistent with its published numerator and denominator using conventional half-up rounding. Passing this software check is **not** an independent reproduction of the WHO survey.

### INFERENCE

The report documents uneven capacity across distinct WASH system functions. For example, the survey reports national indicator frameworks in many responding countries, while only 21% of respondents reported urban drinking-water surveillance at 95–100% of the required frequency and 43% reported publicly accessible urban drinking-water quality reports. These are different questions with different denominators; the differences are **not** a conversion rate, a common-country funnel, or proof that monitoring caused or failed to cause a particular outcome.

The 61% regulatory-enforcement result is also a country-reported institutional measure, not a count of violations resolved or people protected.

### HYPOTHESIS

A denominator-aware country action-readiness matrix that links each indicator to a specific question, reporting period, responsible institution, action record and verification status may help identify actionable gaps without producing misleading composite scores or country rankings.

### UNTESTED IDEA

Once reuse terms and the official data dictionary are confirmed, a reproducible Georgia-only extraction could compare GLAAS responses with NEA/NFA monitoring and regulatory records. This requires explicit alignment of question definitions, reporting periods and institutional scope before any comparison.

## Methodology

1. Pin the WHO/UNICEF 2025 global report PDF as the primary snapshot; use the live GLAAS portal only as a discovery/cross-check source because its online results may change after country data updates.
2. Transcribe only published numerator/denominator/percentage triplets and the report's printed page numbers.
3. Validate each percentage as `floor(100 × numerator / denominator + 0.5)`.
4. Keep each survey question's denominator and respondent scope separate. The joint-sector-review frequency indicators use the subset of countries that reported conducting a review.
5. Record Georgia's participation only. Do not infer any Georgian response value from the participation list.
6. Inspect the openwashdata GLAAS package metadata at commit `02c53691894382141f4abeee2d45de0fbf0d5317` as a data-access lead only. Do not copy the underlying WHO dataset while reuse terms remain unconfirmed.

## Innovation: WASH Action Evidence Matrix

The prototype stores each indicator as an independent evidence cell with:

- cycle and source revision;
- question scope and respondent denominator;
- numerator, denominator and reported rounded share;
- report page and source identifier;
- self-reported evidence type;
- explicit flags preventing population interpretation, cross-indicator aggregation, cross-cycle comparison, country ranking and causal inference.

The intended future matrix separates policy/plan, monitoring indicators, data collection/consolidation, independent surveillance, public reporting, enforcement, decision use, and resourcing. It does not calculate a single readiness score.

## Data provenance and licensing

- The GLAAS 2024/2025 report is available under CC BY-NC-SA 3.0 IGO. This repository contains paraphrased facts and metadata, not copied tables or figures.
- The live GLAAS portal notes that online results may differ slightly from the report as country data are added or modified. The report PDF is therefore the pinned source for this snapshot.
- The openwashdata R package declares CC BY 4.0 and reports a 259,546-row, 121-variable package snapshot pulled on 2026-11-13 from WHO's public xMart GLAAS view. This is third-party package metadata; it does not establish the reuse terms for the underlying WHO data. No raw rows or data files were copied.
- The raw GLAAS country dataset, codebook and an authoritative data-reuse determination have not been obtained by NOEMA. No raw-data SHA-256 is available.

## Limitations and risks

- GLAAS is a country survey; values are self-reported and not a direct audit of every utility or service area.
- The sample size varies by question. Missing answers are not zero and cannot be interpreted as safe or unsafe.
- The 105 participants do not represent every country; 62% is the report's stated population coverage, not a claim of complete global coverage.
- Urban/rural definitions and institutional arrangements can differ nationally.
- The dynamic portal may be updated after the pinned report.
- The third-party package's declared code/data package licence is not treated as conclusive permission to redistribute the underlying WHO source data.
- Georgia participation is confirmed, but no Georgian country-response value was extracted or independently reproduced.
- No population-level exposure, health outcome, causal effect, country ranking or composite WASH score is estimated.

## Next steps

1. Obtain the official GLAAS country dataset, data dictionary and reuse terms; record file size, SHA-256, source revision and extraction date.
2. Inspect the source's `IsComparable_2024`/cycle comparability flags and exact question wording before any trend analysis.
3. Extract Georgia-only response values only after the source and reuse checks pass; keep them separate from NEA/NFA operational records until scope and reporting periods align.
4. Add responsible actor, corrective action, closure time and independent verification only where an authorised public record supports them.

## References

1. World Health Organization & UNICEF. (2026-01-26). *State of systems for drinking-water, sanitation and hygiene — Global update 2025*. GLAAS 2024/2025 cycle. https://cdn.who.int/media/docs/default-source/wash-documents/glaas/glaas-2024-2025/en_who-unicef-state-of-systems-for-drinking-water--sanitation-and-hygiene---un-water-glaas-global-update-2025_final.pdf. Licence: CC BY-NC-SA 3.0 IGO.
2. World Health Organization. (2026). *GLAAS 2024/2025 report key findings* (dynamic portal). https://glaas.who.int/glaas/key-findings/glaas-2024-2025-report-key-findings.
3. World Health Organization. (2024-02-15). *Guidelines for drinking-water quality: small supplies*. https://www.who.int/publications/i/item/9789240088740.
4. Setty, K. et al. (2018). Assessing operational performance benefits of a Water Safety Plan implemented in Southwestern France. *Environmental Health Review*. https://doi.org/10.1177/1757913918787846.
5. openwashdata. (2026-11-13). *glaas* R data package, version 0.3.0, commit 02c53691894382141f4abeee2d45de0fbf0d5317. https://github.com/openwashdata/glaas.

## Reproducibility

Run:

```bash
python scripts/research/validate_glaas_2025_system_readiness.py
python -m unittest tests.test_noema009_glaas_2025_system_readiness -v
```

The validator checks the public snapshot only; it does not download WHO data or claim a source-data reproduction.
