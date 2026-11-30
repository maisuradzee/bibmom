# NOEMA-2026-084 — WiseGeorgia public water-quality data access and freshness audit

- **თარიღი:** 2026-11-30
- **სტატუსი:** Preliminary
- **კვლევითი ნაკადი:** AquaSignal / NOEMA-2026-006
- **მტკიცებულების სტატუსი:** FACT + REPRODUCED RESULT for public-page metadata; no raw dataset reproduction
- **სფერო:** WiseGeorgia public metadata and visible aggregated tables only

## საკვლევი კითხვა

What public water-quality and water-quantity information can currently be inspected through WiseGeorgia, what are its visible time and site denominators, and what prevents safe operational reuse in AquaSignal?

## ადამიანური სარგებელი და პრიორიტეტი

AquaSignal needs recent, comparable, quality-controlled observations. Treating historical national aggregates as current local alerts could misdirect public-health or environmental response. A metadata-only inventory identifies which data are discoverable, which are stale, which have unresolved unit/denominator issues and which require an explicit reuse licence.

## აღმოჩენა

The official WiseGeorgia **Water Quality Data** page exposes an HTML table with columns for year, water category, determinand name/code/unit, number of sites and mean. The visible river table covers 2004–2018 and shows 32 sites for phosphate, nitrate, ammonium and BOD5. The groundwater nitrate rows cover 2016–2017 and show 34 sites. The page carries an **ALL RIGHTS RESERVED** notice; no open licence or written reuse permission was verified. No raw rows, spreadsheet bytes or site coordinates are copied into the public repository.

The linked C10/C11 indicator pages state a 2004–2018 surface-water period and show June 2020 as publication/last-update metadata while declaring annual update frequency. C10 describes 17 rivers and 48 monitoring points; the quality table shows 32 river sites. These counts may have different scope or filtering and are left unreconciled. C11 describes 45 groundwater monitoring points, 34 used in its analysis and twice-yearly sampling for the 2016–2017 groundwater analysis; the quality table's 34-site count is consistent with the analysis denominator but does not provide station-level records.

The C11 nitrate-basis conflict remains unresolved: the groundwater chart/table narrative uses mg NO3/L in one place, the unit paragraph says mg NO3-N/L, and the quality table labels nitrate as mg{N}/L. AquaSignal must not convert, threshold-classify or trend-compare groundwater nitrate until the National Environmental Agency provides a versioned data dictionary or written clarification.

The C2 freshwater-abstraction page states a 1990–2015 period and says the underlying source data are not yet available online. The separate WiseGeorgia quantity-data page showed only its heading and rights notice in this access attempt. This is a reader-visible access observation, not proof that the underlying data do not exist elsewhere.

## მტკიცებულების ეტიკეტები

- **FACT:** the public WiseGeorgia quality page exposes the listed columns and the 2004–2018 river / 2016–2017 groundwater coverage described above.
- **FACT:** C10/C11 indicator metadata show June 2020 publication/last-update fields and an annual update-frequency label; these page-level fields do not prove the full NEA monitoring network stopped.
- **FACT:** the quality page carries an ALL RIGHTS RESERVED notice; no open reuse licence was verified.
- **REPRODUCED RESULT:** the committed metadata-only snapshot and deterministic validator preserve the two unresolved reconciliations, the historical coverage and the non-publication boundary.
- **INFERENCE:** these public indicator pages are historical context, not a current 2026 operational baseline for early warning.
- **HYPOTHESIS:** newer station-level observations or a replacement API/export may exist in NEA/WIS channels that were not resolved by this reader.
- **UNTESTED IDEA:** request a versioned public data dictionary, station crosswalk, update history, QA/QC fields, machine-readable export and explicit reuse licence from NEA.

## სამართლებრივი კონტექსტი

Government of Georgia Decree No. 447 (15 September 2026) requires the National Environmental Agency to prepare the annual state water-monitoring plan and submit it to the Minister by 1 December; it also requires standardised storage and public availability subject to environmental-information, data-protection and confidentiality law. The 2027 plan's submission, approval, public release, implementation and data access remain separate and **unverified** as of 30 November 2026. The WIS pages do not establish any of those five milestones.

## მეთოდოლოგია

1. Read the official WIS quality, C10, C11, C2 and quantity-data pages.
2. Record only page metadata, visible column names, periods, aggregate site counts, displayed units and rights notices.
3. Preserve different site denominators and unit statements rather than silently harmonising them.
4. Exclude raw station rows, spreadsheet bytes, exact coordinates and personal data.
5. Validate the closed JSON snapshot and regression tests; reject any change that marks the reuse licence verified, resolves the nitrate basis without evidence or promotes historical pages to a current operational baseline.

## შეზღუდვები

- The reader-visible HTML page is not a verified API contract or a station-level data export.
- No downloadable spreadsheet was copied or licence-cleared.
- The C10/C11 48-point versus 32-site difference is not explained by the public metadata inspected.
- The C11 groundwater nitrate reporting-basis conflict is unresolved.
- The C2 source-data availability statement and empty quantity-data page do not prove that no other data channel exists.
- No water-quality compliance, exposure, health outcome or causal impact is inferred.

## წყაროები

1. WiseGeorgia, Water Quality Data: https://wis.mepa.gov.ge/Wis/WisQualityData
2. WiseGeorgia, C10 — BOD5 and ammonium in Georgian rivers: https://wis.mepa.gov.ge/Wis/C10?Id=2121
3. WiseGeorgia, C11 — Nutrients in freshwater: https://wis.mepa.gov.ge/Wis/C11?Id=2122
4. WiseGeorgia, C2 — Freshwater abstraction: https://wis.mepa.gov.ge/News/Topic?Id=2109
5. WiseGeorgia, Water Quantity Data: https://wis.mepa.gov.ge/Wis/WisQuantityData
6. Government of Georgia, Decree No. 447 (2026-09-15): https://matsne.gov.ge/ka/document/view/7000572

## შემოწმების სტატუსი

- Metadata snapshot: created, no raw observations or coordinates copied.
- JSON Schema and deterministic access-boundary reproducer: added.
- Independent review and explicit data-reuse permission: not obtained.
- Publication status: Preliminary; not Published.
