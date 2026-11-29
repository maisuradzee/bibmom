# AquaSignal Run89 — Georgia water-monitoring legal implementation (2026-11-29)

## New primary-source discovery

Four official legal sources were checked:
- Water Resources Management Law, consolidated version with amendments through 2026-09-16.
- Government Decree No. 447 of 2026-09-15, Rule for Planning and Implementing Water Resources Monitoring.
- Ministerial Order No. 2-313 of 2026-07-28, State Accounting of Water Use.
- Government Decree No. 424 of 2026-08-31, freshwater drinking-well registration.

## Verified milestones

1. **Annual NEA monitoring plan:** Decree 447 requires NEA to submit the annual State Water Monitoring Plan to the Minister by 1 December each year. The next deadline is 2026-12-01; as of this snapshot (2026-11-29) submission and approval were not verified. This is not a finding of non-submission.
2. **Monitoring framework:** Decree 447 is effective from 2026-09-01 and requires representative, risk-based monitoring, standardised methods/indices, standardised data storage and public access subject to applicable law. At-risk operational monitoring is monthly or quarterly; investigative monitoring addresses incidents and unknown causes.
3. **Water-use accounting:** Order 2-313 is published and effective from 2026-09-01; the annex and live register were not inspected.
4. **New well registry:** Decree 424 is effective from 2026-09-01 for freshwater drinking-water boreholes deeper than 20 metres. It excludes wells drilled before commencement and mineral/thermal/medicinal waters. A passport can state that no water sample was taken, so registry presence is not proof of laboratory testing.
5. **2027 statutory milestones:** Article 37 sets 2027-09-01 deadlines for drinking-water quality regulation, the human-consumption water-status report order, water-management methodologies, surface/groundwater nitrate-vulnerable zones, good agricultural practice rules/action plans, urban-wastewater sensitive areas and wastewater-system inventory/improvement measures.

## Engineering work

- Added a closed JSON regulatory-milestone snapshot and JSON Schema.
- Added a deterministic validator that distinguishes in-force, scope-limited, due-soon and future-due obligations without inferring non-compliance.
- Added tests for due-date logic, source IDs, duplicate milestones, legacy-well exclusion, optional sampling and privacy boundaries.
- Added NOEMA-2026-054 and updated the AquaSignal portfolio.

## Human-impact interpretation

The legal framework can support better risk-based monitoring and public transparency, but it does not prove that the annual plan was submitted, that a station was sampled, that a well is safe, or that nitrate-vulnerable zones have already been designated. The next high-value verification is the 2026-12-01 plan submission/approval and the associated public data interface.

## Safety and privacy

The borehole passport includes owner identity/contact fields and precise UTM coordinates. No such values were copied to the public repository. No raw water samples, private agency records, credentials or other project's database were used.


## Additional Article 37(1)(a) verification gap

The law also set 2026-09-01 deadlines for river-basin boundaries, basin-plan procedure, flood-risk area assessment, urban/industrial wastewater discharge conditions, sewerage-system discharge/acceptance and pollutant limits, and basin advisory-coordination councils. Run89 verified Decree 447, Decree 424 and Order 2-313, but did not individually verify the remaining acts. They are recorded as overdue_unverified to trigger source retrieval, not as a non-compliance finding.

The tracker also records the other 2027-09-01 Government deliverables: water-body identification/boundaries, water-protection strips, sanitary protection zones around drinking-water supply facilities, surface-water quality standards and special surface-water use permit rules. These are future deadlines, not overdue findings.
