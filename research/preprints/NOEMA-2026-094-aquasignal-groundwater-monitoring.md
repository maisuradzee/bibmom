# AquaSignal — Georgia groundwater monitoring coverage and nitrate-risk evidence

**ID:** NOEMA-2026-094  
**Status:** Preliminary  
**Review date:** 2026-11-30  
**Direction:** NOEMA DISCOVERY → RESEARCH → INNOVATION

## Research question

Can Georgia's 2026 groundwater monitoring reforms and newly published 2021–2025 monitoring evidence support representative early detection of nitrate and other groundwater-quality risks, including in legacy and household wells?

## Evidence ledger

### FACT — annual monitoring-plan obligation

Government Decree No.447 (15 September 2026), especially Articles 3–7, establishes the planning and implementation framework for state water-resource monitoring. Article 3 requires the National Environmental Agency (NEA) to prepare an annual state water-monitoring plan and submit it to the Minister for approval no later than **1 December each year**. The framework requires representative and risk-based monitoring, standardized methods/indices, comparable time series, standardized data storage and public availability subject to applicable law. Groundwater quantitative and chemical monitoring, including pollutant trends, is within the framework.

**Date boundary:** On 30 November 2026, the 2027 plan's submission, ministerial approval, public release and implementation were not verified in the public sources reviewed. The statutory due date is the following day. This is **not** evidence that the plan was not submitted.

### FACT — new well-registration scope

Government Decree No.424 (31 August 2026; effective 1 September 2026) establishes a well-registration technical regulation for groundwater extraction from wells deeper than 20 metres for fresh drinking-water use. The decree excludes wells drilled before its effective date and mineral, thermal and medicinal waters. NEA's public announcement further states that household wells on homestead plots are outside the registration requirement, whether built before or after the effective date.

The well passport includes location/coordinates, cadastral information where available, owner and drilling details, construction and hydrogeological information, and water sampling/laboratory results **if sampling has been performed**. The registration process therefore does not make every registered well a tested or safe well.

### FACT — newly announced historical monitoring material

On 26 November 2026, NEA announced publication of a report on groundwater monitoring during 2021–2025 and a field methodology for identifying nitrate-contaminated or nitrate-risk groundwater. The announcement links a RAR archive containing the report and methodology. The archive was not downloaded in this run; its contents, tables, methods and internal data have not been inspected or reproduced.

## Evidence classification

- **FACT:** Decree No.447 sets the annual-plan submission deadline and monitoring principles.
- **FACT:** Decree No.424 applies to a defined class of new wells deeper than 20 m and excludes pre-effective-date wells; NEA also identifies household wells on homestead plots as excluded.
- **FACT:** NEA announced the 2021–2025 groundwater report and nitrate field methodology on 26 November 2026.
- **INFERENCE:** The registration dataset may systematically omit legacy and household wells, so it should not be treated as a complete inventory of groundwater sources or as a representative water-quality sample frame.
- **INFERENCE:** Because sampling results are included only when sampling occurs, registry completeness and laboratory-evidence completeness must be measured separately.
- **HYPOTHESIS:** Combining the NEA monitoring network with risk-stratified sentinel sampling of legacy/household wells can improve early detection of nitrate risk without treating registry coverage as population coverage.
- **UNTESTED IDEA:** A privacy-preserving AquaSignal coverage ledger could show eligible wells, registered wells, sampled wells, valid lab results, analyte/time coverage and missingness separately, with no public owner-identifying fields.

## Innovation concept — water-safety evidence ledger

Keep at least four distinct entities:

1. **Monitoring station:** agency station identity, coordinates/aquifer, sampling schedule, method and provenance.
2. **Registered well:** legal eligibility, drilling date/depth/use, registry timestamp and public-safe location.
3. **Sample/result:** sample date, analyte, value, unit, laboratory/method, detection limit, quality flags and source document.
4. **Risk signal:** threshold/version, evidence window, uncertainty, geographic scope and notification status.

Never infer a safe-water result from the existence of a registry row. A missing sample is unknown, not zero and not safe. Keep household/legacy wells as a separate sampling frame rather than silently imputing them from the new registry.

## Method and reproducibility

- Reviewed the primary legal texts for Decrees No.447 and No.424 and NEA's official announcements on 30 November 2026.
- Recorded the exact NEA archive URL in the catalogue metadata.
- Attempted retrieval through the browser and container download paths; the RAR content type and current execution-network restrictions prevented retrieval.
- No archive checksum, sheet inventory, report table extraction, nitrate calculation or independent reproduction is claimed.

## Limitations and risks

- The 2027 monitoring plan is due 1 December 2026; submission/approval/publication were not verified by 30 November.
- The NEA RAR is not retrieved; report details and the nitrate field methodology remain uninspected.
- Actual registry coverage, number of eligible wells, household-well prevalence, sampling completeness and laboratory-result completeness are unknown.
- The inferred coverage gap is plausible from the legal scope but has not been quantified.
- Publishing owner, cadastral or precise household-well location data could create privacy/safety risks; public outputs must be aggregated or spatially generalized.
- Nitrate thresholds, units, sample methods and detection limits must be harmonized before any risk classification.

## Next steps

1. After 1 December, verify 2027 plan submission, ministerial approval, public release and implementation as separate events using official evidence.
2. Obtain the NEA RAR through an accessible official mirror or direct agency channel; calculate SHA-256, list archive members and inspect the report/methodology before extracting data.
3. Obtain the new well-registry dataset and quantify eligibility/registration coverage by well age, depth, use and geography.
4. Design a separate sentinel sample for legacy and household wells; record sampling provenance and laboratory quality.
5. Reproduce nitrate-risk classifications against the official field methodology and report false-positive/false-negative limitations.

## Sources

- Government of Georgia, Decree No.447 (15 September 2026): https://www.matsne.gov.ge/ka/document/view/7000572
- Government of Georgia, Decree No.424 (31 August 2026): https://www.matsne.gov.ge/document/view/6991245?publication=0
- NEA, groundwater monitoring report and nitrate field methodology announcement (26 November 2026): https://nea.gov.ge/ajs/News/3461
- NEA, well-registration announcement (1 September 2026): https://nea.gov.ge/Ge/News/2430
- NEA RAR archive (not retrieved): https://ftp.mepa.gov.ge/Public/NEA/%E1%83%B0%E1%83%98%E1%83%93%E1%83%A0%E1%83%9D%E1%83%92%E1%83%94%E1%83%9D%E1%83%9A%E1%83%9D%E1%83%92%E1%83%98%E1%83%A3%E1%83%A0%E1%83%98%20%E1%83%90%E1%83%9C%E1%83%92%E1%83%90%E1%83%A0%E1%83%98%E1%83%A8%E1%83%98%20-%202026%20-%20%E1%83%94%E1%83%9A-%E1%83%95%E1%83%94%E1%83%A0%E1%83%A1%E1%83%98%E1%83%94%E1%83%91%E1%83%98.rar
