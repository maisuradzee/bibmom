# NOEMA-2026-076 — MEPA GIS catalogue: public classification versus verified access for groundwater station metadata

- **Date:** 2026-11-30
- **Status:** Preliminary
- **Research stream:** AquaSignal / NOEMA-2026-006
- **Pillars:** DISCOVERY / RESEARCH / INNOVATION
- **Evidence snapshot:** `data/noema-006/nea-gis-catalogue-access-2026-11-30.json`

## Research question

Does the official MEPA spatial-data catalogue provide a retrievable, reusable groundwater monitoring dataset, or does it currently provide only public catalogue metadata for a station-location layer?

## FACT — official catalogue record

The official MEPA GIS catalogue page 7 displays records 91–96 of 96. The NEA122 row is dated 2026-03-06 and describes groundwater observation points for fresh groundwater monitoring. It labels the layer public and free, gives point geometry and the exact layer name `Groundwtaer_Monitoring_Stations_NEA`, lists final-product storage as an SQL SDE server and personal computer, gives server `GISSQLFC01`, and shows no portal-placement URL (the catalogue cell is “-”). The source spelling is preserved rather than silently corrected.

The adjacent NEA123 hydrological-station and NEA124 meteorological-station rows are also public/free point layers. They likewise list SQL SDE/personal-computer storage and no portal-placement URL. They are contextual station-location records, not evidence of water-quality sample results. As a same-page field control, the unrelated MEPA125 row contains an explicit portal map URL (`https://portal.mepa.gov.ge/Ge/user/map/9`) in that column. This supports the narrow inference that the dash for NEA122–124 is a recorded absence in the catalogue's portal-placement field, not a missing column; it still does not rule out another authorised access route.

Source: [MEPA GIS spatial-data catalogue, page 7](https://portal.mepa.gov.ge/Ge/User/data?Links-page=7), accessed 2026-11-30.

## REPRODUCED RESULT — metadata-only classification

A frozen public metadata snapshot was transcribed into a closed JSON Schema and checked by unit tests. The access classifier returns `public_catalog_metadata_only` for all three records. None is ingestion-eligible because no payload, data dictionary, reuse terms or authorised access reference has been verified.

The tests also verify that a synthetic record becomes ingestion-eligible only when all four independent gates are true: payload retrieved, data dictionary verified, reuse terms verified and an HTTPS authorised access reference recorded. This is a software-contract test using synthetic data, not a test of NEA's production service.

Reproduce:

```bash
python -m unittest discover -s tests -p 'test_aquasignal_gis_catalogue_access.py' -v
```

## INFERENCE

“Public” and “free” are catalogue sharing/price labels. They do not, by themselves, establish that the underlying payload is downloadable, that a public API or map service exists, that the layer contains sample-level measurements, or that reuse conditions have been granted. The absence of a portal-placement URL in these three rows is an access-path gap in the catalogue record. The same-page MEPA125 control shows that the field can contain an explicit map URL, but this remains a catalogue-level observation and is not proof that the groundwater layer is unavailable through every other authorised route.

This distinction is consistent with the FAIR principles: findability, accessibility, interoperability and reusability are separate properties, and machine-actionable metadata should make access and use conditions explicit. DCAT 3 provides a W3C vocabulary for describing datasets and data services in interoperable catalogues. These sources inform the proposed metadata design; they do not establish that the MEPA portal conforms to either standard.

## INNOVATION — fail-closed catalogue access gate

AquaSignal now classifies public/free catalogue rows with no retrieved payload as `public_catalog_metadata_only`. It blocks ingestion until an authorised access reference, payload, data dictionary and reuse terms are all independently verified. Station-location metadata remains separate from sample-level groundwater observations and potable-network compliance records.

## Human impact and priority

A stable, reusable groundwater station registry could improve station-to-sample matching, spatial coverage checks and monitoring continuity. The current public record does not yet enable those tasks automatically. Priority is **medium-high** because it is a concrete dependency for water-monitoring data integration, but the human benefit of any downstream alert remains untested.

## Required data and next steps

Request or locate, through an official channel:
1. a public service/download URL or documented authorised transfer route;
2. the data dictionary, stable station identifiers and coordinate reference system;
3. active/retired station status and temporal validity;
4. update cadence and revision history;
5. reuse licence/terms and any coordinate-sensitivity restrictions;
6. an explicit crosswalk from station locations to sample/result records.

Do not infer nitrate concentrations, potability, sample frequency or legal compliance from this station-location layer.

## Limitations

- Only public catalogue metadata was reviewed; no GIS payload, service endpoint or API response was retrieved.
- No coordinate reference system, field schema, station history or sample-level observations were inspected.
- The catalogue page's public/free labels were transcribed, not legally interpreted as an open-data licence.
- No personal contact fields from the catalogue were copied into the public snapshot.
- The result is a metadata-access audit, not an assessment of groundwater quality or network performance.
- No field validation or independent external review has been completed.

## Sources

1. Ministry of Environmental Protection and Agriculture of Georgia, [MEPA GIS spatial-data catalogue, page 7](https://portal.mepa.gov.ge/Ge/User/data?Links-page=7), records 91–96 of 96; accessed 2026-11-30.
2. Wilkinson, M.D. et al. (2016). “The FAIR Guiding Principles for scientific data management and stewardship.” *Scientific Data* 3, 160018. https://doi.org/10.1038/sdata.2016.18
3. W3C (2024-08-22). “Data Catalog Vocabulary (DCAT) — Version 3.” W3C Recommendation. https://www.w3.org/TR/vocab-dcat/

## Publication decision

Preliminary only. The catalogue metadata and software contract are reproducible, but the underlying dataset, licence, schema, independent review and operational utility remain unverified.


## Implementation safety review — 2026-11-30

A code review found that the first version treated the presence of an HTTPS string plus caller-supplied metadata booleans as sufficient for `ingestion_eligible`. A URL is a locator, not proof that the issuer is authorised or that the transfer/reuse permission is authentic.

The gate was hardened before merge:

- HTTPS URL shape validation rejects non-HTTPS, missing-host, user-info and control-character references; it does not authenticate the URL.
- A complete metadata record now returns `authorization_review_required` unless an explicit trusted authorization-verifier callback is supplied.
- A verifier that rejects or raises an exception fails closed as `authorization_not_verified`.
- Synthetic tests prove that an arbitrary `https://example.org/...` URL and true metadata flags alone cannot authorise ingestion.

The callback is an explicit integration trust boundary, not an authorization service implemented by this module. No trusted verifier is configured for NEA122–124, so their current classification remains `public_catalog_metadata_only` and ingestion remains blocked. Any future verifier must validate a separately authenticated authorization record, its scope/purpose, payload digest, data dictionary and reuse conditions; it must not trust a caller-created boolean or public URL alone.


## Run108 — official monitoring-network context

A separate source snapshot now records three NEA statements without merging their denominators:

- **FACT, 2021-03-17:** NEA reported seven automatic groundwater stations on wells in the Alazani artesian basin, across Gurjaani, Sighnaghi, Kvareli and Lagodekhi, with automatic submission of measurements to the Agency.
- **FACT, 2025-09-18:** NEA reported 72 groundwater monitoring water-points, separately from 238 surface-water monitoring locations and 12 Black Sea monitoring locations.
- **FACT, 2026-06-09:** NEA described field training at automatic groundwater stations in Tianeti Municipality, including equipment use and data registration/documentation.

**INFERENCE:** these official statements support the existence of an operating groundwater-monitoring programme, but they do not establish that NEA122 is the same station set, that the 2021 seven stations are included in the 2025 72 water-points, or that a public telemetry/API feed is available. The figures are not a 7-to-72 growth trend. The GIS catalogue's missing portal-placement URL remains an access-metadata gap, not evidence that the monitoring network is absent.

Frozen context snapshot: data/noema-006/nea-groundwater-network-context-2026-11-30.json. The schema and tests preserve source-reported units, dates and matrix boundaries.


## Run109 — statutory separation of environmental monitoring and drinking-water control

**FACT — Water Resources Management Law, Article 32(3):** the National Environmental Agency (NEA) conducts state water monitoring and supplies quantitative and qualitative observation data to interested parties on request. It also regularly disseminates hydrological forecasts/warnings and information about water-body pollution.

**FACT — the same Law, Article 31(3):** the National Food Agency (NFA) carries out state control of drinking-water quality and provides consumers with information about drinking-water quality status. The cited clause does not itself establish an open raw-sample API or automatic third-party access to microdata.

**FACT — Government Decree No.447, Article 3(2)(a)-(c):** NEA prepares the annual state water-monitoring plan for ministerial approval by 1 December, stores monitoring data in standardised formats and provides access subject to environmental-information access, data-protection and confidentiality laws.

**INFERENCE:** AquaSignal must maintain two separate authority routes: NEA for environmental state-monitoring observations and NFA for drinking-water quality state-control information. A statutory role match does not grant access, establish reuse permission, or make the two datasets interchangeable. A groundwater station-location layer is also not a sample-result time series.

**REPRODUCED RESULT:** a closed-schema legal crosswalk and unit tests now verify the NEA/NFA role mapping, reject crossed authorities and unknown purposes, and enforce that no role match can set `data_release_authorized=true`. This is a software-contract test, not a test of an agency service or a legal determination.

### 2027 monitoring-plan deadline checkpoint

At the 2026-11-30 snapshot the 2027 plan submission deadline (2026-12-01) had not elapsed. The checked public pages did not expose a submission receipt, approved instrument or published plan. These absences are recorded as `unverified`; no non-submission or non-compliance conclusion is made. The next review should occur after the deadline and should separately check submission, ministerial approval, publication and implementation.

### Safety and limitations

- No agency data request was submitted and no water sample, station payload, personal record or private well-registry row was obtained.
- The cited law supports the NEA/NFA role distinction, not unrestricted disclosure of raw records.
- NFA's consumer-information role is not treated as proof that raw laboratory microdata are public.
- The 2027 plan status is a pre-deadline snapshot, not a compliance finding.
- The crosswalk is a research aid, not legal advice; obtain written agency/legal clarification for edge cases.

### Sources

1. [Water Resources Management Law of Georgia, Articles 31(3) and 32(3)](https://matsne.gov.ge/ka/document/view/5846594), consolidated text accessed 2026-11-30.
2. [Government Decree No.447, Article 3(2)(a)-(c)](https://www.matsne.gov.ge/ka/document/view/7000572), accessed 2026-11-30.
3. [MEPA GIS catalogue, page 7](https://portal.mepa.gov.ge/Ge/User/data?Links-page=7), accessed 2026-11-30.
4. [NEA groundwater monitoring report announcement](https://nea.gov.ge/ajs/News/3461), 2026-11-26.
