# AquaSignal — Decree 424 private well-registry boundary

## Purpose

Define a safe architecture for any future use of the state well-registration process under Government Decree No.424. This document contains no registry records, personal data, exact coordinates or private endpoints.

## Separate evidence domains

1. **Administrative well registry:** owner/driller declarations, drilling metadata, construction and geological fields.
2. **Hydrogeological monitoring:** field observations and measurements collected by the Agency where monitoring is performed.
3. **Laboratory result:** a sample-linked analytical result with matrix, analyte, units, method, laboratory, QA/QC and reporting-limit metadata.
4. **Drinking-water compliance:** supplier-specific consumer/tap sampling under the applicable drinking-water regime.
5. **Sensor telemetry:** time-series observations with calibration, freshness, device and maintenance provenance.

A registration row is not a sample. A sample is not automatically a consumer-tap compliance result. No domain may be silently substituted for another.

## Private ingestion boundary

- Accept records only through an Agency-authorised channel and only after the access purpose and reuse conditions are documented.
- Keep direct identifiers, owner/driller contacts, exact addresses, cadastral codes and exact UTM coordinates in a restricted private store.
- Use a random internal well key for analytical joins; do not derive it from a personal number, cadastral code or coordinates.
- Store the original source file, schema/version, receipt date, SHA-256, authority, permitted purpose, retention rule and transformation lineage in the private provenance record.
- Keep the consent described in the annex scoped to Agency sharing; do not treat it as public-release consent.
- Keep sample and laboratory results separate from the registration form. Preserve “not sampled” as a distinct state; never replace it with zero or “safe”.

## Public projection

The public repository may contain:
- the legal crosswalk and field names;
- synthetic tests and schemas;
- non-identifying aggregate candidates after independent disclosure review.

The public repository must not contain:
- personal or tax identifiers;
- owner/driller names, phone numbers or email addresses;
- exact addresses, cadastral codes or exact coordinates;
- raw geological logs, well construction records or sample-level laboratory results without a separate legal and disclosure review.

Aggregate candidates are not automatically publishable. Small-cell disclosure, rare well types and spatial re-identification risks require a reviewer to examine the actual release context. No numeric suppression threshold is asserted by this document.

## Legal scope guard

The decree's Article 2 covers freshwater-drinking-water boreholes deeper than 20 m and includes successful, unsuccessful and dry drilling outcomes. Article 2(2) excludes mineral/thermal/medicinal waters and boreholes drilled before the effective date. The NEA notice also states an exclusion for household wells on citizens' homestead plots before or after the effective date. Because that household wording is not separately enumerated in Article 2(2), the boundary remains unresolved; the software must not decide it.

## Operational gates

- Registry access: not verified until the payload, official data dictionary, authority and reuse terms are documented.
- Privacy classification: deny unknown or restricted fields.
- Sample linkage: require a unique pseudonymous sample identifier and compatible water matrix/time/method.
- Public export: human disclosure review required even for aggregate-candidate fields.
- Water safety: no safety/potability conclusion from registration status or missing laboratory results.

## Recovery and audit

Keep source hashes and schema versions with each private ingestion batch. Backups of the private store must be encrypted and access-controlled; restoration must be tested in an isolated environment. Public Git history is not a private archive and must never be used to store restricted source files.
