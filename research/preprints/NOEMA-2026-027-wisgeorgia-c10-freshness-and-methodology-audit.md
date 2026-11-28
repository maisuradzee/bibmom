# NOEMA-2026-027 — WiseGeorgia C10 historical-data freshness and aggregation-method audit

- **ID:** NOEMA-2026-027
- **Date / last updated:** 2026-11-28
- **Status:** Preliminary
- **Stream:** AquaSignal / NOEMA-2026-006
- **Scope:** Public water-quality indicator metadata; Georgian rivers; BOD5 and ammonium; no raw station-level data

## საკვლევი კითხვა

Can the publicly displayed WiseGeorgia C10 indicator be used as a current operational baseline for water-quality early warning, and what do its displayed period, update metadata and aggregation rules permit us to conclude?

## ადამიანური სარგებელი და პრიორიტეტი

- **ვის ეხმარება:** water-monitoring analysts, environmental authorities and communities that rely on timely, correctly scoped water-quality information.
- **სავარაუდო მასშტაბი:** potentially national because the indicator is presented as a national river-quality summary; this audit does not estimate exposed population or current contamination.
- **გადაუდებლობა:** medium; stale historical context can mislead prioritisation if mistaken for current operational data.
- **ზიანის/სარგებლის მექანიზმი:** clearly labelling historical coverage prevents old aggregates from being used as current signals and directs effort toward obtaining recent, quality-controlled observations.
- **წარმატების საზომი:** a deterministic metadata gate that rejects the 2004–2018 C10 snapshot as a current operational baseline while preserving its historical context and methodological caveats.

## მოკლე შეჯამება

The official WiseGeorgia C10 page describes BOD5 and ammonium data for **2004–2018**, identifies **17 rivers and 48 monitoring points**, and says sampling is mainly monthly. Its metadata section lists publication and last update as **June 2020** and declares annual update frequency. Separately, the related-indicators list displays **13.04.2021** beside C10 but does not label that date as publication or last update. The validator preserves both dates without reinterpreting the related-list date. The explicit last-update field is 77 months old as of 2026-11-28; the unlabelled related-list date is 67 months old. The data period ended in 2018. This page is historical context only; the metadata ambiguity does **not** prove that the NEA monitoring network stopped or that newer datasets do not exist elsewhere.

The page also documents station-level annual averaging, basin/national aggregation, gap filling up to three years and a complete-series rule for aggregate time series. These choices must be retained when interpreting the historical trend.

## მტკიცებულების ეტიკეტები

- **FACT:** the official WiseGeorgia C10 page names BOD5 and ammonium, reports a 2004–2018 period, 17 rivers, 48 monitoring points, mostly monthly sampling, publication in June 2020, an explicit last-update field in June 2020 and an annual update-frequency field. The related-indicators list separately displays 13.04.2021 beside C10 without defining the date's meaning.
- **FACT:** the page says station annual series are calculated from within-year sample means; basin and national series are means of station annual time series; only complete gap-filled series enter the aggregate series to keep the same monitoring points; gaps up to three years are interpolated and first/last values extrapolated; series with more than three consecutive missing years are excluded.
- **FACT:** the 2016–2018 class analysis includes monitoring points with data in that window regardless of the number of years with data.
- **REPRODUCED RESULT:** the committed metadata snapshot and deterministic validator classify the data period as historical-only. The explicit last-update field is 77 months old; the unlabelled related-list date is 67 months old. Both are retained separately and the ambiguity is surfaced.
- **INFERENCE:** this specific public indicator page is not a current operational baseline for 2026 alerting. The conclusion applies to this page's displayed coverage and metadata, not to the full NEA/WIS monitoring network.
- **HYPOTHESIS:** newer station-level data or a replacement indicator may exist in other NEA/WIS channels or in a non-indexed attachment; this has not been verified.
- **UNTESTED IDEA:** build a source-by-source WIS freshness inventory that records period end, publication/update metadata, method version, QA/QC and station coverage without ingesting private site coordinates.

## არსებული ცოდნა და წყაროები

1. **Primary official indicator:** Ministry of Environmental Protection and Agriculture of Georgia, WiseGeorgia, C10 — “Biochemical oxygen demand (BOD5) and ammonium concentration in Georgian rivers.” Page metadata: published June 2020, last updated June 2020, declared annual update frequency; accessed 2026-11-28. https://wis.mepa.gov.ge/Wis/C10?Id=2121
2. **Primary legal source:** Government of Georgia Decree №447 (2026-09-15), Articles 3(2), 4, 5 and 6. It requires standardised, representative, risk-based and time-comparable monitoring and standardised data storage/access. https://matsne.gov.ge/ka/document/view/7000572

The legal act describes the current monitoring framework; it does not authenticate or update the older C10 indicator page.

## მონაცემთა წარმოშობა და საჭიროებები

- **Data source / owner:** WiseGeorgia indicator page; underlying indicator data are attributed to the National Environmental Agency and the Ministry, within the ENI SEIS II East project.
- **Version / period / coverage:** C10; 2004–2018; 17 rivers and 48 monitoring points as stated on the page.
- **Acquisition / licence:** public web-page metadata inspected in read-only mode; no bulk download or raw station observations were retrieved.
- **SHA-256 / manifest:** the frozen JSON snapshot and schema are committed; no hash is claimed for the live web page or underlying raw data.
- **Units / QA:** BOD5 in mg O2/L at 20°C after five-day incubation; ammonium in mg NH4-N/L. The page reports method-error estimates but does not provide a downloadable station-level QA/QC table in this audit.
- **Transformations:** no concentration values were recalculated. Only source metadata and the source's own methodology description were frozen.
- **Privacy:** no station-level rows, exact coordinates, personal data or restricted attachments are included.
- **Still needed:** current authorised NEA/WIS station-level or aggregate data after 2018, sampling and method versions, QA/QC flags, missingness, current point counts and a clear licence/access route.

## ჰიპოთეზა და კონკურენტი ახსნები

**Hypothesis:** a current WIS/NEA dataset exists outside this historical C10 page and can provide a newer operational baseline.

**Alternative explanations:** the C10 page may be intentionally static or superseded; the annual update-frequency field may be generic metadata rather than a guarantee that this specific page is refreshed every year. A newer dataset may exist but be unpublished, separately hosted or available only by request. The page's stale metadata alone cannot distinguish these explanations.

## შემოწმების მეთოდი

- **Protocol:** direct inspection of the official WiseGeorgia C10 page and its methodology/metadata sections on 2026-11-28; freeze only public metadata.
- **Code / command:** `noema_core/historical_indicator_freshness.py`; `tests/test_aquasignal_wisgeorgia_c10_freshness.py`.
- **Environment:** deterministic Python date arithmetic and JSON Schema Draft 2020-12 validation; no network call is required by the test.
- **Baseline / comparator:** the page's declared annual update interval (12 months) versus its displayed last-update month.
- **Tolerance:** exact month arithmetic; no statistical estimate is produced.
- **Exclusions:** no raw observations or site-level data were retrieved or inferred.


## კონკურენტი ახსნები და დამოუკიდებელი გამეორება

- **დამოუკიდებელი გამეორება:** ამ ციკლში არ ჩამოტვირთულა NEA-ს raw station-level export და არ გამეორებულა C10-ის 2004–2018 კონცენტრაციების აგრეგაციები. მხოლოდ ოფიციალური გვერდის საჯარო მეტამონაცემები და მისივე აღწერილი მეთოდოლოგია შემოწმდა.
- **კონკურენტი ახსნა:** C10 გვერდი შეიძლება იყოს განზრახ ისტორიული/სტატიკური ინდიკატორი, ხოლო უფრო ახალი მონაცემები სხვა WIS გვერდზე, NEA ანგარიშში ან უფლებამოსილი მოთხოვნის გზით არსებობდეს.
- **განმასხვავებელი მტკიცებულება:** საჭიროა ოფიციალური post-2018 dataset ან წერილობითი NEA დადასტურება, რომელშიც ჩანს პერიოდი, წერტილების რაოდენობა, მეთოდების ვერსია, QA/QC და წვდომის პირობები.

## შედეგები და ინტერპრეტაცია

The deterministic snapshot records the explicit last-update month 2020-06 (77 months before 2026-11) and a separate unlabelled related-list date 2021-04-13 (67 months before the as-of month). The latter is not treated as an update date because the source does not label it. The explicit update field exceeds the declared 12-month interval. The displayed data period ends in 2018, so the snapshot is classified as historical-only and current operational use is denied.

The source itself cautions that some year-to-year variation may reflect smaller annual sample counts at some rivers. Its gap-filling and complete-series rules also affect interpretation of the aggregate time series; this audit does not recompute or independently validate those historical concentrations.

## ინოვაცია / პრაქტიკული გადაწყვეტა

- **Prototype:** a metadata-only freshness gate that distinguishes historical data coverage from page metadata age.
- **Human benefit:** prevents a dated public indicator from being silently treated as a real-time water-safety signal.
- **Feasibility:** low-cost deterministic validation; it can be extended to other public WIS indicators.
- **Safety:** no automatic warning, potability decision, compliance statement or site-level risk classification.
- **Rollback:** remove the metadata-only gate without changing raw water-quality records.
- **Next test:** obtain an authorised post-2018 dataset and compare its coverage, method version and QA/QC with the C10 historical indicator.

## შეზღუდვები და გაურკვევლობები

- The 2004–2018 period and June 2020 update metadata apply only to this C10 page.
- The page's annual update-frequency field does not prove that the underlying monitoring network or other datasets were not updated.
- The indicator covers BOD5 and ammonium, not all chemical, microbial or drinking-water parameters.
- No raw station-level observations, station coordinates, sample counts by year or current NEA data export were retrieved.
- The page's interpolation/extrapolation rules and aggregate-series selection are documented as source methodology but were not independently re-run.
- No current water-quality status, potability, regulatory compliance or public-health outcome is inferred.
- Independent hydrological/statistical review and access to current data remain outstanding.

## დასკვნა

We know that the public C10 page displays historical 2004–2018 data and page metadata last updated in June 2020 despite an annual update-frequency label. We reproduced the metadata-age classification in a deterministic validator. We infer only that this page is not a current 2026 operational baseline. Whether newer NEA/WIS data exist remains a hypothesis requiring direct verification. A wider WIS freshness inventory remains an untested idea.

## წყაროები

- WiseGeorgia C10: https://wis.mepa.gov.ge/Wis/C10?Id=2121
- Government Decree №447/2026: https://matsne.gov.ge/ka/document/view/7000572

## ცვლილებების ისტორია

- 2026-11-28: public metadata audit, frozen snapshot, closed schema, deterministic freshness validator and regression tests added; status Preliminary.
