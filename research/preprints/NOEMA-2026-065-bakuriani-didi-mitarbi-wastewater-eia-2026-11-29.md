# NOEMA-2026-065 — Bakuriani and Didi Mitarbi wastewater EIA: process chronology and public-review evidence

**Date:** 2026-11-29 · **Status:** Preliminary · **Stream:** NOEMA-2026-009 / Global WASH  
**Evidence boundary:** official notice and portal metadata only; the current EIA report's technical contents have not been extracted or reviewed.

## Research question

What can be verified about the current environmental-impact-assessment process for the United Water Supply Company project to build and operate a sewerage system and wastewater treatment plant in Bakuriani and Didi Mitarbi, and what evidence is still needed before assessing environmental or public-health effects?

## Why this matters

A sewerage and treatment project can materially affect sanitation, receiving-water quality and downstream users. The current process has a time-bound public-participation window. This creates a concrete opportunity to ensure that design assumptions and later operating commitments are traceable.

**Priority assessment:** high procedural urgency because a public hearing is scheduled for 29 December 2026 and written comments are accepted through 20 January 2027. The project's actual environmental risk, design adequacy and likely health benefit are **not assessable** from the notice alone.

## Verified process chronology

The official Environmental Assessment Portal's project record lists four procedure events:

| Procedure | Portal status | Status date |
|---|---|---:|
| Scoping | Completed | 2023-10-25 |
| Environmental impact assessment | Terminated | 2024-09-30 |
| Scoping | Terminated | 2023-07-11 |
| Environmental impact assessment | Active | 2026-11-19 |

The portal's related-documents table additionally lists a **deficiency letter no. 2939**, registered on 30 September 2024, the same date as the terminated EIA procedure. Its contents were not extracted, so a causal link between the letter and termination is **unverified**. The portal also lists a 7 July 2023 letter no. 21/5320 on termination of administrative proceedings, a 4 September 2023 scoping public-hearing notice, a 24 October 2023 scoping conclusion no. 584/ს, and the 19 November 2026 EIA public-hearing notice. These are document metadata, not inspected document contents. The active 2026 procedure is not evidence that a permit has already been granted.

The National Environmental Agency (NEA) notice identifies:
- **Applicant:** United Water Supply Company of Georgia LLC.
- **Project:** construction and operation of the sewerage system and wastewater treatment plant.
- **Locations:** Bakuriani and Didi Mitarbi, Borjomi Municipality.
- **Public hearing:** 29 December 2026, 14:00, Bakuriani cinema building.
- **Written comments:** accepted through 20 January 2027 inclusive.
- **Submission route:** NEA, 150 David Aghmashenebeli Avenue, Tbilisi, or eia@mepa.gov.ge; the notice asks email submissions to name the National Environmental Agency as addressee.

## Evidence classification

- **FACT:** the applicant, project description, locations, procedure statuses/dates, hearing date/time/venue and written-comment deadline appear in the official NEA notice and portal record.
- **FACT:** the portal records a prior EIA procedure as terminated on 30 September 2024 and lists a same-day deficiency letter no. 2939. The letter body was not extracted; the relationship between the letter and termination is not established.
- **REPRODUCED RESULT:** the four-event chronology and deadline ordering are encoded in a closed JSON record and checked by deterministic tests. This is reproduction of published metadata, not a reproduction of environmental measurements.
- **INFERENCE:** the same-date deficiency-letter metadata makes retrieval of document no. 2939 a priority, but does not establish that it caused the EIA procedure to terminate. The live public-review period makes document accessibility and a traceable response-to-comments register important for procedural accountability.
- **HYPOTHESIS:** document no. 2939 may explain or relate to the 30 September 2024 EIA status change; this remains untested until the letter is read. Separately, if influent flow or pollutant loads vary substantially between low- and high-occupancy periods, a design assessed only against average flow may understate peak operating requirements. This must be tested from local population-equivalent, flow and load series.
- **UNTESTED IDEA:** an EIA-to-operations evidence ledger could map each approved commitment to a responsible operator, monitoring variable, sampling frequency, limit source, public evidence and post-commissioning verification.

## Peer-reviewed context — not a local finding

Pasciucco, Pecorini and Iannelli's study of three full-scale wastewater treatment plants in an Italian tourist area found higher environmental impacts under high-season loading than low-season loading in the studied plants. The authors also report sensitivity to plant size and operational conditions. This supports asking for seasonally disaggregated design and monitoring evidence; it does **not** establish that Bakuriani or Didi Mitarbi has a seasonal overload or that the same effect size applies in Georgia.

Citation: Pasciucco, F., Pecorini, I. & Iannelli, R. (2023). “A comparative LCA of three WWTPs in a tourist area: Effects of seasonal loading rate variations.” *Science of the Total Environment*, 863, 160841. https://doi.org/10.1016/j.scitotenv.2022.160841

## EIA review matrix — questions, not findings

Before assessing the project, the EIA and any subsequent environmental decision should be checked for:

1. **Design basis:** average, peak-day and peak-hour flows; population equivalent; infiltration/inflow; seasonal occupancy assumptions; design horizon and reserve capacity.
2. **Collection coverage:** service-area map at a privacy-safe scale, planned connections, unserved areas, pumping stations, overflow and bypass pathways.
3. **Treatment process:** process train, redundancy, cold-weather performance, energy dependency, standby power, maintenance and operator competence.
4. **Effluent and receiving water:** exact receiving-water body and discharge point in the controlled EIA record; baseline upstream/downstream quality; legally applicable discharge limits and their source; dilution/low-flow assumptions.
5. **Monitoring:** parameters, sampling points, frequency, laboratory/method, QA/QC, reporting limits, exceedance notification and public reporting.
6. **Sludge and screenings:** quantities, stabilisation, storage, transport, final treatment/disposal or authorised reuse, and leachate controls.
7. **Stormwater and climate resilience:** flood/snowmelt ingress, landslide or access disruption, extreme precipitation, emergency storage and safe bypass prevention.
8. **Alternatives and cumulative effects:** centralised/decentralised alternatives, construction impacts, downstream users, cumulative loads and residual impacts.
9. **Public participation:** accessible EIA and non-technical summary, comments register, reasoned responses and a traceable final decision.

Do not invent numerical limits. Store each threshold only with the applicable legal instrument, version, water matrix and discharge point.

## Innovation prototype

The accompanying metadata contract introduces a five-state evidence ladder:

`not_assessed → documented_in_EIA → approved_in_decision → implemented → operationally_verified`

An item cannot advance merely because it appears in a proposal. Each transition must cite a dated document or an independently checkable operational record. The prototype is metadata-only; it does not score pollution, issue alerts, certify compliance or replace the regulator.

## Limitations and blockers

- The NEA notice and the portal's procedure and related-document metadata tables were inspected; the active EIA report, non-technical summary, maps, technical annexes and the bodies of linked letters/notices were not extracted.
- The portal text view exposes document numbers, categories and registration dates but not the linked document payloads in a form this run could inspect. This is a retrieval limitation, not proof that the documents are unavailable.
- No design capacity, influent/effluent measurements, receiving-water baseline, discharge point, sludge route, construction schedule or environmental decision was verified.
- No local population, seasonal occupancy, tourism or wastewater-flow dataset was obtained.
- The content of deficiency letter no. 2939 and its causal relationship, if any, to the 2024 EIA termination are unknown.
- The peer-reviewed tourist-area studies are external context only; their values must not be transferred to Georgia.

## Next steps

1. Retrieve the complete current EIA report, non-technical summary, maps and annexes from the official portal or an agency-provided copy; record version, page count and SHA-256.
2. Reconcile the 2023 scoping conclusion and 2024 termination document with the 2026 active EIA procedure, without assuming the cause of termination.
3. Extract design flow/load tables and the receiving-water/discharge framework; verify each standard against the current Georgian legal instrument.
4. Review the 29 December 2026 hearing record and the 2027-01-20 comment deadline; capture the official response-to-comments and final decision when published.
5. Only after approval/commissioning, seek authorised aggregate operating data for flow, effluent quality, bypass events, sludge disposition and receiving-water monitoring.

## Primary and peer-reviewed sources

1. National Environmental Agency of Georgia. Public-hearing notice for the Bakuriani and Didi Mitarbi sewerage and wastewater-treatment project, notice opened 19 November 2026. https://nea.gov.ge/ajs/GZSH/7188
2. Environmental Assessment Portal of Georgia. Project record and procedure chronology. https://ei.gov.ge/ka/info/c8b42fe7-7634-40d5-b428-aa58e2340f53
3. Pasciucco, F., Pecorini, I. & Iannelli, R. (2023). *Science of the Total Environment*, 863, 160841. https://doi.org/10.1016/j.scitotenv.2022.160841

**Publication status:** Preliminary. Independent environmental-engineering and legal review is required before any compliance or impact conclusion.
