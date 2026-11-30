# NOEMA-2026-080 — WASH FIT implementation evidence: systematic review update (2025)

**Status:** Preliminary  
**Date:** 2026-11-30  
**Portfolio:** NOEMA-2026-009 (global WASH inequality and monitoring-to-action)  
**Evidence snapshot:** `data/noema-009/wash-fit-2025-systematic-review-evidence.json`

## Research question

What does the 2025 systematic review establish about WASH FIT implementation outputs, outcomes and impacts, and what evidence should a Georgian facility-level pilot collect before claiming effectiveness?

## Discovery

The review included 24 articles representing 31 implementation studies across 20 countries. Study designs were 17 case studies, 8 cross-sectional studies and 6 quasi-experimental studies. Facility sample sizes ranged from 1 to 256; 17 studies reported at least ten facilities.

The evidence-reporting gap is more important than a simple adoption count:

- 23/31 studies reported quantitative service outputs.
- Only 9/31 reported longitudinal output changes.
- 6/31 reported quantitative outcomes.
- No study directly measured impacts.
- No study evaluated WASH FIT against a rigorous control group.

The review concluded that evidence was insufficient to evaluate WASH FIT effectiveness. The 9 longitudinal studies all reported beneficial output changes, but none compared progress against a control group; secular trends and other co-interventions remain plausible explanations.

## Methods and scope

Lineberger et al. searched PubMed and Scopus on 13 February 2024 and the WHO/UNICEF-curated washinhcf.org repository on 6 February 2024. Eligible reports described at least one WASH FIT implementation step in a health-care facility in a low- or middle-income country, were published from 2017 onward and were written in English, French or Spanish. The review followed PRISMA reporting guidance and used narrative synthesis because the data were insufficient for meta-analysis.

The authors report that one author screened all articles and one author extracted the included studies after two authors piloted the extraction form on five studies. The 31 synthesis units comprise 24 articles, including one WHO report whose eight eligible country case studies were counted separately; these figures must not be added as 24 + 8.

All included implementation and data collection occurred before 2022, so the included studies used the first WASH FIT edition. The review therefore does not evaluate the effectiveness of the 2022 second edition's updated assessment package, climate-resilience and equity/inclusion features.

## Evidence classification

- **FACT:** 23/31 studies reported quantitative outputs; 9/31 reported longitudinal output changes; 6/31 reported quantitative outcomes; zero directly measured impacts; zero used a rigorous control group.
- **REPRODUCED RESULT:** The derived shares are 74.1935%, 29.0323%, 19.3548% and 54.8387% (17/31 studies with ten or more facilities). The frozen script reproduces these from the published counts.
- **INFERENCE:** A Georgia WASH FIT pilot should measure repeated, domain-specific service outputs and predefine comparison/attribution strategy; one-off assessment scores are not enough to estimate programme effect.
- **HYPOTHESIS:** A well-supported, repeated WASH FIT improvement cycle may improve service outputs, but its incremental effect over secular trends and parallel infection-prevention programmes is unknown.
- **UNTESTED IDEA:** A privacy-preserving logic-model evidence contract can keep inputs, activities, outputs, outcomes and impacts separate and enforce evidence provenance before any causal interpretation.

## Innovation — WASH FIT evaluation evidence contract v0.1

Added a closed JSON Schema for future authorised aggregate observations. It separates five logic-model stages, records WASH FIT edition, service domain, assessment period, source hash, method version, reuse/authorization status and evaluation design. It prohibits patient-level data, direct identifiers, facility names and exact coordinates. An observed aggregate is rejected unless data rights and authorization are marked approved. A causal interpretation cannot be marked reviewed unless independent review is recorded as completed.

The contract is a schema prototype only. Tests use an in-memory synthetic example; no real facility or patient data were accessed, created or uploaded. The schema does not itself establish causality or replace ethics review, clinical surveillance definitions, independent statistical review or national health-authority approval.

## Limitations

1. The review covers low- and middle-income country implementations; it does not establish a Georgia-specific WASH FIT effect or prove that Georgia was represented in the included studies.
2. Most included studies were case studies or cross-sectional; only six were quasi-experimental.
3. A single author screened and extracted the studies, which may introduce selection/extraction error.
4. Search dates are February 2024; later implementation evidence may not be included.
5. All included studies used the first edition, so the 2022 second edition remains unevaluated by this review.
6. Output changes are not patient outcomes; no study directly measured impact and no rigorous control group was used.
7. The review's narrative synthesis does not provide a pooled causal effect.
8. No Georgia HMIS, infection-surveillance, facility registry or WASH FIT assessment data were joined.
9. This is a research synthesis and software contract, not a clinical recommendation or facility ranking.

## Sources

1. Lineberger H, Cronk R, Kpodzro S, Salzberg A, Anderson DM. (2025). Does WASH FIT Improve Water, Sanitation, and Hygiene and Related Health Impacts in Healthcare Facilities? A Systematic Review. *International Journal of Environmental Research and Public Health*, 22(5), 708. DOI: 10.3390/ijerph22050708. [PubMed](https://pubmed.ncbi.nlm.nih.gov/40427824/) · [Full text](https://www.mdpi.com/1660-4601/22/5/708). CC BY 4.0.
2. WHO/UNICEF (2022). *WASH FIT: A practical guide for improving quality of care through water, sanitation and hygiene in health care facilities*, second edition. [WHO publication](https://www.who.int/publications-detail-redirect/9789240043237). CC BY-NC-SA 3.0 IGO; only bibliographic metadata and original summary are used here.

No article text, figures, images, full tables or supplementary files are copied into this repository.
