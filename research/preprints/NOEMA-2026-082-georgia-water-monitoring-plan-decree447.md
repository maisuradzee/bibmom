# NOEMA-2026-082 — Georgia's 2027 state water monitoring plan: Decree 447 readiness baseline

**Status:** Preliminary  
**Snapshot date:** 2026-11-30  
**Portfolio:** AquaSignal / NOEMA-2026-006

## Discovery

Georgia Government Decree No. 447 of 15 September 2026 approves the procedure for planning and implementing state water-resources monitoring. It applies to relationships arising from 1 September 2026. Article 3(2)(a) requires the National Environmental Agency (NEA) to prepare the state water monitoring plan annually and submit it to the Minister for approval no later than 1 December.

As of this snapshot date, 30 November 2026, the 2027 plan's submission deadline is tomorrow. The status is therefore **not yet due**. This does not establish whether NEA has already submitted the plan; no submission receipt, ministerial approval, publication or implementation record was verified in this run.

## Legal facts and monitoring scope

- **Article 3(2)(a):** annual submission by NEA to the Minister by 1 December.
- **Article 3(2)(c):** access to monitoring data and information, subject to environmental-information, data-protection and confidentiality law.
- **Article 4(1):** the plan must be representative, risk-based and use standardized methods and indices that support comparability over time.
- **Article 4(2)-(4):** planning/reporting covers surface-water and groundwater bodies; background indicators and the methods/assumptions used to derive them must be documented.
- **Article 5(2):** the monitoring system includes hydrological, hydrochemical, hydrobiological, hydromorphological and hydrogeological programmes.
- **Article 6(1):** the plan details applicable biological, physico-chemical, hydromorphological, pollutant, groundwater quantitative/chemical and microbiological monitoring.

## Human benefit and evidence boundary

A representative, risk-based and standardized monitoring plan can improve the ability to detect changes in surface and groundwater, compare results over time and identify where more frequent operational or investigative monitoring is needed. The decree also establishes a legal basis for access to monitoring information, within privacy and confidentiality limits.

**FACT:** these requirements appear in the official legal text.  
**INFERENCE:** the plan can serve as a readiness baseline for AquaSignal, but legal requirements do not prove that monitoring stations are active or that any water source is safe.  
**HYPOTHESIS:** a machine-readable plan checklist can identify missing coverage or metadata before approval and later compare planned versus implemented monitoring.  
**UNTESTED IDEA:** automated reconciliation of the plan with station/sample records has not been implemented or tested.

## Innovation — AquaSignal Plan Readiness Validator v0.1

Added a frozen legal-requirement snapshot and a reproducible deadline-state validator. When the official plan becomes available, the validator can record requirement-by-requirement status, missing evidence, source page/section locators and the distinction between planned and implemented coverage.

The 2027 plan itself was not retrieved. The official Matsne page lists a corrected attachment, `447-დან.docx (46049b)`. On 2026-11-30 the direct download reader rejected the attachment with `application/msword`, and the container-side download attempt failed. No DOCX bytes, SHA-256, extracted text, Annex 1/2 table rows or reuse terms were obtained. No water-quality results, private well-owner data, household identifiers, personal data, exact private-property coordinates or restricted laboratory records were added.

## Annex access boundary — live official-page recheck

The official Matsne HTML page exposes a corrected DOCX attachment and labels its listed size as 46,049 bytes. The download endpoint is `https://matsne.gov.ge/ka/document/download/7000572/0/1`. The web reader returned an unsupported-content-type error identifying `application/msword`; the container downloader also failed. The listed size is page metadata, not a locally measured payload size. The attachment remains **listed but not retrieved**: no byte-level SHA-256 or extracted annex content is claimed. The secondary annex transcription already present in the research history remains `SECONDARY_TRANSCRIPTION_ONLY`; no Annex-specific sampling frequency or field method is promoted to a primary-source fact.

The fail-closed access snapshot is `data/aquasignal/decree447-annex-access-2026-11-30.json`; reproduce it with `python scripts/reproduce_aquasignal_decree447_annex_access.py`.

## Next verification sequence

1. Obtain the exact official Annex DOCX bytes through a supported public route or an agency-authorised transfer; record the payload SHA-256 before extraction.
2. Inspect the complete DOCX and compare every Annex 1/2 frequency, parameter, method and sampling-condition row against any secondary transcription; retain unresolved differences.
3. After 1 December, locate an official 2027-plan submission or registry record and preserve its publication/submission timestamp.
4. Verify ministerial approval separately.
5. Verify publication separately and record the exact plan version and SHA-256.
6. Compare the published plan with R01–R06, including surface/groundwater coverage, risk rationale, methods, units, frequencies, quality control and public-access conditions.
7. Verify implementation only from operational monitoring records, not from the plan itself.

## Limitations

- This is a legal readiness snapshot, not a water-quality assessment.
- The 1 December date is a submission deadline to the Minister, not an approval/publication deadline.
- No evidence of submission, approval, publication or implementation was retrieved.
- The Annex DOCX is listed on the official page but was not retrieved; its 46,049-byte displayed size is not a payload checksum or evidence of its contents.
- The plan's monitoring coverage cannot be assumed to equal operating coverage.
- No private or restricted source data are stored.


## Evidence addendum — 2026-12-02: submission-deadline read-back

### FACT — deadline has elapsed; milestone remains unverified

Government Decree №447, Article 3(2)(a), requires the National Environmental Agency to prepare the annual State Water Monitoring Plan and submit it to the Minister of Environmental Protection and Agriculture for approval no later than 1 December of each year. The 2027 plan's submission deadline was therefore **1 December 2026**.

This snapshot is dated **2 December 2026**, one day after that deadline. The deadline state is now recorded as `elapsed_not_verified`. The following remain separate and unverified:

- submission to the Minister;
- ministerial approval;
- public release;
- implementation of the plan.

The official NEA homepage/news listing was reviewed on 2 December 2026. Its visible news list included the 26 November 2026 hydrogeological report/methodology announcement, but no 2027 State Water Monitoring Plan submission or approval notice was located in the reviewed listing. No submission receipt, approved plan, published plan or implementation record was obtained. This bounded public-site search is **not** evidence that the Agency did not submit the plan, and no legal-breach conclusion is made.

### Legal milestone separation

The consolidated Water Resources Management Law, Article 32(4), separately states that the annual state water monitoring plan is prepared by NEA and approved by the Minister. Decree №447 specifies the annual submission date. The date for submission must not be conflated with the date of ministerial approval or public publication.

The same Law's Article 37(2)(b) contains separate ministerial tasks with a **1 September 2027** deadline, including approval of relevant water-resource management methodologies and identification of nitrate-polluted / nitrate-risk areas in surface and groundwater, including groundwater nitrate-vulnerable zones. These are not substitutes for the 2027 annual monitoring-plan submission milestone and are not claimed complete here.

### Structured record update

- New snapshot: `data/aquasignal/monitoring-plan-2027-decree447-2026-12-02.json`.
- Closed schema: `data/aquasignal/monitoring-plan-2027-decree447-2026-12-02.schema.json`.
- Regression tests: `tests/test_aquasignal_plan_deadline_2026_12_02.py`.
- Deadline status is `elapsed_not_verified`; submission, approval, publication and implementation each remain `not_verified`.
- Historical 2026-11-30 snapshot remains unchanged for time-series provenance.

### Evidence boundaries

The Decree establishes plan requirements and an annual submission obligation; it does not prove current station operation, the existence or completeness of all monitoring datasets, current water quality, nitrate prevalence, or warning effectiveness. The 2021–2025 NEA groundwater report announcement is a separate source and does not prove the 2027 annual plan was submitted or approved.

Primary legal sources:
1. [Government Decree №447/2026, Article 3(2)(a), 4–7](https://matsne.gov.ge/ka/document/view/7000572).
2. [Water Resources Management Law, consolidated version, Articles 32 and 37](https://www.matsne.gov.ge/ka/document/view/5846594).
3. [NEA official homepage/news listing](https://nea.gov.ge/), reviewed 2026-12-02.
