# NOEMA-2026-019 — AquaSignal: censored chemical measurements and reporting-limit comparability

- **ID:** NOEMA-2026-019
- **Status:** preliminary
- **Date:** 2026-11-28
- **Research stream:** AquaSignal / NOEMA-2026-006
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence status:** FACT, REPRODUCED RESULT (synthetic contract tests), INFERENCE, HYPOTHESIS, UNTESTED IDEA

## Research question

How should AquaSignal preserve quantitative chemical laboratory results that are reported below detection/quantitation limits, estimated near a reporting limit, or right-censored, so that non-detects are not silently converted to zero and results from incompatible methods/units are not treated as a comparable time series?

## Human benefit and priority

- **Beneficiaries:** drinking-water and environmental-water operators, laboratories, public-health and water-resource analysts.
- **Potential benefit:** reduce false trend signals and unsafe interpretation caused by loss of qualifiers, reporting-limit changes or incompatible units.
- **Urgency:** high for any future ingestion of sample-level chemical data; no current Georgian sample-level dataset has been ingested.
- **Success measure:** every accepted record preserves matrix, analyte, unit, method/version, laboratory, QA/QC, qualifier and reporting-limit metadata; censored/estimated records are never silently converted to exact values; incompatible series fail closed.

## Evidence

### FACT

- EPA defines censored environmental data as measurements known only to be below or above a detection/quantitation limit. Detection limits and quantitation limits have different meanings and can vary by analytical method, sample collection, storage and laboratory. See EPA's Data Considerations guidance.
- USGS National Water Quality Laboratory documentation distinguishes long-term method detection level (LT-MDL), laboratory reporting level (LRL) and estimated concentrations. In its 1999 reporting convention, the LRL is set at twice the LT-MDL; concentrations between the two thresholds are reported as estimates, while non-detections are censored to the LRL. These method-specific thresholds must not be collapsed into one generic limit.
- USGS national trend-method documentation describes how historical changes in censoring/reporting conventions can bias pooled water-quality analyses if observations with different reporting bases are combined without harmonization.
- Peer-reviewed water-quality studies show that simple substitution of detection limits or fractions of limits can bias estimates when multiple reporting limits occur. The appropriate estimator depends on the censoring pattern and assumptions; there is no universal replacement value.
- Microbial presence/absence and enumeration results are not automatically quantitative chemical censored observations. They require their own method-specific interpretation; this prototype explicitly rejects them.

### REPRODUCED RESULT

The synthetic contract suite validates quantified, estimated, left-censored, right-censored and rejected chemical results. It rejects zero substitution for a less-than result, non-finite/boolean values, missing time-zone information, failed QA/QC as usable numeric evidence, incompatible units/method versions/reporting limits and personal/precise-location fields. No real water sample or Georgian laboratory record is used.

### INFERENCE

Preserving result qualifiers and the exact reporting-limit basis is a prerequisite for later statistical analysis. A metadata comparability gate can prevent some accidental pooling, but it cannot prove that two laboratories' methods are analytically equivalent or that a time-series model is unbiased.

### HYPOTHESIS

A strict ingestion contract plus a later censoring-aware statistical workflow will reduce false trend classifications compared with a pipeline that replaces non-detects with zero or mixes reporting limits.

### UNTESTED IDEA

After authorised data access and independent laboratory review, compare censoring-aware estimators (e.g. Kaplan–Meier, regression on order statistics or likelihood methods) on a pre-registered synthetic and then approved real dataset. Do not select a method from a single post-hoc fit.

## Prototype

- noema_core/chemical_measurement.py validates one quantitative chemical result and preserves its qualifier.
- data/noema-006/chemical-measurement.schema.json is a closed Draft 2020-12 schema.
- measurement_series_comparability only checks metadata consistency; it is not a trend test.
- The prototype never decides potability, legal compliance or whether a public alert should be issued.
- It is restricted to chemical concentrations. Microbial counts, presence/absence and MPN/CFU methods require a separate contract.

## Sources

1. U.S. Environmental Protection Agency. Data Considerations, N-STEPS Online, section “Censored Data”. https://www.epa.gov/n-steps-online/data-considerations (accessed 2026-11-28).
2. Oblinger Childress, C. J., Foreman, W. T., Connor, B. F., & Maloney, T. J. (1999). New reporting procedures based on long-term method detection levels and some considerations for interpretations of water-quality data provided by the USGS National Water Quality Laboratory. USGS Open-File Report 99-193. https://doi.org/10.3133/ofr99193 (accessed 2026-11-28).
3. Helsel, D. R., & Cohn, T. A. (1988). Estimation of descriptive statistics for multiply censored water quality data. Water Resources Research, 24(12), 1997–2004. https://doi.org/10.1029/WR024i012p01997 (accessed 2026-11-28).
4. Helsel, D. R. (2005). Insider censoring: Distortion of data with nondetects. Human and Ecological Risk Assessment, 11(6), 1127–1137. https://doi.org/10.1080/10807030500278586 (accessed 2026-11-28).
5. U.S. Geological Survey. Water-Quality Trends in the Nation’s Rivers and Streams, 1972–2012—Data Preparation, Statistical Methods, and Trend Results. Scientific Investigations Report 2017-5006, version 2.0. https://pubs.usgs.gov/sir/2017/5006/sir20175006_ver2.0.pdf (accessed 2026-11-28).
6. McDonald, J. E., et al. (2018). Learning Something From Nothing: The Critical Importance of Rethinking Microbial Non-detects. Frontiers in Microbiology, 9, 2304. https://doi.org/10.3389/fmicb.2018.02304 (accessed 2026-11-28).

## Data needs and risks

- **Data needed:** authorised sample-level chemical records, laboratory data dictionary, method/version metadata, reporting-limit definitions, QA/QC flags, accreditation scope and reuse permission.
- **Privacy:** no household coordinates, names, addresses or cadastral IDs in public records. Keep raw records in an authorised private environment.
- **Limitations:** the v1 schema stores one reporting-limit value per result. It cannot fully represent estimated interval results that require both a detection and a quantitation threshold (for example, a method-specific LT-MDL/LRL pair). Such records must remain on method-review hold and must not be used for trend comparison until a multi-limit schema is implemented. The schema otherwise validates structure/basic consistency only; it does not implement unit conversion, method equivalence, censoring-aware estimation, microbiological interpretation, potability standards or legal compliance.
- **Independent review:** required from a water-chemistry laboratory and a statistician experienced with censored environmental data before operational use.

## Next step

Obtain an authorised, de-identified metadata/data dictionary and a small synthetic-to-laboratory conformance pack. First extend the schema to preserve multiple limit roles (detection and quantitation) for interval-estimated results. Then preregister a comparison of at least two censoring-aware methods against naïve zero and half-limit substitution on simulated distributions with multiple reporting limits. Do not ingest or publish real sample rows until permissions and privacy controls are approved.
