# NOEMA-2026-044 — MHEWS capability and WRP warning-action evidence: a cross-level comparability gate

- **ID:** NOEMA-2026-044
- **Status:** preliminary
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence status:** FACT / REPRODUCED RESULT (metadata gate only) / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Can the UNDRR/WMO 2026 country-level multi-hazard early-warning capability snapshot be joined to the Lloyd's Register Foundation 2026 World Risk Poll warning-action aggregates to estimate whether stronger national systems correspond to a greater ability of affected adults to act?

## Human benefit

A defensible answer could help governments and funders distinguish national system capability from whether people actually receive, understand and can act on warnings. An invalid cross-level join could produce misleading country rankings or falsely imply that system capability has been shown to protect individual households.

## Source facts

- **FACT — MHEWS 2026:** UNDRR/WMO report that 136 countries reported some MHEWS capability as of August 2026. The source page reports 64 countries with all four pillars and marginal counts of 72, 102, 123 and 111 across the four pillars. The 64/136 ratio is a country-level capability ratio, not population coverage or alert receipt.
- **FACT — WRP 2026 report:** the LRF World Risk Poll 2026 warning-action report uses 2025 fieldwork across 140 countries and territories, with 143,459 respondents overall. The frozen NOEMA reproduction has a warning-question base of 24,249 and a warned-action base of 16,996.
- **FACT — WRP result unit:** the current frozen NOEMA result contains global and country-income-group aggregates. The publisher's public microdata contains country codes, but this run did not derive country-level action estimates.
- **FACT — source access:** the MHEWS page links an Appendix C country mapping, but its file bytes and country rows were not retrieved in this run.

## Method

The bridge compares metadata before allowing a join. Required conditions are:

1. both inputs are country-row datasets, not global aggregates;
2. both have verified ISO3 country keys and the same fingerprinted country set;
3. reference-period labels match;
4. hazard scope is harmonized;
5. both sources identify population frames, denominators, aggregation methods, uncertainty methods and provenance.

The evaluator never authorizes a causal claim or individual-level ecological inference. A passing result would only authorize a descriptive country-level association candidate.

## Result

**REPRODUCED RESULT — software/metadata validation only:** the current MHEWS and WRP records are blocked as non-comparable. The deterministic gate reports:

- `AGGREGATION_LEVEL_NOT_COUNTRY_ROWS`
- `COUNTRY_LEVEL_ROWS_UNAVAILABLE`
- `COUNTRY_KEY_UNVERIFIED`
- `COUNTRY_SET_FINGERPRINT_UNVERIFIED`
- `NON_COUNTRY_ANALYSIS_UNIT`
- `UNIT_OF_ANALYSIS_MISMATCH`
- `AGGREGATION_LEVEL_MISMATCH`
- `REFERENCE_PERIOD_MISMATCH`
- `HAZARD_SCOPE_MISMATCH`

No correlation, country ranking, population estimate or causal effect is computed. The gate's positive synthetic fixture is only a software validation case, not empirical evidence.

## Interpretation

**INFERENCE:** the global capability and warning-action publications answer different questions at different units. MHEWS counts national system capabilities; WRP reports retrospective, self-reported action among adults who experienced disasters. Combining the published global aggregates would be an ecological and denominator error.

**HYPOTHESIS:** after retrieving country-level MHEWS rows and deriving country-level WRP estimates with survey weights and design-based uncertainty, a carefully harmonized descriptive association may be estimable. This would still not establish that system capability caused an individual to act.

## Limitations

- The MHEWS country mapping file was not retrieved; the frozen snapshot has only global country counts.
- No country-level WRP action estimates were generated in this run.
- The MHEWS snapshot is as of August 2026; WRP fieldwork was in 2025.
- Hazard definitions and population frames differ.
- The WRP Georgia warning-question base is 99, below the publisher's stated n>=100 country-ranking threshold; no Georgia national effectiveness estimate is inferred.
- No respondent-level data, identifiers or private records are committed to this repository.
- The current result is a comparability audit, not an independent survey or a causal analysis.

## Next steps

1. Retrieve and hash the official MHEWS Appendix C country mapping or a versioned Sendai Framework Monitor export.
2. Derive WRP country-level weighted action estimates from the publisher's public microdata, retaining unweighted bases and design-based uncertainty.
3. Harmonize ISO3 keys, country sets, reference periods and hazard definitions.
4. Preserve a descriptive-only claim ceiling and suppress/flag country estimates below the publisher's minimum base.

## Sources

1. UNDRR. (2026-11-11). *Global Status of Multi-Hazard Early Warning Systems 2026*. https://www.undrr.org/reports/global-status-mhews-2026
2. WMO. (2026-11-11). *Global Status of Multi-Hazard Early Warning Systems 2026*. https://wmo.int/resources/publication-series/global-status-of-multi-hazard-early-warning-systems/gsmhews-2026
3. UNDRR. (2026-10-13). *Bridging the early warning to action gap requires building resilience at home*. https://www.undrr.org/implementing-sendai-framework/bridging-the-early-warning-to-action-gap-requires-building-resilience-at-home
4. Lloyd's Register Foundation. (2026-10-13). *From alert to agency: What turns warnings into action?* DOI: 10.60743/yx1k-t541. https://doi.org/10.60743/yx1k-t541
5. Lloyd's Register Foundation. *World Risk Poll Data* (public repository; CC BY-SA 4.0). https://github.com/lrfoundation/world_risk_poll_data

## Verification status

- Source metadata crosswalk: PASS.
- Current pair correctly blocked: PASS.
- Synthetic aligned-country metadata case accepted only as descriptive candidate: software validation only.
- JSON Schema and frozen gate reproduction: pending CI.
- Country-level empirical join and independent review: pending.


## Run84 follow-up — WRP country rows now derived, MHEWS join still blocked

Run83's frozen bridge assessment recorded that WRP country-level warning/action rows had not yet been derived. Run84 has now produced a separate aggregate-only WRP 2025 country dataset in NOEMA-2026-045: 93 countries meet the publisher's warning base n>=100, and 55 also meet NOEMA's action base n>=100 suppression rule. Georgia's warning base is 99 and is omitted.

This does not unblock the MHEWS comparison. The UNDRR/WMO Appendix C country rows, exact bytes/hash, compatible reference period and hazard-scope crosswalk are still missing. The Run83 bridge JSON remains a historical frozen snapshot; no country-level join, association or causal claim is made in Run84.
