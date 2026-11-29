# NOEMA-2026-070 — Georgia safely managed sanitation trend and rural–urban estimate reversal, 2015–2024

- **Date:** 2026-11-30
- **Status:** preliminary
- **Stream:** NOEMA-2026-009 — Global WASH
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Geography:** Georgia
- **Reference years:** 2015 and 2024
- **Evidence:** source-transcribed national estimates and deterministic percentage-point arithmetic; no household or operational microdata

## Research question

What does the WHO/UNICEF JMP 2025 retrospective series show about Georgia's safely managed sanitation estimates between 2015 and 2024, and what can be attributed to real service changes versus data inputs and model estimation?

## Human benefit and priority

Safely managed sanitation requires more than a toilet or sewer connection: excreta must be safely disposed of in situ or transported and treated off-site. Better measurement can help target wastewater treatment, fecal-sludge management and rural sanitation investment. The source estimates are national and do not identify a specific municipality, operator or household.

## FACT — source-reported values

The WHO/UNICEF JMP 2025 report's Annex 4, p.139, reports safely managed sanitation coverage for Georgia as follows:

| Reference year | Rural | Urban | Total |
|---|---:|---:|---:|
| 2015 | 40% | 6% | 21% |
| 2024 | 50% | 71% | 63% |

The same report's Figure 59 lists Georgia among countries with at least a 10 percentage-point increase and shows a 42-point increase in total safely managed sanitation coverage from 2015 to 2024.

The report's Annex 3, p.121, provides a comparator for safely managed drinking water:

| Reference year | Rural | Urban | Total |
|---|---:|---:|---:|
| 2015 | 40% | 83% | 65% |
| 2024 | 41% | 89% | 71% |

These are percentages of population, rounded as printed. The table's total values are retained as published; NOEMA does not recalculate them by averaging rural and urban values.

## FACT — estimation method

WHO's indicator metadata for safely managed sanitation states that the JMP assembles household survey/census and administrative data. Household surveys and censuses provide facility-use, sharing and some emptying information; regulators, ministries, utilities, municipalities and other institutions provide wastewater and fecal-sludge treatment data. The JMP uses separate regression estimates for facility use, sewer/septic connections, wastewater treatment, off-site treatment of on-site waste and safe in-situ disposal. It extrapolates regressions two years beyond the last data point and generally holds estimates constant for up to four years thereafter. The metadata labels the predominant statistics as adjusted and predicted.

This means the 2015 and 2024 values are a retrospective modelled series, not two direct household survey observations. The underlying input data and model-vintage changes are not exposed in the country table.

## REPRODUCED RESULT — source-rounded arithmetic

The deterministic trend validator reproduces:

| Indicator | Rural change | Urban change | Total change |
|---|---:|---:|---:|
| Safely managed sanitation | +10 pp | +65 pp | +42 pp |
| Safely managed drinking water | +1 pp | +6 pp | +6 pp |

For sanitation, the urban-minus-rural difference changes from -34 points in 2015 (rural estimate higher) to +21 points in 2024 (urban estimate higher), a +55-point shift in the source-rounded difference. The drinking-water comparator changes from +43 to +48 points, with no order reversal.

The prototype checks the source values and arithmetic only. It does not estimate confidence intervals or population counts.

## INFERENCE — what the trend does and does not show

- The published estimate shows a large rise in safely managed sanitation coverage, especially in the urban estimate, and a reversal in the rural–urban ordering.
- The change cannot be attributed to sewer construction, wastewater-treatment commissioning, fecal-sludge services, on-site disposal, policy changes or a health effect from this table alone.
- WHO's method includes administrative treatment inputs as well as survey/census inputs and regression/extrapolation. A change in input availability, source revision, model fit or actual services could contribute; the current evidence does not decompose these explanations.
- The national total is not a local utility score and cannot be joined to Bakuriani/Didi Mitarbi or AquaSignal groundwater denominators without compatible geography, period and population scope.

## HYPOTHESIS

The apparent sanitation improvement may be concentrated in urban sewered wastewater treatment and/or improved reporting of treatment performance, while rural non-sewered sanitation remains a distinct bottleneck. This is a testable hypothesis, not a finding. It requires the underlying JMP input series and Georgian administrative data on sewer connection, wastewater generated/collected/treated, fecal-sludge emptying/treatment and safely managed on-site systems.

## INNOVATION — JMP trend-attribution guard

Added a small deterministic validator that:
- accepts only two ordered source years with rural, urban and source-reported total values;
- calculates percentage-point changes and urban-minus-rural differences;
- detects an ordering reversal without asserting its cause;
- checks any publisher-reported total change against the displayed arithmetic;
- preserves the source-reported total rather than recomputing it;
- always labels causal attribution as not established.

The guard is a data-integrity aid, not a causal model, forecast or service-performance classifier.

## Method and reproducibility

- **Source snapshot:** \`data/noema-009/georgia-jmp-sanitation-trend-2015-2024-2026-11-30.json\`
- **Schema:** \`data/noema-009/georgia-jmp-sanitation-trend-2015-2024-2026-11-30.schema.json\`
- **Implementation:** \`noema_core/jmp_sanitation_trend.py\`
- **Tests:** \`tests/test_noema009_georgia_sanitation_trend.py\`
- **Command:** \`python -m unittest discover -s tests -p 'test_noema009_georgia_sanitation_trend.py' -v\`

The report is licensed CC BY-NC-SA 3.0 IGO. This record stores short aggregate facts and original arithmetic with attribution; it does not copy report images or reproduce extended expressive text.

## Limitations and next evidence

1. Obtain a pinned official JMP country-year API/CSV response, exact revision metadata and uncertainty fields.
2. Obtain the country-specific survey and administrative input series used for the sanitation estimates.
3. Obtain comparable Georgian sewer connection, wastewater flow and treatment data by year and urban/rural geography.
4. Obtain fecal-sludge emptying, transport and treatment records, and evidence for safe in-situ disposal.
5. Reconcile model input revisions and the population weights before attributing the apparent rural–urban reversal.
6. Keep health outcomes and local environmental measurements separate unless geography, time and denominators are compatible.

## Conclusion

**FACT:** the 2025 JMP publication reports 21% total safely managed sanitation in 2015 and 63% in 2024, with rural 40%/50% and urban 6%/71%.

**REPRODUCED RESULT:** source-rounded arithmetic gives +42 percentage points in the total and a +55-point shift in the urban-minus-rural difference.

**INFERENCE:** the retrospective estimate shows a pronounced change and an ordering reversal, but the aggregate table does not identify the mechanism.

**HYPOTHESIS:** urban treatment-system changes and/or administrative data updates may explain part of the pattern; this requires input-series evidence.

**UNTESTED IDEA:** a country-year input provenance bridge could separate service change from reporting/model change.

## Sources

1. WHO/UNICEF Joint Monitoring Programme. *Progress on household drinking-water, sanitation and hygiene 2000–2024: Special focus on inequalities*. 2025-08-26. Annex 3 p.120; Annex 4 p.138; Figure 59 p.50. https://cdn.who.int/media/docs/default-source/wash-documents/wash-coverage/jmp/jmp-2025-wash-households-lowres-launch.pdf?download=true
2. World Health Organization. *WASH safely managed sanitation services, population using (%)*, Global Health Observatory Indicator Metadata Registry, IMRID 4820. Publication date not stated on page; accessed 2026-11-30. https://www.who.int/data/gho/indicator-metadata-registry/imr-details/4820

## Change history

- 2026-11-30: initial preliminary trend and estimation-method audit; no causal attribution.
