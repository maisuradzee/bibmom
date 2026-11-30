# NOEMA-2026-047 — Accessible warning-to-action assessment contract

- **ID:** NOEMA-2026-047
- **Status:** preliminary
- **Date:** 2026-11-30
- **Version:** 1.2
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence status:** FACT / REPRODUCED RESULT (synthetic software validation only) / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Can early-warning systems measure whether messages are reachable, understandable and actionable across channel-language-format combinations without collecting person-level disability, migration or movement histories?

## Human benefit and priority

People who are temporarily present, moving between locations, displaced, or unable to move because of poverty, disability or insecurity can be missed by warning systems designed around a static, homogeneous audience. A practical measurement contract can help authorities and community partners detect inaccessible channels, untranslated messages and infeasible protective actions before a real emergency. This is a high human-benefit design priority, but no Georgian pilot effect has yet been measured.

## Summary

UNDRR, WMO, IFRC and ITU's 2026 operational guidance treats human mobility as a persistent feature of disaster risk and includes people who may be temporarily present or unable to move. The 2026 Global Status report records 136 reporting countries and 64 with all four MHEWS pillars (47.1% by arithmetic); this is national capability reporting, not population coverage or warning-to-action effectiveness. NOEMA's Run112 extension adds coarse, source-attributed area-time presence context to the existing synthetic aggregate assessment contract. Run113 corrects the category boundary: presence context describes where/when a warning audience is present; accessibility is represented by channel and format, not by a mobility/disability label. An unassessed context is valid only with `not_assessed` basis and a `NOT-` source reference. Separate human-receipt, comprehension and action-feasibility denominators remain unchanged. No person-level mobility, disability, migration, device or movement data are collected.

## Source facts

- **FACT — UNDRR/WMO/IFRC/ITU 2026:** the operational guidance says mobile populations include people moving through routes, workplaces and transit hubs, as well as people who may be unable to move because of poverty, disability or insecurity. It frames inclusion as strengthening the existing multi-hazard warning system, not creating a separate system.
- **FACT — peer-reviewed review (2025):** Villarreal, MacPherson-Krutsky and Painter's *Barriers and best practices for inclusive emergency alerts and warnings* (International Journal of Disaster Risk Reduction, 125, 105581; DOI 10.1016/j.ijdrr.2025.105581) synthesizes barriers involving agency capacity, delays or gaps in multiple languages, inaccessible channels, inaccurate translation, trust and hazard familiarity. Its recommendations include multiple channels, plain language, meaning-preserving translation, community partners and language-access plans.
- **FACT — UNDRR 2023 Global Survey:** 6,342 responses from 132 countries; the published summary reports limited progress in disability inclusion over the preceding decade. It reports 11% awareness of national DRR plans and 14% of subnational plans, only 8% saying local DRR plans addressed specific disability needs, and 86% reporting no participation in community-level DRR planning. These are survey-reported global inclusion signals, not Georgia-specific estimates or measurements of a specific warning event or causal warning effectiveness.
- **FACT — MHEWS 2026:** UNDRR's 2026 Global Status of Multi-Hazard Early Warning Systems reports 136 countries with MHEWS reporting and 64 countries with all four pillars. The 64/136 ratio is 47.1% by arithmetic. This is country-level capability reporting, not event-level warning receipt, mobile-population coverage or protective-action effectiveness.
- **FACT — scope limit:** the 2025 peer-reviewed review focuses on emergency alerting in the United States. Its barriers are relevant design hypotheses for Georgia, not direct estimates of Georgian prevalence or agency capability.

## Prototype and method

The schema and validator represent an assessment cell by:
- coarse area and warning-event reference;
- channel;
- language or sign-language code;
- message format;
- coarse area-time presence context and its source basis/reference;
- separate survey denominators for human receipt, comprehension and action feasibility.

The prototype deliberately excludes direct identifiers, person-level disability/mobility/migration status, exact coordinates, raw message content, device IDs, raw device logs and movement histories. Presence context is an aggregate area-time setting category (usual resident, temporary presence, transit/service hub, work/school, or not assessed), not an individual status or reason. Accessibility remains represented by the channel and message-format fields. Observed aggregate records require both data-controller and privacy-review approval. These approval booleans are caller-attested metadata; the prototype does not authenticate reviewers or approval evidence. Every non-zero count below the configured minimum is rejected, not only the completed-response total. The minimum size of 10 is only an engineering suppression floor; it is not a legal safe harbor or a guarantee against re-identification.

## Run112 extension — aggregate presence-context dimension

The 2026 UNDRR/WMO/IFRC/ITU guidance explicitly includes both people who are temporarily present or moving through routes, workplaces and transit hubs, and people who may be unable to move because of poverty, disability or insecurity. The existing channel-language-format contract did not carry an explicit aggregate presence-context dimension. Run112 adds:

- `usual_resident_presence`
- `temporary_presence`
- `transit_or_service_hub_presence`
- `work_or_school_presence`
- `not_assessed`

Each cell also requires `presence_context_basis` and `presence_context_source_ref`. Synthetic fixtures must use `synthetic` basis and `SYNTH-` references. Future observed aggregates must use non-synthetic source references and the existing data-controller and privacy-review approvals. A not-assessed context must be explicitly labelled with `not_assessed` basis and a `NOT-` source reference; the system must not infer it. This rule applies to both synthetic and observed aggregate records.

This is a coarse area-time context, not a person-level mobility, disability, migration or health variable. The contract continues to reject exact coordinates, direct identifiers, device IDs, raw device logs and movement histories. It does not use a small-cell threshold as a legal safe harbor. Context-specific aggregates can still create re-identification risk through repeated releases or auxiliary data and therefore require disclosure review.

The updated synthetic fixture contains four separate presence contexts. The derived result keeps all cells separate; it does not pool rates or claim that the synthetic numbers represent Georgia or any real warning event.

## REPRODUCED RESULT — software validation only

A synthetic fixture with four distinct presence contexts passes the closed JSON Schema and validator. The code calculates cell-level receipt, comprehension and action-feasibility rates with distinct denominator labels and does not pool unlike cells or presence contexts. Mutation tests reject sensitive fields, device IDs, raw device logs, unsupported presence categories, synthetic sources presented as observed, small cells, inconsistent counts, duplicate channel-language-format-presence-context cells, unapproved observed aggregates and non-UTC timestamps. A frozen derived JSON snapshot is reproduced in CI.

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

- No Georgian accessible-warning event dataset, mobility-context denominator or field pilot was available.
- The 136/64 MHEWS figures are country-level reporting counts, not the share of people or mobile populations who receive warnings.
- All four presence-context cells in the updated fixture are synthetic; no real mobility, transport, facility or community aggregate was accessed.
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
6. Agree on the presence-context denominator and source basis with local emergency authorities and representative community organizations; do not infer presence from device location or personal status.

## Sources

1. UNDRR, WMO, IFRC and ITU. (2026). *Early Warning Systems for Mobile Populations: Operational Guidance*. https://www.undrr.org/publication/documents-and-publications/early-warning-systems-mobile-populations-operational
2. Villarreal, M., MacPherson-Krutsky, C., & Painter, M. A. (2025). *Barriers and best practices for inclusive emergency alerts and warnings*. International Journal of Disaster Risk Reduction, 125, 105581. https://doi.org/10.1016/j.ijdrr.2025.105581
3. UNDRR. (2023). *2023 Global Survey Report on Persons with Disabilities and Disasters*. https://www.undrr.org/report/2023-gobal-survey-report-on-persons-with-disabilities-and-disasters
4. UNDRR et al. (2023). *Inclusive early warning early action: checklist and implementation guide*. https://www.undrr.org/publication/documents-and-publications/inclusive-early-warning-early-action-checklist-and-0
5. UNDRR. (2026). *2026 Global Status of Multi-Hazard Early Warning Systems*. https://www.undrr.org/early-warnings-for-all/2026-global-status-of-multi-hazard-early-warning-systems

## Verification status

- Primary UNDRR operational guidance reviewed: PASS.
- Peer-reviewed 2025 review metadata and abstract reviewed: PASS.
- Global disability survey scope reviewed: PASS.
- Synthetic schema and validator: added; CI pending.
- Run112 presence-context extension and frozen derived JSON: added; CI pending.
- Georgian operational pilot and independent review: pending.
- Publication status: Preliminary; not Published.


## Run113 correction — separate presence from accessibility

A code/schema audit found that `movement_constraint_accessibility` mixed a person's possible movement constraint with an area-time presence category. That label was removed from the presence-context enum. Accessibility remains represented through channel and message format (for example, sign-language video); the contract does not infer an individual's disability or mobility status.

The synthetic sign-language-video cell now has `presence_context=not_assessed`, `presence_context_basis=not_assessed` and a `NOT-` source reference. The validator previously rejected this valid state for synthetic fixtures because it first required `not_assessed` provenance and then unconditionally required synthetic provenance. The validator now applies one mutually exclusive rule: assessed synthetic contexts use `synthetic/SYNTH-`; observed contexts use approved non-synthetic `SRC-`; unassessed contexts use `not_assessed/NOT-` regardless of fixture type.

**REPRODUCED RESULT:** the updated synthetic fixture and frozen derived JSON are schema-validated and reproduced by the repository's deterministic script and tests. This is software-contract evidence only; no Georgian warning-event or population data were added.
