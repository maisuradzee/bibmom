# NOEMA-2026-077 — Decree No.424 well registry: scope, deadlines and privacy boundary

- **Date:** 2026-11-30
- **Status:** Preliminary
- **Research stream:** AquaSignal / NOEMA-2026-006
- **Pillars:** DISCOVERY / RESEARCH / INNOVATION
- **Primary legal source:** [Government of Georgia Decree No.424, 31 August 2026](https://matsne.gov.ge/ka/document/view/6991245)
- **Official implementation notice:** [National Environmental Agency, 1 September 2026](https://www.nea.gov.ge/Ge/News/2430)

## Research question

What information does Georgia's Decree No.424 require for the state registration of new freshwater-drinking-water boreholes, what process deadlines and monitoring functions does it establish, and what privacy-safe boundary should AquaSignal enforce before any registry information is reused?

## FACT — primary legal text

1. Decree No.424 was adopted on 2026-08-31 and entered into force on 2026-09-01 (Articles 1–2).
2. Article 2(1) applies to boreholes deeper than 20 metres drilled to extract fresh groundwater for drinking-water purposes. It includes wells where the expected quantity and quality were obtained, where the expected quantity and/or quality were not obtained, and where no groundwater was obtained.
3. Article 2(2) excludes mineral, thermal and medicinal/balneological groundwater and boreholes drilled before the regulation took effect.
4. The driller must submit the annex information within 15 working days after drilling completion (Article 6(1)(a)). The Agency must notify the driller within 10 working days after receiving the information that it has been placed in the hydrogeological database (Article 5(1)(a)).
5. The Agency must create and periodically update a hydrogeological database (Article 5(1)(b)); it may verify or clarify submitted information and may conduct hydrogeological monitoring and laboratory sampling when warranted by location and geological/hydrogeological conditions (Article 5(2)).
6. If monitoring and laboratory analyses have been performed, the well owner may request information about those results (Article 6(2)).
7. The annex contains location, cadastral and UTM WGS84 coordinate fields; owner and driller identity/contact fields; well construction, geological and aquifer fields; static/dynamic levels and yield; and optional field/laboratory sampling results. The annex says the owner's signature confirms personal-data accuracy and consents to sharing personal and well technical information with the Agency.
8. Article 7 describes the hydrogeological database's policy, monitoring, classification, protection and reporting uses. The reviewed text does not itself specify a general public-release licence or make the registry a downloadable sample-level dataset.

## FACT — official Agency notice and unresolved scope wording

The NEA notice dated 2026-09-01 states that household wells on citizens' homestead plots are excluded whether constructed before or after 2026-09-01. Article 2(2) of the decree expressly lists other exclusions but does not separately name that homestead category. The regulation's greater-than-20-metre threshold may matter, but the two texts are not fully reconciled by the material reviewed here.

**Decision:** record this as a legal-clarification requirement. Do not silently infer that every homestead well is in scope or out of scope. The competent authority or qualified Georgian legal reviewer must clarify the relationship between the notice and Article 2.

## INFERENCE — registry is not a water-quality feed

A state registration record can exist without a field sample or laboratory analysis: the annex explicitly allows “not sampled” states. Therefore, registry presence, a successful registration notice, or an absent laboratory result cannot establish potability, safety, legal compliance, or contamination.

The well registry is an administrative/hydrogeological metadata source. It must remain distinct from:
- sample-level groundwater laboratory observations;
- continuous sensor telemetry;
- surface-water monitoring;
- drinking-water supplier compliance at consumer taps.

## INNOVATION — public/private data boundary

The annex includes direct identifiers and high-resolution location fields. The owner's consent described in the annex is directed to sharing information with the Agency; it is not treated here as public-disclosure permission.

AquaSignal now has a public-safe field classification and release gate:

- **Restricted:** personal/tax identifiers, owner/driller names, phone, email, exact address, cadastral code and exact UTM coordinates.
- **Controlled technical:** geological logs, casing/filter construction, aquifer intervals, static/dynamic levels, yield, pump details and sample/laboratory results.
- **Aggregate candidates only:** reporting year, municipality code, depth band, aquifer-unit class and counts. Even these remain blocked from automatic publication and require independent disclosure review.
- **Unknown fields:** fail closed.

No registry rows, personal values, coordinates, cadastral codes or laboratory results were retrieved or added to this public repository. The schema records field names and legal process only.

## REPRODUCED RESULT — deterministic controls

The new closed JSON Schema and unit tests verify:
- strict “greater than 20 m” scope;
- all three drilling outcomes;
- the distinct 15- and 10-working-day clocks;
- the unresolved Agency-notice/decree-text scope wording;
- classification of every annex field;
- blocking of direct identifiers, exact geospatial fields and controlled technical data;
- human disclosure review for aggregate candidates;
- rejection of unknown fields.

These are synthetic software tests of the policy mapping, not tests of the State registry or an Agency database.

## HYPOTHESIS

If registry metadata, monitoring observations and laboratory results are stored as separate evidence types, with a private identity/location vault and a public aggregate-only projection, AquaSignal can support traceable groundwater research without exposing owner data or falsely treating registration as a water-safety result.

## UNTESTED IDEA

After the Agency publishes or provides an authorised data dictionary and explicit reuse conditions, implement a private ingestion adapter with pseudonymous well IDs, field-level access controls, source hashes, retention rules and a separately reviewed aggregate export.

## Limitations

- This is a document-level engineering crosswalk, not legal advice or a legal-compliance finding.
- The state registry payload, database schema, operational data dictionary and reuse/publication conditions were not accessed.
- The household-well scope discrepancy needs official clarification.
- No actual well, sample, laboratory result, aquifer status or water-quality risk was assessed.
- No private dataset or personal data was used; no public-release threshold has been invented.
- No independent external legal or privacy review has been completed. The study remains Preliminary.

## Sources

1. Government of Georgia, Decree No.424, 2026-08-31, Articles 1–8 and annex: https://matsne.gov.ge/ka/document/view/6991245
2. National Environmental Agency, “A new regulation regarding the state registration of groundwater wells for fresh drinking water came into effect on September 1,” 2026-09-01: https://www.nea.gov.ge/Ge/News/2430

## Next steps

1. Obtain written clarification from NEA or a qualified Georgian legal reviewer on the household-well exclusion and greater-than-20-metre threshold.
2. Verify the official registration form and data dictionary version, if published.
3. Determine whether any public data release exists and obtain explicit reuse conditions before retrieval or ingestion.
4. Keep raw identity/location data outside the public repository and validate any future export with an independent disclosure review.
