# NOEMA-2026-047 — Accessible warning-to-action assessment contract

- **ID:** NOEMA-2026-047
- **Status:** preliminary
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence status:** FACT / REPRODUCED RESULT (synthetic software validation only) / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Can early-warning systems measure whether messages are reachable, understandable and actionable across channel-language-format combinations without collecting person-level disability, migration or movement histories?

## Human benefit and priority

People who are temporarily present, moving between locations, displaced, or unable to move because of poverty, disability or insecurity can be missed by warning systems designed around a static, homogeneous audience. A practical measurement contract can help authorities and community partners detect inaccessible channels, untranslated messages and infeasible protective actions before a real emergency. This is a high human-benefit design priority, but no Georgian pilot effect has yet been measured.

## Summary

UNDRR, WMO, IFRC and ITU's 2026 operational guidance treats human mobility as a persistent feature of disaster risk and includes people who may be temporarily present or unable to move. A 2025 peer-reviewed review identifies barriers including delayed multilingual information, inaccessible channels, inaccurate translations, agency capacity and trust. NOEMA has implemented a synthetic-only, aggregate accessibility assessment contract that keeps human receipt, comprehension and action-feasibility denominators separate. It contains no person-level disability, migration or movement data.

## Source facts

- **FACT — UNDRR/WMO/IFRC/ITU 2026:** the operational guidance says mobile populations include people moving through routes, workplaces and transit hubs, as well as people who may be unable to move because of poverty, disability or insecurity. It frames inclusion as strengthening the existing multi-hazard warning system, not creating a separate system.
- **FACT — peer-reviewed review (2025):** Villarreal, MacPherson-Krutsky and Painter's *Barriers and best practices for inclusive emergency alerts and warnings* (International Journal of Disaster Risk Reduction, 125, 105581; DOI 10.1016/j.ijdrr.2025.105581) synthesizes barriers involving agency capacity, delays or gaps in multiple languages, inaccessible channels, inaccurate translation, trust and hazard familiarity. Its recommendations include multiple channels, plain language, meaning-preserving translation, community partners and language-access plans.
- **FACT — UNDRR 2023 Global Survey:** 6,342 responses from 132 countries; the published summary reports limited progress in disability inclusion over the preceding decade. It reports 11% awareness of national DRR plans and 14% of subnational plans, only 8% saying local DRR plans addressed specific disability needs, and 86% reporting no participation in community-level DRR planning. These are survey-reported global inclusion signals, not Georgia-specific estimates or measurements of a specific warning event or causal warning effectiveness.
- **FACT — scope limit:** the 2025 peer-reviewed review focuses on emergency alerting in the United States. Its barriers are relevant design hypotheses for Georgia, not direct estimates of Georgian prevalence or agency capability.

## Prototype and method

The new schema and validator represent an assessment cell by:
- coarse area and warning-event reference;
- channel;
- language or sign-language code;
- message format;
- separate survey denominators for human receipt, comprehension and action feasibility.

The prototype deliberately excludes direct identifiers, person-level disability/mobility/migration status, exact coordinates, raw message content and movement histories. Observed aggregate records require both data-controller and privacy-review approval. These approval booleans are caller-attested metadata; the prototype does not authenticate reviewers or approval evidence. Every non-zero count below the configured minimum is rejected, not only the completed-response total. The minimum size of 10 is only an engineering suppression floor; it is not a legal safe harbor or a guarantee against re-identification.

## REPRODUCED RESULT — software validation only

A synthetic fixture passes the closed JSON Schema and validator. The code calculates cell-level receipt, comprehension and action-feasibility rates with distinct denominator labels and does not pool unlike cells. Mutation tests reject sensitive fields, small cells, inconsistent counts, duplicate channel-language-format cells, unapproved observed aggregates and non-UTC timestamps.

This is not an observed pilot, a survey result, an operational alert-delivery test or evidence of improved protective behaviour.

## INFERENCE

A single “alert sent” or “alert delivered” metric is insufficient to establish that a person received, understood or could act on a warning. Accessibility must be evaluated across the actual channel, language and format used, and feasibility must remain separate from comprehension.

## HYPOTHESIS

If authorities and representative community organizations co-design and test warnings across channel-language-format combinations before hazard seasons, then the system can reduce avoidable accessibility failures and improve the share of affected people who can understand and act on warnings. This remains untested in Georgia.

## UNTESTED IDEA

Pilot the contract with a Georgian municipality or river-basin warning authority and representative organizations of persons with disabilities, language communities and mobile populations. Publish only disclosure-reviewed aggregates; keep the official warning authority and source message unchanged.

## Innovation and safety

The prototype is a measurement layer, not an alert issuer. It must not delay official warnings, automatically translate high-consequence instructions without human review, infer a person's disability or migration status, or track movement. Accessible formats and translations should be co-designed and tested with affected communities. The schema is intentionally synthetic until data-controller and privacy review are complete.

## Limitations

- No Georgian accessible-warning event dataset or field pilot was available.
- UNDRR operational guidance is implementation guidance, not an effect-size study.
- The peer-reviewed 2025 review is U.S.-focused; external validity to Georgia is untested.
- The UNDRR 2023 survey measures disability inclusion broadly and does not by itself establish warning receipt or action outcomes.
- Self-reported comprehension and feasibility are not independently verified protective behaviour.
- Small-cell suppression alone does not eliminate re-identification risk; geography, repeated releases and auxiliary data must also be reviewed.
- Approval booleans are caller-attested and are not cryptographically authenticated by this prototype.
- The prototype does not establish causal effects or a national ranking.

## Next steps

1. Obtain a privacy-reviewed, aggregate Georgian warning-event pilot dataset.
2. Co-design channel-language-format combinations with local representative organizations and mobile-population support groups.
3. Pre-register separate denominators for endpoint delivery, human receipt, comprehension, action feasibility, self-reported action and independently verified action.
4. Evaluate nonresponse, sampling frame coverage, language access, trust and feasible evacuation/shelter options.
5. Conduct independent accessibility and privacy review before any observed record is released.

## Sources

1. UNDRR, WMO, IFRC and ITU. (2026). *Early Warning Systems for Mobile Populations: Operational Guidance*. https://www.undrr.org/publication/documents-and-publications/early-warning-systems-mobile-populations-operational
2. Villarreal, M., MacPherson-Krutsky, C., & Painter, M. A. (2025). *Barriers and best practices for inclusive emergency alerts and warnings*. International Journal of Disaster Risk Reduction, 125, 105581. https://doi.org/10.1016/j.ijdrr.2025.105581
3. UNDRR. (2023). *2023 Global Survey Report on Persons with Disabilities and Disasters*. https://www.undrr.org/report/2023-gobal-survey-report-on-persons-with-disabilities-and-disasters
4. UNDRR et al. (2023). *Inclusive early warning early action: checklist and implementation guide*. https://www.undrr.org/publication/documents-and-publications/inclusive-early-warning-early-action-checklist-and-0

## Verification status

- Primary UNDRR operational guidance reviewed: PASS.
- Peer-reviewed 2025 review metadata and abstract reviewed: PASS.
- Global disability survey scope reviewed: PASS.
- Synthetic schema and validator: added; CI pending.
- Georgian operational pilot and independent review: pending.
- Publication status: Preliminary; not Published.
