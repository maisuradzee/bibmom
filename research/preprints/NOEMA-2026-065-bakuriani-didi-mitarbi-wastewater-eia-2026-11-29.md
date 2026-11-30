# NOEMA-2026-065 — Bakuriani and Didi Mitarbi wastewater EIA: process chronology and public-review evidence

**Date:** 2026-11-30 · **Version:** 1.2 · **Status:** Preliminary · **Stream:** NOEMA-2026-009 / Global WASH  
**Evidence boundary:** official notice and portal metadata only; the current EIA report's technical contents have not been extracted or reviewed.

## Research question

What can be verified about the current environmental-impact-assessment process for the United Water Supply Company project to build and operate a sewerage system and wastewater treatment plant in Bakuriani and Didi Mitarbi, and what evidence is still needed before assessing environmental or public-health effects?

## Why this matters

A sewerage and treatment project can materially affect sanitation, receiving-water quality and downstream users. The current process has a time-bound public-participation window. This creates a concrete opportunity to ensure that design assumptions and later operating commitments are traceable.

**Priority assessment:** high procedural urgency because a public hearing is scheduled for 29 December 2026 and written comments are accepted through 20 January 2027. The project's actual environmental risk, design adequacy and likely health benefit are **not assessable** from the notice alone.

## Verified process chronology

The official Environmental Assessment Portal's project record lists four procedure events:

| Procedure | Portal status | Status date |
|---|---|---:|
| Scoping | Completed | 2023-10-25 |
| Environmental impact assessment | Terminated | 2024-09-30 |
| Scoping | Terminated | 2023-07-11 |
| Environmental impact assessment | Active | 2026-11-19 |

The portal's related-documents table additionally lists a **deficiency letter no. 2939**, registered on 30 September 2024, the same date as the terminated EIA procedure. Its contents were not extracted, so a causal link between the letter and termination is **unverified**. The portal also lists a 7 July 2023 letter no. 21/5320 on termination of administrative proceedings, a 4 September 2023 scoping public-hearing notice, a 24 October 2023 scoping conclusion no. 584/ს, and the 19 November 2026 EIA public-hearing notice. These are document metadata, not inspected document contents. The active 2026 procedure is not evidence that a permit has already been granted.

The National Environmental Agency (NEA) notice identifies:
- **Applicant:** United Water Supply Company of Georgia LLC.
- **Project:** construction and operation of the sewerage system and wastewater treatment plant.
- **Locations:** Bakuriani and Didi Mitarbi, Borjomi Municipality.
- **Public hearing:** 29 December 2026, 14:00, Bakuriani cinema building.
- **Written comments:** accepted through 20 January 2027 inclusive.
- **Submission route:** NEA, 150 David Aghmashenebeli Avenue, Tbilisi, or eia@mepa.gov.ge; the notice asks email submissions to name the National Environmental Agency as addressee.

## Evidence classification

- **FACT:** the applicant, project description, locations, procedure statuses/dates, hearing date/time/venue and written-comment deadline appear in the official NEA notice and portal record.
- **FACT:** the portal records a prior EIA procedure as terminated on 30 September 2024 and lists a same-day deficiency letter no. 2939. The letter body was not extracted; the relationship between the letter and termination is not established.
- **REPRODUCED RESULT:** the four-event chronology and deadline ordering are encoded in a closed JSON record and checked by deterministic tests. This is reproduction of published metadata, not a reproduction of environmental measurements.
- **INFERENCE:** the same-date deficiency-letter metadata makes retrieval of document no. 2939 a priority, but does not establish that it caused the EIA procedure to terminate. The live public-review period makes document accessibility and a traceable response-to-comments register important for procedural accountability.
- **HYPOTHESIS:** document no. 2939 may explain or relate to the 30 September 2024 EIA status change; this remains untested until the letter is read. Separately, if influent flow or pollutant loads vary substantially between low- and high-occupancy periods, a design assessed only against average flow may understate peak operating requirements. This must be tested from local population-equivalent, flow and load series.
- **UNTESTED IDEA:** an EIA-to-operations evidence ledger could map each approved commitment to a responsible operator, monitoring variable, sampling frequency, limit source, public evidence and post-commissioning verification.

## Peer-reviewed context — not a local finding

Pasciucco, Pecorini and Iannelli's study of three full-scale wastewater treatment plants in an Italian tourist area found higher environmental impacts under high-season loading than low-season loading in the studied plants. The authors also report sensitivity to plant size and operational conditions. This supports asking for seasonally disaggregated design and monitoring evidence; it does **not** establish that Bakuriani or Didi Mitarbi has a seasonal overload or that the same effect size applies in Georgia.

Citation: Pasciucco, F., Pecorini, I. & Iannelli, R. (2023). “A comparative LCA of three WWTPs in a tourist area: Effects of seasonal loading rate variations.” *Science of the Total Environment*, 863, 160841. https://doi.org/10.1016/j.scitotenv.2022.160841

## EIA review matrix — questions, not findings

Before assessing the project, the EIA and any subsequent environmental decision should be checked for:

1. **Design basis:** average, peak-day and peak-hour flows; population equivalent; infiltration/inflow; seasonal occupancy assumptions; design horizon and reserve capacity.
2. **Collection coverage:** service-area map at a privacy-safe scale, planned connections, unserved areas, pumping stations, overflow and bypass pathways.
3. **Treatment process:** process train, redundancy, cold-weather performance, energy dependency, standby power, maintenance and operator competence.
4. **Effluent and receiving water:** exact receiving-water body and discharge point in the controlled EIA record; baseline upstream/downstream quality; legally applicable discharge limits and their source; dilution/low-flow assumptions.
5. **Monitoring:** parameters, sampling points, frequency, laboratory/method, QA/QC, reporting limits, exceedance notification and public reporting.
6. **Sludge and screenings:** quantities, stabilisation, storage, transport, final treatment/disposal or authorised reuse, and leachate controls.
7. **Stormwater and climate resilience:** flood/snowmelt ingress, landslide or access disruption, extreme precipitation, emergency storage and safe bypass prevention.
8. **Alternatives and cumulative effects:** centralised/decentralised alternatives, construction impacts, downstream users, cumulative loads and residual impacts.
9. **Public participation:** accessible EIA and non-technical summary, comments register, reasoned responses and a traceable final decision.

Do not invent numerical limits. Store each threshold only with the applicable legal instrument, version, water matrix and discharge point.

## Innovation prototype

The accompanying metadata contract introduces a five-state evidence ladder:

`not_assessed → documented_in_EIA → approved_in_decision → implemented → operationally_verified`

An item cannot advance merely because it appears in a proposal. Each transition must cite a dated document or an independently checkable operational record. The prototype is metadata-only; it does not score pollution, issue alerts, certify compliance or replace the regulator.

## Limitations and blockers

- The NEA notice and the portal's procedure and related-document metadata tables were inspected; the active EIA report, non-technical summary, maps, technical annexes and the bodies of linked letters/notices were not extracted.
- The portal text view exposes document numbers, categories and registration dates but not the linked document payloads in a form this run could inspect. This is a retrieval limitation, not proof that the documents are unavailable.
- No design capacity, influent/effluent measurements, receiving-water baseline, discharge point, sludge route, construction schedule or environmental decision was verified.
- No local population, seasonal occupancy, tourism or wastewater-flow dataset was obtained.
- The content of deficiency letter no. 2939 and its causal relationship, if any, to the 2024 EIA termination are unknown.
- The peer-reviewed tourist-area studies are external context only; their values must not be transferred to Georgia.

## Next steps

1. Retrieve the complete current EIA report, non-technical summary, maps and annexes from the official portal or an agency-provided copy; record version, page count and SHA-256.
2. Reconcile the 2023 scoping conclusion and 2024 termination document with the 2026 active EIA procedure, without assuming the cause of termination.
3. Extract design flow/load tables and the receiving-water/discharge framework; verify each standard against the current Georgian legal instrument.
4. Review the 29 December 2026 hearing record and the 2027-01-20 comment deadline; capture the official response-to-comments and final decision when published.
5. Only after approval/commissioning, seek authorised aggregate operating data for flow, effluent quality, bypass events, sludge disposition and receiving-water monitoring.

## Primary and peer-reviewed sources

1. National Environmental Agency of Georgia. Public-hearing notice for the Bakuriani and Didi Mitarbi sewerage and wastewater-treatment project, notice opened 19 November 2026. https://nea.gov.ge/ajs/GZSH/7188
2. Environmental Assessment Portal of Georgia. Project record and procedure chronology. https://ei.gov.ge/ka/info/c8b42fe7-7634-40d5-b428-aa58e2340f53
3. Pasciucco, F., Pecorini, I. & Iannelli, R. (2023). *Science of the Total Environment*, 863, 160841. https://doi.org/10.1016/j.scitotenv.2022.160841

**Publication status:** Preliminary. Independent environmental-engineering and legal review is required before any compliance or impact conclusion.


## Run99 addendum — historical design baseline versus 2026 construction and EIA scopes

### Newly inspected official project material

The United Water Supply Company of Georgia's public technical assignment (PDF, issue date not visible in the extracted text) identifies ADB Urban Services Improvement Investment Program MFF Tranche 6 as the financing context for consultancy work. It separates three work packages: (1) Bakuriani sewerage-network rehabilitation/construction and detailed design; (2) feasibility study and DBO tender preparation for a Bakuriani wastewater-treatment plant; and (3) preliminary water-supply and wastewater design for Didi Mitarbi. The document describes itself as a feasibility/design/tender scope, not a current as-built or operating report.

Its historical baseline says Bakuriani had a 21 km sewer network; the old treatment plant dated from the 1970s and was nonfunctional; Didi Mitarbi had no centralized sewerage; and some main collectors were described as being in poor condition, with ceramic and asbestos materials reported. The issue date is not visible in the inspected text. These statements are therefore retained as historical design-baseline evidence only, not as verified 2026 asset conditions. The source's climate paragraph contains an apparent temperature-text anomaly, so no August temperature value is reused.

A separate official UWSCG update dated 22 July 2026 reports 43% progress for the Bakuriani first-zone water-supply and sewerage works, with 19.3 km of water-supply and 17.3 km of sewerage network arranged, and a project budget above GEL 50.6 million. This is a company progress statement, not an as-built certificate or commissioning record. The exact relationship between this first-zone package and the active 19 November 2026 EIA procedure has not been established. The two descriptions must not be silently merged or treated as proof of either a permitting defect or full EIA coverage.

The Environmental Information and Education Centre's archive also records a scoping-stage public-hearing notice published 4 September 2023, with a hearing on 22 September 2023 and written comments accepted through 25 September 2023. The scoping report body was not extracted. Continuity between that 2023 process, the 2024 terminated EIA row and the 2026 active EIA procedure remains unverified.

### Peer-reviewed seasonal-load context

Pilz et al. (2024) studied the Montafon WWTP in Austria using a dynamic simulation calibrated against full-scale operating data from three winter-tourism seasons. The paper reports short-term COD and nitrogen load increases by factors of 4–5, combined with wastewater temperatures below 12°C, as a treatment challenge. This is relevant to the questions that should be asked of a mountain-resort EIA: peak-hour/peak-day flows, event-scale COD and NH4-N loads, low-temperature nitrification capacity, energy and sludge controls. It is not a Bakuriani measurement, and neither its load factor nor its operating setpoints may be transferred to Georgia without local time-series and process-design evidence.

### Run99 evidence classification

- **FACT:** the public UWSCG technical assignment separates Bakuriani sewer-network design, Bakuriani WWTP DBO procurement preparation and Didi Mitarbi preliminary water/wastewater design; it contains the historical baseline described above, with no visible issue date in the inspected text.
- **FACT:** UWSCG's 22 July 2026 first-zone update reports 43% progress and 17.3 km sewerage network arranged (plus 19.3 km water-supply network); this is a progress statement, not verified commissioning.
- **FACT:** the EIEC archive records the 2023 scoping hearing and written-comment dates.
- **REPRODUCED RESULT:** the added JSON snapshot and closed schema preserve these four source records and their date/scope caveats; unit tests reject any attempt to equate first-zone progress with the 2026 EIA boundary.
- **INFERENCE:** a project-scope reconciliation is necessary across the historic technical assignment, 2023 scoping, 2024 terminated procedure, 2026 first-zone construction update and 2026 active EIA. This is an evidence gap, not a finding of unlawful work.
- **HYPOTHESIS:** if Bakuriani experiences similar short-duration winter peaks and low wastewater temperatures, nitrification capacity may be challenged; local hourly/daily flow, COD, NH4-N and temperature data are required to test it.
- **UNTESTED IDEA:** a scope-to-permit-to-as-built-to-commissioning ledger that links each asset segment to its EIA decision, design version, construction evidence and operational verification.

### Public-hearing review questions

Before the 29 December 2026 hearing, the most decision-relevant questions are: (1) which chainages and assets in the 17.3 km first-zone progress statement fall within the active EIA boundary; (2) which EIA decision/permit covers each work package; (3) how the 2023 scoping and 2024 termination relate to the current EIA; (4) whether 43% and the network lengths represent planned, installed, tested or accepted as-built quantities; (5) what average, peak-day and peak-hour flows and seasonal population equivalents underpin design; (6) what local low-temperature and COD/NH4-N series support nitrification assumptions; (7) which receiving-water body, discharge point, low-flow assumptions and limits apply; and (8) how overflow, snowmelt ingress, sludge, screenings and historically reported asbestos-containing assets are managed.

No EIA report, permit, as-built certificate, discharge measurement, receiving-water sample or local seasonal influent series was obtained in Run99. No pollution, compliance, approval or health-impact conclusion is made.

### Additional sources

- United Water Supply Company of Georgia. *Technical assignment: Bakuriani and Didi Mitarbi water and wastewater feasibility studies and designs* (issue date not visible in inspected text). https://water.gov.ge/public/images/news/pdf/9884.pdf
- United Water Supply Company of Georgia. *Bakuriani first-zone water-supply and sewerage construction progress*, 22 July 2026. https://www.water.gov.ge/news/full/9994
- Ministry of Infrastructure of Georgia. *Bakuriani first-zone water-supply and sewerage construction: network lengths and progress*, 22 July 2026. https://www.moi.gov.ge/ka/press-center/siakhleebi-ghonisdziebebi/revaz-sokhadze-bakurianshi-tsqalmomaragebisa-da-tsqalarinebis-pirveli-zonis-mimdinare-samsheneblo-samushaoebsats-gaetsno
- Environmental Information and Education Centre. *Bakuriani/Didi Mitarbi scoping public-hearing archive*, 4 September 2023. https://eiec.gov.ge/En/PublicHearings/2325
- National Environmental Agency. *Bakuriani/Didi Mitarbi EIA public-hearing notice*, 19 November 2026. https://nea.gov.ge/ge/GZSH/7188
- Pilz, F., Svardal, K., Kreuzinger, N. & Krampe, J. (2024). “Model-based dynamic simulation study to boost the WWTP performance in winter tourism regions.” *Journal of Water Process Engineering*, 61, 105266. https://doi.org/10.1016/j.jwpe.2024.105266 (open access, CC BY).


## Run111 legal-timeline and evidence-boundary audit — 2026-11-30

### Primary legal source checked

The Legislative Herald's consolidated Environmental Assessment Code page lists a consolidated publication dated **24 June 2026**. The current text defines a statutory “day” as a **working day** in Article 3(1)(p). Article 12(4) gives the public 40 days from placement of the environmental-decision application and accompanying documents on the environmental information portal to submit comments. Article 12(5) places the EIA public hearing between the 25th and 30th day after that placement and requires the hearing notice to be published at least 20 days beforehand. Article 12(6) specifies the information the hearing notice must provide, including the website where the EIA report and other material are available. Article 13 requires the environmental decision's reasoning to address public participation and expert findings.

**Important chronology correction:** the NEA page labels 19 November 2026 as “დაწყების თარიღი” (start date). It does not, in the retrieved page text, establish that this is the exact environmental-portal registration/publication date or the hearing-notice publication timestamp. These dates are not interchangeable. Because the Code counts working days, calendar-day subtraction is not a valid compliance test. The official holiday/working-day calendar and exact portal timestamps were not retrieved. Therefore the statutory timeline is **NOT VERIFIABLE** from the evidence available in this run; no breach or compliance conclusion is made.

### Current notice facts retained

- Hearing: **29 December 2026, 14:00**, Bakuriani cinema building.
- Written comments: **through 20 January 2027 inclusive**.
- Submission route in the NEA notice: **eia@mepa.gov.ge**, or NEA, 150 David Aghmashenebeli Avenue, Tbilisi.
- Official project record: [Environmental Assessment Portal](https://ei.gov.ge/ka/info/c8b42fe7-7634-40d5-b428-aa58e2340f53).
- The EI portal record could not be retrieved by this run's web reader. This is a retrieval limitation of the run, not evidence that the public portal is inaccessible to people.

### Technical review matrix strengthened

The ten-question review matrix now explicitly separates project scope and alternatives, design flow/load, collection coverage, treatment and cold-weather resilience, receiving-water baseline, effluent monitoring, sludge/residuals, overflows/stormwater, construction/community risk, and public participation. Every item remains `not_reviewed` until the EIA report or a primary annex is retrieved, hashed and cited by page/section.

The IFC/World Bank Group Water and Sanitation EHS Guidelines (10 December 2007) are used only as Good International Industry Practice context. They identify sewer leaks/overflows, rain-event or power-loss bypass, separate stormwater planning, treatment residuals, and monitoring as relevant review topics. They are not Georgian law and do not establish that this project has any of those defects.

### Evidence and reproducibility status

- **FACT:** NEA notice dates, venue, submission route and project scope as displayed on the official page.
- **FACT:** the consolidated Code defines “day” as a working day and states the Article 12 timing rules.
- **REPRODUCED RESULT:** the new closed-schema snapshot and validator deterministically return `timeline_assessment=not_verifiable`, `legal_compliance_claim=false`, and zero reviewed EIA matrix items.
- **INFERENCE:** exact portal timestamps and the official working-day calendar are the next necessary inputs for a legal-timing audit.
- **HYPOTHESIS:** none added about project compliance, environmental quality or health outcomes.
- **UNTESTED IDEA:** an evidence ledger that binds each EIA commitment to permit conditions, as-built assets, monitoring series and verified operational outcomes.

Reproduce:

```bash
python -m unittest discover -s tests -p 'test_noema009_eia_review_evidence.py' -v
```

### New source references

1. National Environmental Agency of Georgia, Bakuriani/Didi Mitarbi EIA notice: https://nea.gov.ge/GE/GZSH/7188
2. Legislative Herald of Georgia, Environmental Assessment Code, consolidated version dated 24 June 2026: https://matsne.gov.ge/ka/document/view/3691981
3. World Bank Group / IFC, Environmental, Health, and Safety Guidelines for Water and Sanitation (10 December 2007): https://www.ifc.org/content/dam/ifc/doc/2000/2007-water-and-sanitation-ehs-guidelines-en.pdf

**Publication status remains Preliminary.** No EIA report content, project-specific pollution, legal compliance, permit approval, commissioning or health impact has been verified.


## Run113 — direct Environmental Information Portal read-back

On 2026-11-30 the linked EI portal project record was retrieved in text view: https://ei.gov.ge/ka/info/c8b42fe7-7634-40d5-b428-aa58e2340f53

The portal displays four procedure events for the named project record:

| Procedure | Status | Portal status date |
|---|---|---:|
| Scoping | Terminated | 2023-07-11 |
| Scoping | Completed | 2023-10-25 |
| EIA | Terminated | 2024-09-30 |
| EIA | Active | 2026-11-19 |

The related-documents table lists deficiency letter no. 2939 registered on 2024-09-30, the same date as the prior EIA termination. The letter body was not retrieved; the same-date association does not establish causation. The current 2026 EIA public-hearing notice row has blank document/accompanying-document cells in the extracted text view. This does not prove that attachments are absent or unavailable through interactive, authenticated or alternate routes.

**FACT:** the portal's rendered project record displays the four procedure statuses and related-document metadata.

**REPRODUCED RESULT:** the chronology is preserved in a dated, schema-validated snapshot and regression tests.

**INFERENCE:** the 2024 terminated EIA and the 2026 active EIA must be treated as distinct administrative procedure states until package scope, documents and decisions are reconciled.

**NOT ESTABLISHED:** why the 2024 EIA was terminated, whether the 2026 EIA reuses any earlier design, whether the report is downloadable through another route, whether a permit has been issued, or whether any environmental impact has occurred.

The hearing remains scheduled for 2026-12-29 at 14:00; written comments remain accepted through 2027-01-20 inclusive. The EIA report, non-technical summary, document no. 2939, exact portal/hearing-notice timestamps and official working-day calendar remain outstanding. No legal-compliance, pollution or health-impact conclusion is made.
