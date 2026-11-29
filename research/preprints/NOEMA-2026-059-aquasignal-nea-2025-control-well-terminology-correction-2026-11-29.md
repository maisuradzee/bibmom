# NOEMA-2026-059 — AquaSignal: NEA 2025 nitrate field-table terminology correction

- **ID:** NOEMA-2026-059
- **Status:** preliminary
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-006 / AquaSignal
- **Evidence labels:** FACT / REPRODUCED RESULT (arithmetic only) / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Does the public AquaSignal aggregate snapshot preserve the exact source-native category for the single non-borehole/non-spring point in the NEA 2025 nitrate field-instrumental study table?

## Human benefit and priority

Correct category semantics prevent a public research record from misclassifying a control well as a household well. The immediate benefit is data integrity and avoiding an unsupported claim about household-well coverage; no new health or contamination finding is made.

## Evidence

- **FACT:** The official NEA 2025 Annual Report narrative at PDF line 312 states the 50 field points as 19 boreholes, 30 springs and one “საკონტროლო ჭა”.
- **FACT:** The table header at PDF line 326 repeats “საკონტროლო ჭა”; the regional total at lines 365–369 is 30 springs + 19 boreholes + 1 control well = 50.
- **FACT:** The existing AquaSignal aggregate snapshot had incorrectly stored this category as “საყოფაცხოვრებო ჭა” / “household well”.
- **REPRODUCED RESULT — arithmetic only:** 30 + 19 + 1 = 50, and the five regional rows reproduce 27 + 10 + 3 + 7 + 3 = 50. This verifies transcription arithmetic only.
- **INFERENCE:** The prior label could cause downstream readers to interpret the point as a household-well inventory item rather than the control-well category used by the report.
- **HYPOTHESIS:** Preserving source-native categories with closed schemas and explicit translations reduces semantic drift in later cross-year analysis.
- **UNTESTED IDEA:** Add a source-term dictionary and reviewer-approved translation field to future NEA table adapters.

## Method

1. Opened the official NEA 2025 Annual Report PDF: https://www.nea.gov.ge/Ge/Download/File/1444
2. Inspected the groundwater/nitrate field-study section, including the narrative at lines 310–312 and the table at lines 320–369 (PDF page 11).
3. Compared the source-native Georgian term with the existing \`data/noema-006/nea-2025-water-monitoring-aggregate-snapshot.json\`.
4. Corrected \`household_wells\` to \`control_wells\`, corrected the source-term and English translation fields, and updated the closed JSON Schema.
5. Added deterministic tests for schema validity, exact terminology, category totals and absence of the obsolete field names.

## Corrected result

| Category | Source-reported points |
|---|---:|
| Springs | 30 |
| Boreholes | 19 |
| Control well (“საკონტროლო ჭა”) | 1 |
| **Total** | **50** |

The regional table reports 27 points in Imereti, 10 in Samegrelo-Zemo Svaneti, 3 in Samtskhe-Javakheti, 7 in Shida Kartli and 3 in Mtskheta-Mtianeti.

## Limitations

- The table is a field-instrumental sampling/assessment frame, not a set of confirmed nitrate exceedances.
- The report does not publish nitrate concentrations, laboratory confirmations or final vulnerable-zone designation in this table.
- No site IDs or coordinates are published in the aggregate table, so overlap with the 74 laboratory-sampling points or 124 combined reported monitoring points cannot be determined.
- The correction changes a source-native category label only; it does not change the total of 50 or the reported 30/19/1 counts.
- The PDF was reviewed through the public browser reader; raw bytes were not retrieved and no SHA-256 is claimed.

## Innovation

The data contract now uses the source-native label and translation explicitly. A closed schema and tests reject the obsolete household-well field names so future edits cannot silently reintroduce the classification error.

## Sources

1. National Environmental Agency of Georgia. *2025 Annual Report*. Groundwater monitoring and nitrate field-instrumental study, PDF lines 310–369. https://www.nea.gov.ge/Ge/Download/File/1444

## Publication decision

Preliminary only. No independent external review has been performed. No new nitrate concentration or contamination-prevalence result is claimed.
