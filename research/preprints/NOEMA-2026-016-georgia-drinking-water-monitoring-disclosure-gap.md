# NOEMA-2026-016 — Georgia drinking-water monitoring frames and public-information gap

- **ID:** NOEMA-2026-016
- **Parent stream:** AquaSignal / NOEMA-2026-006
- **Status:** preliminary
- **Date:** 2026-11-28
- **Scope:** drinking-water sample-frame provenance, public disclosure and operator-facing data quality

## Research question

What do Georgia's official sources establish about planned drinking-water sampling, actual combined food-and-water monitoring results, and public access to geographically useful water-quality information? Which distinctions must AquaSignal preserve before it computes a water-only rate or an early-warning signal?

## Human relevance

The Public Defender's 2025 report describes information-access and monitoring challenges affecting residents, particularly where water services and source types differ. Better structured disclosure could help residents, municipalities and operators understand what was sampled, where, when, against which standard and with what result. This report does not establish that every region lacks monitoring or that a national contamination crisis exists.

## Evidence

### FACT — official NFA 2023 summary

The National Food Agency's 20 February 2024 release reports more than 5,000 samples across **food and drinking water combined**, 624 non-compliances and a rounded 12% violation rate. The exact denominator is not stated in the release, and the scope is mixed. Therefore 12% is **not** a drinking-water-only non-compliance rate and must not be compared directly with water-only secondary-analysis percentages.

### FACT — planned drinking-water sample allocations

The Public Defender's Special Report, pages 33–34, cites the Food Safety State Control Program and an NFA letter (#2024/6048, 4 November 2024). It records planned drinking-water sample counts (including packaged water) of 520 for 2023 and 850 for 2024. These are programme allocations/plans, not evidence that the samples were actually collected, tested or completed.

### FACT — public-information limitation reported by the Public Defender

The report states that the NFA's published monitoring compilation combines multiple food directions and water samples from different source locations (including reservoirs, sources, yard taps and public institutions). Drinking-water information is separated, but the compilation does not readily produce a regional/municipal picture. The Public Defender recommends a consolidated database/platform and communication methods adapted to local contexts, rather than relying only on electronic publication.

The report's fact-finding included visits to 35 villages in 15 municipalities across five regions. This is an oversight/fact-finding exercise, not a representative national water-quality survey.

### FACT — secondary research context

The 2025 JECM article by Bakradze et al. describes a secondary analysis of 2020–2023 drinking-water state-control data and reports that microbiological violations were the main type of non-compliance. The article page identifies the publication date as 1 March 2025. Its PDF tables were not re-extracted in this run, so no exact annual or regional percentage from that paper is newly reproduced here.

### SOURCE-ACCESS LIMIT

The NFA State Control page lists a 2023 monitoring workbook. The linked payload is an XLSX; the current reader rejected the spreadsheet content type. No workbook bytes, row-level contents or SHA-256 were obtained. The official link is an access lead, not an inspected dataset.

## Methodology

1. Reconcile the NFA's official 2023 public release with the Public Defender's official special report and the NFA State Control download index.
2. Separate actual reported combined food/water results from planned drinking-water sample allocations.
3. Record the source's stated scope, period, denominator availability and geography level without deriving missing counts.
4. Cross-check the JECM article's abstract and bibliographic metadata; do not claim a new reproduction of its PDF tables.
5. Add a fail-closed metadata gate that accepts a rate candidate only when the record is an actual drinking-water-only sample result with exact integer numerator/denominator, a sampling frame, indicator/denominator definitions, standard and analytical method.

## Evidence labels and interpretation

- **FACT:** NFA reports 624 non-compliances and 12% across more than 5,000 combined food and drinking-water samples in 2023.
- **FACT:** The Public Defender report records 520 planned drinking-water samples for 2023 and 850 for 2024, including packaged water.
- **FACT:** The Public Defender identifies limitations in regional/municipal interpretability of published monitoring compilations and recommends consolidated disclosure and local communication.
- **REPRODUCED RESULT:** The new synthetic gate tests reject planned allocations, mixed food/water aggregates, boolean counts, missing denominators and missing sampling/standard/method definitions.
- **INFERENCE:** Publicly available summary figures do not currently support a defensible national water-only non-compliance rate. The gap is one of scope and denominator provenance, not proof that the state has no monitoring data.
- **HYPOTHESIS:** A normalized, versioned disclosure layer with explicit water matrix, source type, municipality, planned-versus-actual status, numerator/denominator definitions and publication delay could improve public interpretability and help operators prioritize follow-up.
- **UNTESTED IDEA:** A bilingual municipality-facing water-quality information view with non-technical notices and a source-linked audit trail.

## Innovation: fail-closed monitoring-frame eligibility

`noema_core/monitoring_frames.py` rejects rate calculations when:
- the record is a plan rather than an actual sample result;
- food and drinking-water matrices are combined;
- exact integer numerator/denominator are absent or invalid;
- sampling frame, indicator definition, standard, geography, period or analytical method is missing.

Passing this gate means only that metadata are sufficient to consider a descriptive rate calculation. It is not a potability decision, legal compliance determination, exposure estimate or health-risk assessment.

## Limitations and next steps

- Obtain the official 2023 NFA XLSX and its data dictionary through an authorized route; inspect bytes and calculate SHA-256 before extraction.
- Reconcile planned 520/850 allocations with actual collected, valid, tested and reported drinking-water sample counts.
- Request stable sample/source identifiers, matrix, source type, municipality, collection date, analyte, result, units, LOD/LOQ, method, standard version, numerator/denominator definitions and revision history.
- Keep reservoir, spring, borehole, yard tap, public institution, packaged water, food-contact water, raw groundwater and treated potable network as distinct matrices/scopes.
- Independent public-health, statistical and data-governance review is required before stronger conclusions or publication beyond Preliminary.

No personal records, household locations, private-well coordinates, raw sample rows or restricted payloads are included.


## Run 72 update — chemical-quality reporting completeness and sample-frame provenance (2026-11-29)

### FACT — Government of Georgia sixth-cycle report, drinking-water section

The Government of Georgia's sixth-cycle summary report was submitted on 2025-04-01 and generated by the UNECE/WHO reporting system on 2025-04-11. The following findings concern the report's **drinking-water-supplied** common-indicator section (PDF pp. 54–58), not NEA raw-groundwater monitoring:

- The report cites a 2024 national population of 3,736,357 and says up to 70% were connected to centralized supply while 31% were served by other local supply systems. These values are retained separately. Their naive sum is 101%, but the report does not define overlap or rounding; NOEMA does not add them or infer a coverage rate.
- The narrative lists sampling at head facilities, treatment-plant outlets and consumer intake points. However, the specific question asking where the samples in the following tables were primarily taken is blank. The narrative list is not used to fill that missing table-specific field.
- The E. coli table reports 25.0% (2005), 34.0% (2019) and 40.3% (2024). The table does not state exact sample denominators or an urban/rural split. The report attributes the 2024 increase to inclusion of rural small-scale water-supply systems in the laboratory-control programme. This is recorded as the government's explanation, not an independently identified causal effect.
- The chemical-quality compliance table leaves the requested percentages for arsenic, fluoride, lead and nitrate blank. A blank is not zero, not a pass and not evidence of no exceedances.
- Separately, the report says additional-parameter studies were not implemented in 2022–2024 because the 2014 Drinking Water Technical Regulation did not provide for them. This statement is not used to infer that every analyte in the blank four-row table was unmeasured.

### INFERENCE

Without table-specific sample denominators and sample-origin information, the E. coli percentages cannot be independently audited or interpreted as population exposure. The report's own explanation also indicates a possible sampling-frame change, so the three percentages must not be presented as an unqualified worsening trend. The blank chemical table establishes a disclosure gap in this report, not the absence of measurements in all agencies or datasets.

### Innovation — explicit reporting-cell semantics

Added noema_core/reporting_status.py with classify_reported_cell(). It distinguishes not_reported, reported_zero, reported_value and reported_text; booleans and non-finite numeric cells are rejected. A closed metadata snapshot, JSON Schema and tests preserve the blank chemical fields, missing E. coli denominators, non-additive population shares and the distinction between narrative sampling locations and the blank primary-origin response.

### Evidence and limits

- **FACT:** Government of Georgia sixth-cycle report, submitted 2025-04-01, generated 2025-04-11, PDF pp. 54–58: https://unece.org/sites/default/files/2025-10/Georgia_summary_report_6th_cycle_1Apr25_ENG.pdf
- **REPRODUCED RESULT:** deterministic software tests validate the public metadata snapshot and missingness semantics. This is software-contract reproduction, not a new environmental measurement.
- **INFERENCE:** the published report fields are insufficient for a national chemical non-compliance rate or an independently audited E. coli trend.
- **HYPOTHESIS:** a versioned disclosure contract with explicit matrix, sample frame, denominator, method, standard and missingness reason will reduce misinterpretation.
- **UNTESTED IDEA:** a bilingual municipality-facing disclosure view with an auditable source trail and no household-level coordinates.

No sample-level records, private-well coordinates, personal information or restricted payloads were added. The report remains Preliminary; independent public-health and statistical review is required before stronger claims.

## Run79 source-access update — 2026-11-29

The official NFA landing page was reopened and the 2025 monitoring-violations workbook link resolved to the XLSX endpoint. The browser reader returned HTTP 400 because it does not accept the workbook content type. A separate container-side HTTPS attempt failed during local DNS resolution before a connection to the NFA host was established.

These are retrieval-environment limitations, not evidence of an NFA server outage. No workbook bytes, SHA-256, worksheet names, row counts, sample records or denominator were obtained. The file remains a public access lead only. The next safe step is an authorised, privacy-reviewed aggregate export plus a data dictionary and explicit reuse terms; no row-level business or personal information should be placed in public Git.


## Run84 follow-up — WRP self-reported harm reproduced; not a water-quality result

The 2025 Wave 4 WRP public CSV was independently aggregated for WP22443 under NOEMA-2026-006. The global personally-experienced share (code 1 + code 3) is 12.9572% exact and 13% using the publisher's separate-category rounding. Georgia's survey base is 1,000 and the corresponding self-reported estimate is 2.7715% exact / 3% rounded.

This does not establish drinking-water contamination, legal non-compliance, potability or a source. NEA/NFA laboratory and monitoring data remain separate and are still required for AquaSignal's operational research. Only country-level aggregates are stored; no WRP microdata is committed.
