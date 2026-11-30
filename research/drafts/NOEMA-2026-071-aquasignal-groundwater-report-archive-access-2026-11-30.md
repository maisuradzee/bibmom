# NOEMA-2026-071 — AquaSignal groundwater-report archive access boundary

- **კვლევის ID:** NOEMA-2026-071
- **ქვეკვლევა:** NEA 2021–2025 groundwater report archive access
- **სტატუსი:** Preliminary evidence note
- **თარიღი:** 2026-11-30

## საკვლევი კითხვა

Does the official NEA announcement expose a reusable, retrievable and integrity-verifiable archive for the 2021–2025 groundwater monitoring report and nitrate-risk field methodology?

## FACT

- NEA's official announcement dated 2026-11-26 states that the 2021–2025 groundwater monitoring report and nitrate-risk field methodology were prepared.
- The announcement page exposes a RAR archive link on the official MEPA FTP host.
- The current reader returned an unsupported `application/octet-stream` content-type result for the archive link; the container download attempt also failed.
- No archive bytes, byte length, SHA-256, internal file inventory or reuse licence were obtained.

## INFERENCE

A public link is evidence that an archive is listed, not proof that its bytes were retrieved, integrity-checked, licensed for reuse or safe for redistribution.

## მეთოდი ან ექსპერიმენტის გეგმა

1. Read the official NEA announcement page.
2. Follow the exact linked FTP archive URL.
3. Record reader and container retrieval outcomes separately.
4. Do not infer archive size or checksum from a web listing.
5. Require byte-level SHA-256, internal file inventory, privacy classification and reuse terms before ingestion.

## ადამიანური სარგებელი

A verified groundwater-monitoring report could support more transparent water-quality risk assessment, but only if the underlying observations, methodology and reuse terms can be checked.

## რისკები და შეზღუდვები

- RAR payload was not retrieved.
- Archive contents, date coverage, station identifiers and data dictionary are unknown.
- The licence/reuse terms are not established.
- No nitrate concentration, station trend or water-safety conclusion is inferred from the announcement alone.

## საინჟინრო გადაწყვეტილება

The AquaSignal evidence record now stores the exact archive URL, listing source, retrieval status, null byte count and digest, unestablished reuse licence, and a fail-closed `ingestion_decision=blocked`. The JSON Schema and tests prevent the public record from claiming successful ingestion without new evidence.

## შემდეგი ნაბიჯები

Retrieve the archive through an authorized and technically compatible path, inspect its internal file list and licence, classify personal/geospatial fields, compute SHA-256 on the exact bytes, and only then decide whether any sanitized public derivative is permissible.

## წყაროები

- https://nea.gov.ge/ajs/News/3461
- https://ftp.mepa.gov.ge/Public/NEA/



## შემოწმების სტატუსი

- Official listing page verified; archive payload not retrieved.
- Archive byte length and SHA-256 remain null; reuse licence is not established.
- Ingestion and redistribution remain blocked.
- This is a preliminary evidence note, not a water-quality assessment or independent legal review.
