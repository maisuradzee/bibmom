# NOEMA-2026-069 — Georgia 2024 safely managed WASH service-ladder gap

- **Date:** 2026-11-30
- **Status:** preliminary
- **Stream:** NOEMA-2026-009 — Global WASH
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Primary source:** WHO/UNICEF JMP 2025 report, reference year 2024

## Research question

What does the latest WHO/UNICEF JMP 2025 country table show about the difference between at-least-basic and safely managed household drinking-water and sanitation services in Georgia, and which drinking-water component is the binding estimate?

## FACT — Georgia drinking water, 2024

The JMP report's Annex 3 reports the following rounded population coverage:

| Geography | At least basic | Safely managed | Accessible on premises | Available when needed | Free from contamination |
|---|---:|---:|---:|---:|---:|
| Rural | 94% | 41% | 86% | 70% | 41% |
| Urban | >99% | 89% | 99% | 96% | 89% |
| Total | 97% | 71% | 94% | 86% | 71% |

Sources: Annex 3, PDF p.120 (at-least-basic values and population context) and p.121 (safely managed values and components). The report lists Georgia's 2024 population as 3,808 thousand and 61% urban.

## FACT — Georgia sanitation, 2024

Annex 4 p.138 reports at-least-basic sanitation of rural 80%, urban 98%, total 91%; Annex 4 p.139 reports safely managed sanitation of rural 50%, urban 71%, total 63%.

## REPRODUCED RESULT — percentage-point arithmetic

- Drinking water, at-least-basic minus safely managed: rural 53 percentage points, urban greater than 10 points, total 26 points.
- Safely managed drinking-water rural–urban gap: 48 points.
- Safely managed sanitation rural–urban gap: 21 points.
- Sanitation at-least-basic minus safely managed: rural 30 points, urban 27 points, total 28 points.

The urban drinking-water at-least-basic value is printed as greater than 99%; its gap is therefore a strict lower bound, not an exact value. No decimal precision or population count is manufactured from rounded values.

## FACT — JMP method

The JMP estimates the proportions of improved-source users whose water is accessible on premises, available when needed and free from contamination. It multiplies component estimates by the population using improved sources and uses the minimum of the three to estimate safely managed drinking-water services. At-least-basic includes both safely managed and basic service levels. Source: JMP 2025 report, methods, PDF p.108.

## INFERENCE

- The safely managed drinking-water rural–urban gap (48 percentage points) is much larger than the at-least-basic gap (greater than 5 points). The main inequality is therefore not captured by basic access alone.
- The free-from-contamination component is the minimum in the published rural, urban and total estimates; it is the binding component in the JMP estimate for Georgia in 2024.
- The at-least-basic minus safely-managed gap is the basic-only service share. It must not be described as the percentage of households drinking contaminated water.
- The component pattern prioritises investigation of drinking-water quality and continuity, especially in rural areas, but it does not identify a contaminant, source, causal mechanism or local utility.

## HYPOTHESIS

A targeted, rural-first programme that links household service estimates to representative water-quality surveillance, source protection, corrective action and independent verification may close part of the safely-managed gap more effectively than counting new connections alone. This hypothesis requires subnational and operational data.

## INNOVATION — WASH Service-Ladder Bottleneck Register

The prototype stores at-least-basic, safely-managed and each component separately by geography and reference year. Its validator checks the minimum-component rule, preserves censored values such as greater-than-99, calculates percentage-point gaps only within the same source/year/geography, never averages rural/urban values to manufacture the total, and never converts a service gap into contamination prevalence or a health outcome.

## Global context

The same report estimates that in 2024, 2.1 billion people lacked safely managed drinking-water services and 3.4 billion lacked safely managed sanitation services. These are different global indicators and are not added or used as Georgia population estimates.

## Limitations and safety

- This is a modelled national service estimate, not a new household survey or direct laboratory result.
- Percentages are rounded; uncertainty intervals and raw country-year export were not retrieved.
- The component minimum is the binding published estimate, not proof that contamination alone caused the service gap.
- No exact number of people, contaminated households, disease burden or local operator performance is calculated.
- No household microdata, personal data, health records or exact site coordinates are included.
- The global 2.1 billion and 3.4 billion counts have different indicators and must not be combined.

## Source

WHO/UNICEF Joint Monitoring Programme, *Progress on household drinking-water, sanitation and hygiene 2000–2024: Special focus on inequalities*, published 2025-08-26.
https://www.who.int/publications/i/item/9789240115149
PDF: https://cdn.who.int/media/docs/default-source/wash-documents/wash-coverage/jmp/jmp-2025-wash-households-lowres-launch.pdf?download=true

## Reproduction

    python -m unittest discover -s tests -p 'test_noema009_georgia_jmp_2024.py' -v

## Change history

- 2026-11-30: initial preliminary source-transcribed service-ladder snapshot and validation prototype.
