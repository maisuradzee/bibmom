# NOEMA-2026-054 — Georgia water-monitoring statutory implementation and coverage gaps

- **ID:** NOEMA-2026-054
- **Parent stream:** AquaSignal / NOEMA-2026-006
- **Status:** preliminary
- **Date:** 2026-11-29
- **Scope:** statutory water-monitoring implementation, annual plan submission, well registry coverage, public data access and 2027 drinking-water/nitrate milestones

## Research question

What monitoring and reporting obligations are already in force in Georgia, which implementation milestones are upcoming, and what data and privacy boundaries must AquaSignal preserve before making water-safety claims?

## Human relevance

Representative risk-based monitoring, reliable sampling denominators, transparent laboratory provenance and nitrate-vulnerable-zone identification can improve the ability of public authorities, operators and residents to recognise and respond to water risks. The legal framework is an enabling condition, not evidence that a particular source is safe or unsafe.

## FACT — Government Decree No. 447 (15 September 2026)

The official decree approves the Rule for Planning and Implementing Water Resources Monitoring and applies to relationships from 1 September 2026. It requires the National Environmental Agency (NEA) to prepare an annual State Water Monitoring Plan and submit it to the Minister for approval **no later than 1 December each year**. It also requires monitoring data to be stored in standardised formats for national reports and river-basin plans, and makes monitoring data/information accessible subject to environmental-information, data-protection and confidentiality law.

The rule requires a representative, risk-based monitoring network and standardised methods/indices that support comparison over time. It covers surface-water biological, physical-chemical and hydromorphological elements, priority and specific pollutants, groundwater quantity and chemistry, and risk-based microbiological monitoring. Operational monitoring for at-risk water bodies is described as high-frequency (monthly or quarterly); investigative monitoring is used for pollution incidents or unknown causes of failure to reach good status.

**Run89 timing:** the next annual submission deadline is 1 December 2026, two days after the 29 November snapshot. Submission and ministerial approval were not verified in this run. The absence of a public announcement is not evidence that the plan was not submitted.

## FACT — Ministerial Order No. 2-313 (28 July 2026)

The Minister of Environmental Protection and Agriculture approved the Procedure for State Accounting of Water Use. The order takes effect on 1 September 2026. The annex and live register completeness were not independently inspected in this run; publication of the order is not proof that all regulated users have submitted complete data.

## FACT — Government Decree No. 424 (31 August 2026)

The technical regulation for registration of boreholes for extraction of fresh drinking groundwater applies from 1 September 2026. Its scope is limited to boreholes deeper than 20 metres drilled for freshwater drinking-water extraction. It expressly excludes wells drilled before commencement and mineral, thermal and medicinal waters.

The NEA is to maintain a hydrogeological database from borehole passport information. The driller must submit the passport within 15 working days after completion. The rule applies to boreholes deeper than 20 metres even where the expected quantity/quality is not obtained or no groundwater is found; it excludes wells drilled before 1 September 2026 and mineral, thermal and medicinal/balneological waters. The passport includes location, coordinates, owner and contact fields, technical and hydrogeological details. Its sampling section allows the declaration that no sample was taken; laboratory results are attached only when sampling and analysis occurred.

**Interpretation boundary:** the new registry is not a census of all existing wells and is not a drinking-water potability certificate. Its public implementation must not expose owner identifiers, contact information, cadastral identifiers or precise coordinates.

## FACT — Water Resources Management Law, Article 37

The consolidated law, including amendments through 16 September 2026, sets a group of Government and ministerial deliverables for **1 September 2027**. These include the water-body identification/boundary procedure, a technical regulation on water intended for human consumption, water-protection strips, sanitary protection zones for drinking-water supply facilities, surface-water quality standards, special surface-water use permit rules, an order defining the content of the human-consumption water-status report, water-management methodologies, surface- and groundwater nitrate-vulnerable zones, good agricultural practice rules/action plans for those zones, urban-wastewater sensitive areas and agglomerations, and an inventory/improvement programme for urban and rural wastewater systems.

These are future statutory deadlines as of 29 November 2026. No non-compliance finding is made.

## INFERENCE — operational data gaps remain

The framework now defines annual planning, standardised data handling, public access, risk-based monitoring and new-well registration. However, the actual 2027 plan, approved station list, sample completion, tested denominators, public machine-readable exports and nitrate-zone maps were not retrieved. The new-well registry excludes legacy wells and can record that no water sample was taken. Therefore a registry entry or legal act cannot be treated as evidence of safe drinking water.

## HYPOTHESIS

AquaSignal can provide useful early signals if it links:
1. the approved annual monitoring plan and station/network version;
2. water-body and hydrogeological-unit identifiers;
3. sample matrix, date, parameter, method, laboratory, result and threshold;
4. tested and missing denominators;
5. corrective actions and follow-up samples;
6. public aggregate outputs with privacy controls.

This would support traceable risk detection without replacing statutory authorities or laboratory certification.

## UNTESTED IDEA — regulatory-to-evidence tracker

The new JSON tracker and deterministic validator map each obligation to authority, legal basis, effective date/deadline, implementation status and verification evidence. Future work can add signed plan versions, public dataset manifests and a compliance-evidence dashboard. No automated legal-compliance conclusion is enabled.

## Methodology and reproduction

- Primary-source documentary crosswalk of the consolidated Water Resources Management Law and three official implementing acts.
- Deterministic status validation against the explicit snapshot date 2026-11-29.
- Seven unit tests check due-date logic, source references, unique milestone IDs, legacy-well scope, optional sampling and public-privacy boundaries.
- No personal data, well coordinates, raw samples or private agency records were used.

## Limitations

- The annual plan submission/approval for the next cycle was not verified; deadline is 2026-12-01.
- The annex of Order No. 2-313 and the live state water-use register were not inspected.
- The actual NEA plan, station network, sampling records, laboratory results and data dictionary were not retrieved.
- The well registry covers only new freshwater drinking-water boreholes deeper than 20 metres and excludes wells drilled before 1 September 2026.
- Borehole registration does not guarantee water sampling or laboratory analysis.
- Future Article 37 deadlines are not yet due; no compliance or non-compliance conclusion is made.
- The public repository must not contain personal identifiers, owner contact information, cadastral identifiers or precise well coordinates.

## Next steps

1. By 1 December 2026, verify the NEA annual plan submission receipt and ministerial approval as separate states.
2. Obtain the approved plan and standardised public data interface, including the risk rationale, matrices, parameters, stations, frequency and QA/QC.
3. Obtain the aggregate completeness and schema for the new-well hydrogeological database without personal data.
4. Track the 1 September 2027 drinking-water regulation, report-content order, methodologies, nitrate-vulnerable zones and wastewater deliverables.
5. Reconcile these legal/administrative sources with NEA/NFA sample-level data only when exact denominators, matrices, time periods and reuse terms are available.

## Evidence classification

- **FACT:** published legal acts, responsible authorities, scope, effective dates and statutory deadlines.
- **REPRODUCED RESULT:** deterministic JSON/status validator and seven tests.
- **INFERENCE:** implementation evidence and denominators remain necessary before operational water-safety conclusions.
- **HYPOTHESIS:** linking plans, samples, denominators and corrective actions may improve early-warning usefulness.
- **UNTESTED IDEA:** a public regulatory-to-evidence dashboard.


## Run89 verification gap — remaining 2026-09-01 implementing acts

Article 37(1)(a) also required Government acts by 1 September 2026 for river-basin/sub-basin boundaries, basin-plan procedure, flood-risk area assessment, urban/industrial wastewater discharge conditions, sewerage-system discharge/acceptance and pollutant limits, and basin advisory-coordination councils. Run89 verified the water-monitoring rule (Decree 447) and borehole registration rule (Decree 424), and verified the Minister's state water-use accounting order (2-313), but did not individually verify the remaining acts. The tracker labels this group **overdue_unverified** solely to signal that the statutory date has passed and source verification is incomplete. It is not a finding that the acts were not adopted or that the Government is non-compliant.
