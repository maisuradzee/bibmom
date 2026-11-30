## Latest research run — 2026-11-30

### Run114 — current read-backs and NOEMA-005 three-run working-set comparison

- **Main at run start and final Main after PR #525:** `1d5df613e0c7bb510a2f2bb701cbd787d4058a79`. Final Main Quality CI passed (1,701 passed / 1 optional skip); WRP reproduction and Pages deployment passed.
- **NOEMA-005 / NOEMA-2026-005-MEMORY-002:** three exact-source/protocol hosted sweeps completed. Each used 24/96/384/768 MiB resident arrays, 15 serial/OpenMP cases per size, one warm-up and five measured repetitions (300 measured runs per sweep). All three runs share the same C-source, Python-runner and protocol SHA-256 values; all embedded report hashes were independently recomputed and matched.
  - Azure-labelled run 1: 32 MiB reported L3; ratios 0.75/3/12/24; [workflow 46359363565](https://github.com/maisuradzee/bibmom/actions/runs/46359363565), artifact digest `f0d49cce…dac401`.
  - AWS-labelled run: 480 MiB reported L3; ratios 0.05/0.2/0.8/1.6; [workflow 46360265853](https://github.com/maisuradzee/bibmom/actions/runs/46360265853), artifact digest `3fdc321b…c344e2`.
  - Azure-labelled repeat: 32 MiB reported L3; ratios 0.75/3/12/24; [workflow 46360803405](https://github.com/maisuradzee/bibmom/actions/runs/46360803405), artifact digest `28566788…ff4689`.
- **Correctness:** identical across all three runs. Serial naive 0/5, serial long double and Neumaier 5/5; OpenMP naive partials 0/20, OpenMP long-double and Neumaier-state 20/20.
- **Performance interpretation:** four-worker effective input throughput varied materially by host/run. Azure run 1 ranges: naive 31.233–33.762 GB/s, long double 16.725–16.910, Neumaier 17.470–17.729. AWS: naive 44.094–55.115, long double 21.416–28.812, Neumaier 9.057–19.467. Azure repeat: naive 31.324–61.795, long double 18.832–21.980, Neumaier 21.827–25.076. Do not pool these timings or claim portable speedups. Eight requested workers were oversubscribed on four visible CPUs in all runs. Effective input throughput is not DRAM bandwidth.
- **Frozen evidence:** first raw result is preserved as base64-gzip with a manifest and Quality CI reproducer. Second and third raw reports remain downloadable from their GitHub Actions artifacts (30-day retention); compact per-run summaries, report digests and the cross-runner comparison are committed under `data/noema-005/`.
- **Cache-topology correction:** enumerate Linux sysfs cache entries across every CPU; read level/type/size/shared_cpu_list/id; deduplicate only explicit shared views; accept an L3 capacity only for exactly one level-3 Unified instance. The ratio is nominal capacity metadata, not cache residency or eviction.
- **NOEMA-007:** UNDRR 2026 reports MHEWS in 136 countries, but only 64 with all four pillars; risk knowledge is the weakest pillar (72/136). These are country counts, not population coverage. Presence context, accessibility, warning receipt, comprehension and action feasibility remain separate measures.
- **AquaSignal:** Decree №447 requires NEA's annual monitoring plan by 2026-12-01. As of 2026-11-30 the deadline had not elapsed. Submission, approval, publication and implementation remain separate milestones; NEA groundwater payload access remains blocked.
- **NOEMA-009:** NEA lists the Bakuriani/Didi Mitarbi hearing for 2026-12-29 and written comments through 2027-01-20. The EIA report and exact portal publication timestamp remain unavailable; legal timing and environmental impact are not assessed.
- **INFRA-001:** current Main comparison shows PR #429 14 ahead / 843 behind and PR #87 25 ahead / 1,639 behind; both diverged, open/unmerged and mergeable=false. Main metadata reports `protected=false` and zero repository rulesets. No private restore or signing-key operation occurred.
- **Portfolio:** five active streams; 68 Preliminary / 0 Published. No stream added and no study promoted.
- **PR #527:** NOEMA-005 working-set research branch remains open pending exact-head Quality/native/WRP and publication-boundary checks after this documentation/test update; it has not been merged.

Full audit: [Run114](docs/run-audits/2026-11-30-run-114.md).

### Run113 — direct portal-history evidence, warning-context contract and benchmark reconciliation

- **Main at run start:** `b45aa64722b54b750c06917fd6ca35a4a46cb825`. **After NOEMA-005 PR #514:** `250cba887723f6718a339bd2fe9ff83ccf62e45d`. **After NOEMA-007 PR #517:** `60566077096a4639d152cad65b08ba818a984a81`. **After catalogue PR #518:** `a449b60d5822105d3aaa2d9f47764d45e474e195`. **After NOEMA-009 PR #519:** `5680a3c597352cffe772f45378bdbe39c5853f2e`.
- **NOEMA-005 / NOEMA-2026-005:** reconciled two hosted x86-64 memory-backed reports (15 cases × 5 measurements each). Serial: naive 0/5 exact, long double 5/5, Neumaier 5/5. OpenMP across four worker counts: naive partials 0/20, long-double 20/20, Neumaier-state 20/20. The 96 MiB input is 0.2× the first runner's 480 MiB L3 and 0.369× the second runner's 260 MiB L3; cache-resident execution is possible, not proven. Four-worker Neumaier speedups differ (6.068× vs 2.147×); effective input throughput (17.230 vs 18.655 GB/s) is not DRAM bandwidth. Eight workers were oversubscribed on a four-CPU cpuset. No physical-host replication or memory-controller counters. Legacy PR #87 remains 25 ahead / 1,609 behind, 22 files, diverged and mergeable=false; it is preserved, not merged as-is.
- **NOEMA-007 / NOEMA-2026-047 v1.2:** PR #517 removed `movement_constraint_accessibility` from area-time presence context and made `not_assessed/NOT-` provenance valid for synthetic and observed aggregates. Accessibility remains represented by channel/format, not inferred as a person-level mobility/disability attribute. Fixture remains synthetic only; no Georgian warning-event data or causal effect.
- **NOEMA-009 / NOEMA-2026-065 v1.2:** PR #519 retrieved the official EI portal record. It displays scoping terminated 2023-07-11, scoping completed 2023-10-25, EIA terminated 2024-09-30 and EIA active 2026-11-19. Deficiency letter no. 2939 is listed on the same date as the 2024 termination; its contents were not retrieved and causality is unverified. The current 2026 row has blank document cells in the extracted text view; this does not prove attachments are absent. EIA report bytes, exact publication timestamps and official working-day calendar remain unavailable; no environmental-impact or legal-compliance conclusion.
- **AquaSignal:** Decree №447 requires NEA to submit the annual monitoring plan to the Minister for approval by 2026-12-01. As of 2026-11-30 the deadline has not elapsed; submission, approval, public release, implementation and data access remain separate unverified milestones. NEA122–124 payload access remains metadata-only.
- **INFRA-001:** Main remains `protected=false`, required-status-check enforcement off, and repository rulesets count 0. PR #429 remains open/unmerged, 14 commits ahead / 813 behind Main, 8 files, `mergeable=false`. Issue #362 has a fresh owner-action read-back. No restore or production data was accessed.
- **Portfolio:** five active streams; 68 Preliminary / 0 Published. No new stream and no Published promotion.
- **CI:** PR #514 Quality/native/WRP passed; PR #517 Quality/native checks passed; PR #518 Quality/native passed; PR #519 Quality, native x86-64/ARM64 and WRP passed at exact head `dbaa6f3a7bdd5181ebe34af792bd72c7ff63ddba`. Main post-PR-#519 Quality CI passed (1,692 passed / 1 optional skip); WRP reproduction and Pages deployment passed. After PR #521/#522, Main `8d32051` Quality CI passed (1,694 passed / 1 optional skip), WRP reproduction and Pages deployment passed.

PRs: [#514 NOEMA-005](https://github.com/maisuradzee/bibmom/pull/514) · [#517 NOEMA-007](https://github.com/maisuradzee/bibmom/pull/517) · [#518 catalogue correction](https://github.com/maisuradzee/bibmom/pull/518) · [#519 NOEMA-009](https://github.com/maisuradzee/bibmom/pull/519). Full audit: [Run113](docs/run-audits/2026-11-30-run-113.md).

### Run112 — NOEMA-005 memory/cache replication, NOEMA-007 mobility-context contract and infrastructure audit

- **Main at run start:** `9148d7b4b645dba27c0061fe597a52404de40ac8`. **Research-integrated Main after PR #513:** `b45aa64722b54b750c06917fd6ca35a4a46cb825`. **After PR #514:** `250cba887723f6718a339bd2fe9ff83ccf62e45d`.
- **NOEMA-005 / NOEMA-2026-005:** two GitHub-hosted x86-64 memory-backed runs are now preserved as separate canonical JSON records. Both use a 96 MiB aligned array and a synthetic cancellation fixture; naive is 0/5 exact, long double and Neumaier are 5/5. First runner reported 480 MiB L3 (0.2× working set) and 4-worker Neumaier speedup 6.068× / 17.230 GB/s effective input throughput. Second reported 260 MiB L3 (0.369×) and 2.147× / 18.655 GB/s. Both show cache-resident execution is possible, not proven; neither has memory-controller counters, so neither establishes DRAM bandwidth. Eight workers were oversubscribed on a four-CPU cpuset. Two historical local-KVM runs remain same-guest evidence, not independent physical hosts. No bare-metal replication is claimed.
- **NOEMA-007 / NOEMA-2026-047 v1.2:** added coarse, source-attributed area-time `presence_context` categories (usual resident, temporary presence, transit/service hub, work/school, not assessed; accessibility is measured through channel/format and action-feasibility, not as a presence context). The contract keeps receipt, comprehension and action-feasibility denominators separate and collects no person-level mobility/disability/migration status, exact GPS, device IDs or raw device logs. Four-cell fixture and frozen derived output are synthetic only. UNDRR's 2026 MHEWS report records 136 reporting countries and 64 with all four pillars (47.1% by arithmetic); this is country-level capability reporting, not population coverage or warning-to-action effectiveness.
- **INFRA-001:** Main remains `protected=false`, repository rulesets count is 0. PR #429 remains open, unmerged and `mergeable=false` (14 commits, 8 files, 0 submitted reviews). Issue #362 has a fresh read-back. Owner/admin action is required.
- **AquaSignal:** the 2027 water-monitoring-plan deadline is 2026-12-01; it had not elapsed at the 2026-11-30 snapshot. A fresh NEA homepage search found no public confirmation in this pass; this is not evidence of non-submission. NEA122–124 payload access remains unverified.
- **NOEMA-009:** the official portal now confirms four separate procedure statuses: 2023 scoping terminated (11 July), 2023 scoping completed (25 October), 2024 EIA terminated (30 September), and 2026 EIA active (19 November). Document 2939 is listed on the 2024 termination date, but causality is unverified. UWSCG's 2026-07-22 notice reports 43% first-zone progress, 19.3 km water-supply network, 17.3 km sewerage and budget above GEL 50.6m; these are progress statements, not as-built or commissioning evidence, and scope equivalence to the 2026 EIA is not established. The 2026-12-29 14:00 hearing and 2027-01-20 comment deadline remain listed. The portal's legal publication timestamp and EIA report itself were not obtained; Article 12 timing remains not verifiable. Global JMP/GLAAS and Georgia wastewater data remain blocked.
- **Portfolio:** five active streams; 68 Preliminary / 0 Published. No new stream and no Published promotion.
- **Governance correction:** two accidental direct-main file additions were neutralized by corrective PR #511; the validated NOEMA-005 files were then reintroduced through current-Main PR #512. PR #510 was closed as superseded. The two original commits remain in Git history; no force-push or history rewrite occurred. PR #87 remains open and unmerged because its remaining 22-file diff was not fully reviewed; only the selected memory-benchmark subset was ported via #512.
- **CI:** PR #512 Quality CI 1,667 passed / 1 optional skip; PR #513 1,678 / 1 skip; PR #514 1,686 / 1 skip; PR #517 1,689 / 1 skip; PR #518 Quality CI and native checks passed. WRP reproduction and native x86-64/ARM64 checks passed. Main `6056607` Quality CI 1,689 passed / 1 optional skip; WRP and Pages deploy passed. Main `5680a3c` post-PR #519 Quality CI passed (1,692 passed / 1 optional skip); WRP reproduction and Pages deployment passed. PR #521 (NOEMA-005) and PR #522 (INFRA-001) then merged; final Main `8d32051` Quality CI passed (1,694 passed / 1 optional skip), WRP reproduction and Pages deployment passed.

NOEMA-007 semantic correction: [PR #517](https://github.com/maisuradzee/bibmom/pull/517) removes the invalid movement-constraint presence category and fixes synthetic `not_assessed` source handling; it merged after 1,689 tests passed / 1 optional skip, WRP and native x86-64/ARM64 checks. [PR #518](https://github.com/maisuradzee/bibmom/pull/518) corrected the catalogue summary and is also merged.

PRs: [#511 corrective governance PR](https://github.com/maisuradzee/bibmom/pull/511) · [#512 NOEMA-005 current-Main integration](https://github.com/maisuradzee/bibmom/pull/512) · [#513 NOEMA-007 presence-context extension](https://github.com/maisuradzee/bibmom/pull/513) · [#514 NOEMA-005 second hosted run](https://github.com/maisuradzee/bibmom/pull/514). Full audit: [Run112](docs/run-audits/2026-11-30-run-112.md).

### Run110 — accessible emergency-contact scope, NOEMA-005 physical-host preregistration and governance read-back

- **Main at run start:** `59ebef26075a1d31fbdd9feb5c4da8e8568ce3d3`. **Research-integrated Main after PR #502:** `e0ca76dec894113f426b6f99ef95f1e70dc9d605`. **Post-status-sync Main snapshot after PR #503:** `d70c7ee5d2f88b37ff6e16b195a70124ffd1570e`.
- **NOEMA-007 / NOEMA-2026-077:** official 112 sources distinguish the free, nationwide, 24/7 SMS/video emergency-contact service for deaf and hard-of-hearing people (prior registration required) from authority-to-public warning distribution. The 112 Georgia app's 2024 report records 13,907 downloads in 2024 and >88,500 cumulative; downloads are not unique active users, warning receipts or protective actions. Added a fail-closed channel-scope contract and frozen reproduction.
- **NOEMA-005 / NOEMA-2026-078:** added a preregistered but unexecuted bare-metal benchmark protocol. Five algorithms already in the native benchmark; four literature comparators are explicitly not implemented. It specifies 160 correctness and 240 performance configurations per host, two independently administered physical hosts per architecture (x86-64/ARM64), 5 warm-ups and 20 measured repetitions. Minimum 32,000 measured configuration-runs. No physical-host experiment is claimed.
- **AquaSignal:** the 2027 water-monitoring-plan deadline is 2026-12-01 and had not elapsed at the 2026-11-30 snapshot. No new submission/approval/publication evidence was found in this run. The 2021–2025 NEA report archive remains metadata-only until the binary is retrieved, hashed, and reuse terms checked; no sample data are inferred.
- **INFRA-001:** Main remains `protected=false`; repository rulesets count is 0. PR #429 remains open and diverged (14 ahead / 675 behind); current mergeable state is unknown. Keep it unmerged. Issue #362 records the owner action.
- **Run110 PRs:** #501 and #502 were merged through the GitHub PR merge endpoint with exact expected head SHAs. This corrects the integration method for this run. PR #499's earlier closed/merged=false flag despite its head appearing as a second parent of Main is recorded as a prior provenance anomaly.
- **Portfolio:** five active streams; 68 Preliminary / 0 Published. No new stream added and no study promoted to Published.
- **CI:** Main Quality CI 1,626 passed / 1 optional skip; WRP reproduction passed; Pages build and deploy both passed for post-status-sync Main snapshot d70c7ee.

PRs: [#501 NOEMA-007](https://github.com/maisuradzee/bibmom/pull/501) · [#502 NOEMA-005](https://github.com/maisuradzee/bibmom/pull/502) · [#503 Run110 status sync](https://github.com/maisuradzee/bibmom/pull/503). Full audit: [Run110](docs/run-audits/2026-11-30-run-110.md).

### Run109 — AquaSignal authority separation and NOEMA-005 real OpenMP differential

- **AquaSignal / NOEMA-2026-076:** primary Georgian law distinguishes NEA state water-resource monitoring and request-based quantitative/qualitative observation data (Water Resources Management Law Art.32(3)) from NFA drinking-water quality state control and consumer information (Art.31(3)). Decree No.447 Art.3(2)(c) subjects monitoring-data access to environmental-information, data-protection and confidentiality law. Added a closed-schema crosswalk and fail-closed routing tests; a role match never authorizes data release.
- **2027 monitoring plan:** the 1 December 2026 deadline had not elapsed at the 30 November snapshot. No public receipt/approved plan was located in checked pages; submission, approval and publication remain unverified. No non-submission finding is made.
- **NOEMA-005 / PR #497:** the C/Python differential harness now performs real OpenMP parallel accumulation with `schedule(static)` and `schedule(static, 1)`, then checks forward/reverse/balanced merges against Python Fraction. 74 vectors × 4 requested team sizes × 2 schedules = 592 cases per hosted architecture; x86-64 and ARM64 jobs passed at exact code head 7abb9cd; both runners observed actual OpenMP teams 1/2/4/8 under both schedules. PR #497 was merged at Main commit db0e339 after exact-head Quality, native and WRP checks succeeded.
- **INFRA-001:** Main remains unprotected; PR #429 remains diverged (14 ahead / 541 behind) and mergeable=false. No restore or protection change was performed.
- **Portfolio:** five active streams; 66 Preliminary records and 0 Published; no Published promotion.

PR #499 is now based on current Main through a two-parent integration commit preserving both histories; exact-head CI is required before merge.

Full audit: [Run109](docs/run-audits/2026-11-30-run-109.md).

---

### Run108 — Decree 424 privacy boundary and AquaSignal access-gate hardening

- **AquaSignal / existing NOEMA-2026-008:** re-opened the primary Matsne text for Government Decree No.424 and cross-checked NEA's 2026-09-01 notice. NEA's 2021/2025/2026 announcements separately report 7 Alazani automatic stations, 72 groundwater water-points and Tianeti field training; these unlike units do not establish a 7-to-72 growth trend or public telemetry access. The decree covers fresh-drinking-water boreholes deeper than 20 m and sets separate 15-working-day driller submission and 10-working-day Agency database-notice clocks. The Agency notice states an additional homestead-household-well exclusion; Article 2 does not separately name that category. This remains a legal-clarification issue, not a conclusion about every domestic well.
- **Privacy engineering:** extended the existing Decree 424 study with field-level classifications for owner/driller identifiers, contacts, exact UTM coordinates/cadastral/address fields, controlled technical data and sample/lab results. Aggregate candidates remain subject to independent disclosure review; no automatic release or numeric suppression threshold is asserted. No real registry values were accessed or committed.
- **AquaSignal GIS access gate:** an HTTPS reference and caller-supplied metadata flags are no longer sufficient to enable ingestion. A trusted authorization-verifier callback is now required; absent/rejecting/raising verifiers fail closed. Credential-like URL query/fragment parameters are rejected as public metadata hygiene.
- **NOEMA-005 / PR #497:** Run106 hosted x86-64/ARM64 accuracy results remain fixture-specific; exact superaccumulator and Neumaier matched all 200/200 aggregate runs per method across two hosted workflow runs. Hosted timing variability and four-CPU oversubscription remain explicit limitations.
- **INFRA-001:** Main remains unprotected; PR #429 stays open and unmerged. No production restore or security certification occurred.
- **Portfolio:** five active streams; research remains Preliminary until independent review.

Full audit: [Run108](docs/run-audits/2026-11-30-run-108.md). Existing Decree 424 study: [NOEMA-2026-008](research/preprints/NOEMA-2026-008-decree424-well-registry-data-governance.md).

---

### Run107 — 2026-11-30 (AquaSignal and NOEMA-005 follow-up)

**Main inspected at run start:** `bd0d6d056bff4689b324bad852d610b00124f183`. This run adds a new AquaSignal catalogue-access evidence record and repairs missing frozen reports on the separate NOEMA-005 PR branch. It does not claim either branch has merged.

- **AquaSignal / NOEMA-2026-076:** the official [MEPA GIS catalogue page 7](https://portal.mepa.gov.ge/Ge/User/data?Links-page=7) lists NEA122 groundwater observation-point metadata as public/free, but the row records SQL SDE/personal-computer storage and no portal-placement URL. NEA123/124 are separate hydrological/meteo station-location records. No payload, data dictionary, CRS or reuse terms were retrieved. A fail-closed ingestion gate blocks use until all are verified.
- **NOEMA-005 / PR #497:** the required-file CI failure was traced to four missing sanitised raw reports. Four reports were reconstructed from the two primary and two repeat Actions artifacts; each decompressed SHA-256 matches the frozen summary before the gzip files were committed. Follow-up CI is pending; no pass or merge is claimed.
- **INFRA-001:** Main remains unprotected and PR #429 remains unmerged/owner blocked. No restore or security certification was performed.
- **Portfolio:** five active streams; **65 Preliminary / 0 Published** after indexing NOEMA-2026-076. NOEMA-007 and NOEMA-009 remain data-blocked; no new outcomes were invented.

PRs: [AquaSignal #499](https://github.com/maisuradzee/bibmom/pull/499) (quality + WRP passed); [NOEMA-005 #497](https://github.com/maisuradzee/bibmom/pull/497) (quality + native replication + WRP passed; independent review pending). Main's Run106 Pages deployment succeeded for exact SHA `bd0d6d056bff4689b324bad852d610b00124f183`. Full audit: [Run107](docs/run-audits/2026-11-30-run-107.md). New research: [NOEMA-2026-076](research/preprints/NOEMA-2026-076-nea-gis-catalogue-access-boundary-2026-11-30.md).

---

**Run105** advanced NOEMA through three independent research/engineering cycles and a final live governance/deployment read-back.

- **NOEMA-007 / NOEMA-2026-073 — Georgia public warning app:** reviewed NEA's 2026-11-16 meteo.gov.ge announcement, Google Play and Apple listings, the Agency privacy notice, UNDP's undated SartMet/SmartAlert project wording and the 2026 UNDRR/WMO MHEWS report. Android and iOS developer privacy disclosures differ in scope from each other and the Agency notice; this is a clarification requirement, not proof of unlawful processing or an incident. App downloads/ratings do not measure alert delivery, human receipt, accessibility or protective action. No app binary, user data, network capture or field outcome was collected.
- **NOEMA-005 / NOEMA-2026-074:** audited the existing native C/OpenMP 40×64-bit signed exact accumulator. For the current driver (repeat-count ≤10^12; three values per repeat), N<2^42 and any finite-binary64 absolute sum on the 2^-1074 lattice is <2^2140, versus signed positive limit 2^2559: at least 419 bits of headroom. The current ±2^53/1 fixture is <2^95. This is a static integer proof, not a C compilation, CPU benchmark or bare-metal result. The Run104 Python arbitrary-precision prototype is a separate implementation.
- **INFRA-001:** current Main is `fe14700adc022dcec0cedbc31ab5585c1ab1a978`. Direct branch metadata reports `protected=false`, required checks enforcement `off`, and 0 repository rulesets. PR #429 remains diverged, 14 ahead / 478 behind, 8 changed files, `mergeable=false`, 0 submitted review objects. Keep it open and unmerged.
- **AquaSignal / NOEMA-2026-006:** the 2027 water-monitoring-plan submission deadline is **2026-12-01**. At the 2026-11-30 snapshot, submission, ministerial approval, public release, implementation and data access remain separately unverified. The 2021–2025 groundwater RAR bytes, SHA-256 and reuse terms were not obtained.
- **NOEMA-009:** no new JMP input export, revision history, uncertainty series or compatible Georgian wastewater/fecal-sludge series was obtained; the Run103 estimate comparison is not promoted to a causal result.

**Merged PRs:** [#491 — INFRA-001 final governance read-back](https://github.com/maisuradzee/bibmom/pull/491) (`bea0eb46e3cc2a650bec27aad40e896cd4a076de`); [#492 — revert accidental direct-main file addition](https://github.com/maisuradzee/bibmom/pull/492) (`7a2787dc28606a2b42ef290a7aa80d1734bbcc41`); [#494 — NOEMA-007 meteo.gov.ge evidence](https://github.com/maisuradzee/bibmom/pull/494) (`74ac6e7cb5a12f00271c66a225adc542e1d3ef45`); [#495 — NOEMA-005 native accumulator range proof](https://github.com/maisuradzee/bibmom/pull/495) (`fe14700adc022dcec0cedbc31ab5585c1ab1a978`). PRs #490 and #493 were closed as superseded; their branches/commits remain available.

**Portfolio:** five active streams; **64 Preliminary / 0 Published**.

**Exact Main before status-sync PR #496:** `fe14700adc022dcec0cedbc31ab5585c1ab1a978`.

**Exact-Main verification:** Quality CI [46323628781](https://github.com/maisuradzee/bibmom/actions/runs/46323628781) passed **1,553 tests with 1 optional MPFR skip**; WRP cross-format reproduction [46323629006](https://github.com/maisuradzee/bibmom/actions/runs/46323629006) passed; GitHub Pages build+deploy [46323628751](https://github.com/maisuradzee/bibmom/actions/runs/46323628751) succeeded on the exact SHA above.

**Governance correction:** one NOEMA-073 preprint file was accidentally added directly to Main in commit `7fd822dfd968ca61784f116e5389b74187ee074d` after a branch argument was omitted. It was immediately reverted through PR #492 and reintroduced through PR #494. The accidental commit remains in Git history but its tree change was reverted; no secrets, personal data or private datasets were involved.

Full audit: [Run105](docs/run-audits/2026-11-30-run-105.md).  
NOEMA-007: [NOEMA-2026-073](research/preprints/NOEMA-2026-073-nea-meteo-app-accessibility-privacy-evidence-2026-11-30.md).  
NOEMA-005: [NOEMA-2026-074](research/preprints/NOEMA-2026-074-noema005-native-accumulator-range-proof-2026-11-30.md).  
Governance: [INFRA-001 Run105](docs/run-audits/2026-11-30-run-105-infra001-governance-readback.md).  
Live portal: [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/).

## Run104 archive — 2026-11-30

**Run104** advanced AquaSignal, NOEMA-005 and INFRA-001 in three separate research branches and PRs.

- **AquaSignal / NOEMA-2026-071:** Government Decree №447/2026 Article 3(2)(a) requires the annual State Water Resources Monitoring Plan to be submitted to the Minister by 1 December. The 2027 plan deadline is **2026-12-01**. At the 2026-11-30 snapshot, submission, ministerial approval, public release, implementation and data access are each **unverified**. Missing public evidence is not treated as non-submission. The decree Annex DOCX was not retrievable; annex-specific parameters and frequencies are not encoded.
- **NOEMA-005 / NOEMA-2026-072:** a Python fixed-point integer accumulator on the binary64 2^-1074 lattice was prototyped. All 24 cancellation permutations returned 2.0; 500 deterministic finite-float cases matched an exact Fraction reference in 500/500. This is a correctness prototype only—no C/OpenMP kernel, MPFR cross-check, runtime/RSS benchmark or bare-metal speedup is claimed.
- **INFRA-001:** exact Main is `c4506de40cb33c8096549c49902b06bc9b1e2338`. PR #429 remains diverged, 14 ahead / 453 behind, 8 changed files, `mergeable=false`, and zero submitted review objects. The Run102 `protected=false` read-back is stale; no current owner-authorized protection read-back is available.
- **NOEMA-007 / NOEMA-009:** no new approved basin-plan, warning-to-action or new JMP input dataset was obtained in this run; their previous evidence boundaries remain unchanged.

**Merged PRs:** [#486 — AquaSignal Decree 447 evidence gate](https://github.com/maisuradzee/bibmom/pull/486) (merge `aa858930528f5ef7582ad61b507aa724c76d7883`); [#487 — NOEMA-005 fixed-point accumulator](https://github.com/maisuradzee/bibmom/pull/487) (merge `b4fda23c3b1f2e5e8448f70341ae25cec6a949c3`); [#488 — INFRA-001 Run104 audit](https://github.com/maisuradzee/bibmom/pull/488) (merge `c4506de40cb33c8096549c49902b06bc9b1e2338`).

**Portfolio:** five active streams; 62 Preliminary / 0 Published.

**Exact Main before this status-sync PR:** `c4506de40cb33c8096549c49902b06bc9b1e2338`.

**Exact-head Quality CI:** PR #486 — 1,518 tests passed / 1 optional MPFR skip; PR #487 — 1,525 passed / 1 skip; PR #488 — 1,530 passed / 1 skip. Their AquaSignal WRP 2025 cross-format reproduction runs also passed. Site build and publication-boundary checks passed on each exact PR head. **Post-merge GitHub Pages deployment was not verified**, so the portal is not claimed updated.

Full audit: [Run104](docs/run-audits/2026-11-30-run-104.md).  
AquaSignal: [NOEMA-2026-071](research/preprints/NOEMA-2026-071-decree447-2027-monitoring-plan-evidence.md).  
Numerical research: [NOEMA-2026-072](research/preprints/NOEMA-2026-072-noema005-fixed-point-integer-accumulator-2026-11-30.md).  
Governance: [INFRA-001 Run104](docs/run-audits/2026-11-30-run-104-infra001-pr429-readback.md).  
Live portal: [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/).

## Run103 archive — 2026-11-30

### Run103 details — 2026-11-30

**Run103** completed a source-grounded Global WASH trend audit, a separate INFRA-001 current-Main audit, and an AquaSignal archive-access retry.

- **NOEMA-2026-009 / NOEMA-2026-070:** WHO/UNICEF JMP 2025 reports Georgia safely managed sanitation at 40% rural / 6% urban / 21% total in 2015 and 50% / 71% / 63% in 2024. Source-rounded change is +10 / +65 / +42 percentage points. The urban-minus-rural difference shifts from -34 to +21 points (+55 pp), an estimate-order reversal, not a causal infrastructure or health effect. WHO metadata identifies survey/census and administrative treatment inputs with regression and adjusted/predicted estimates.
- **Source-page correction:** Annex 3 p.120 is at-least-basic drinking water/population context; p.121 is safely managed drinking water. Annex 4 p.138 is at-least-basic sanitation; p.139 is safely managed sanitation. NOEMA-2026-069 and its JSON locator were corrected.
- **INFRA-001:** after PR #484, Main is `b7733454a6bf963263e530b233206d780749c877`. PR #429 remains diverged, 14 ahead / 406 behind, 8 changed files, `mergeable=false`, and zero submitted review objects. Current owner-authorized branch-protection read-back was unavailable; the Run102 `protected=false` result remains last-known only.
- **AquaSignal:** retried the official NEA 2021–2025 groundwater RAR archive; web reader rejected its content type and the container could not resolve the FTP host. No bytes, SHA-256 or licence were obtained. The 2027 monitoring-plan deadline is 2026-12-01 and remains upcoming at this snapshot.
- **NOEMA-005 / NOEMA-007:** no new physical CPU benchmark or field warning-outcome dataset. Existing frozen results and repository tests were reproduced in CI; no bare-metal speedup or operational warning effectiveness is claimed.

**Merged research PRs:** [#483](https://github.com/maisuradzee/bibmom/pull/483) and [#484](https://github.com/maisuradzee/bibmom/pull/484).

**Portfolio:** five active streams; 60 Preliminary / 0 Published.

**Main before this status-sync PR:** `b7733454a6bf963263e530b233206d780749c877`. The final merge commit is recorded in PR #485; post-merge Pages deployment is not claimed until a successful deploy job is verified.

Full audit: [Run103](docs/run-audits/2026-11-30-run-103.md).
Research: [NOEMA-2026-070](research/preprints/NOEMA-2026-070-georgia-jmp-sanitation-trend-2015-2024-2026-11-30.md), [NOEMA-2026-069](research/preprints/NOEMA-2026-069-georgia-jmp-2024-service-ladder-2026-11-30.md).
Governance: [INFRA-001 Run103](docs/run-audits/2026-11-30-run-103-infra001-pr429-readback.md).
Live portal: [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/).

## Run102 archive — 2026-11-30

**Run102** completed three substantive research/engineering cycles and a fresh governance read-back:

- **AquaSignal / NOEMA-2026-068:** reconciles 2024 government-summary groundwater counts with the 2025 MEPA Annual Report while keeping assessed points, wells, springs, network stations, automatic stations, laboratory water points, sample totals, analysis categories and nitrate fieldwork points separate. No cross-year growth rate or unique-site delta is inferred. The 2021–2025 NEA RAR remains linked but its bytes were not retrieved.
- **NOEMA-005 / NOEMA-2026-067 v1.1:** independently re-read Run52/Run58/Run89 frozen summaries (2,304 measurements), pinned exact Git blob SHA-1 values and added fail-closed checks for four runner/runtime cells and per-cell/aggregate accounting. This is not a new benchmark execution and does not establish wall-time speedup.
- **NOEMA-009 / NOEMA-2026-069:** WHO/UNICEF JMP 2025 reports Georgia 2024 safely managed drinking-water coverage of 41% rural, 89% urban and 71% total, versus at-least-basic coverage of 94%, >99% and 97%. The free-from-contamination component is the minimum in all three estimates. These are rounded service estimates, not contamination prevalence or health outcomes.
- **INFRA-001:** Main branch metadata still reports protected=false; rulesets are empty; detailed protection endpoint returned HTTP 403 to the connected integration. PR #429 is 14 ahead / 371 behind, diverged and unmergeable, with zero submitted reviews.

**Merged research PRs:** [#478](https://github.com/maisuradzee/bibmom/pull/478), [#480](https://github.com/maisuradzee/bibmom/pull/480), [#481](https://github.com/maisuradzee/bibmom/pull/481). PR #479 was closed as superseded by the rebased #480; it was not merged.

**Portfolio:** five active streams; 59 Preliminary / 0 Published. No new stream was added.

**Main before this status-sync PR:** e8ba867d7c6309d87c547cb92730b0f23af286f3. This PR is based on that exact Main. The final Pages state is considered current only after the post-merge deployment workflow succeeds.

Full audit: [Run102](docs/run-audits/2026-11-30-run-102.md).
Research: [NOEMA-2026-068](research/preprints/NOEMA-2026-068-georgia-groundwater-monitoring-denominator-crosswalk-2026-11-30.md), [NOEMA-2026-067 v1.1](research/preprints/NOEMA-2026-067-noema005-arm64-cross-run-reproducibility-2026-11-30.md), [NOEMA-2026-069](research/preprints/NOEMA-2026-069-georgia-jmp-2024-service-ladder-2026-11-30.md).
Live portal: [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/).

## Run101 archive — 2026-11-30

- AquaSignal: the UN Treaty Collection confirms Georgia signed the Protocol on Water and Health on 1999-06-17, with no ratification/accession recorded as of 2026-10-19. The 2025 “6th cycle” report is a non-Party government summary, not formal Party compliance.
- Groundwater counts remain fail-closed: 72 reported points versus 66 wells + 8 springs (74 if disjoint) remains unresolved; 42 nitrate-risk fieldwork points are not confirmed positive detections.
- Decree 424 was cross-checked against NEA's household-well notice. The distinction between household wells (ჭები) and drilled boreholes (ჭაბურღილები) is retained; mechanically drilled domestic boreholes over 20 m need agency clarification.
- The 2027 annual water-monitoring plan submission deadline is 2026-12-01. On 2026-11-30 no public submission receipt or plan was located in the reviewed NEA pages; this is not evidence of non-submission.
- INFRA-001: post-merge read-back on Main `b2bbd487deb4b2dc2c5547986733a12a5fb4314b` still shows protection disabled; PR #429 is 14 ahead / 336 behind, diverged and unmergeable. No protection change or restore certification is claimed.

Full audit: [Run101](docs/run-audits/2026-11-30-run-101.md).

# NOEMA Run100 — AquaSignal C11 cross-source reconciliation and INFRA governance audit (2026-11-29)

**Starting Main:** `e6588407afdd0158e07325d85677628a648ca46c`  
**PR #467 exact head:** `76d7fdfbb6a10ecf4ae871375814e71296155d55` — merged as `94cae440c67d90054a01ee49b0c5f038e8a477fc`.  
**PR #469 exact head:** `9bfe9c8c5d974e685f16fc60f6397c808e1c8cea` — merged as `d5dd6d57f2e91d52d35d11b190996890c3ea9d8d`.  
**PR #470 exact head:** `691034ea956123da4d1f538bc7e066b537f92c01` — merged as final Run100 Main `589618f5af0427cc6c866fe8034dc6655b1d9a1f`.  
**PR #468:** closed as superseded; no merge.  
**Portfolio:** five active streams; 56 Preliminary / 0 Published.

## Run100 results

- **AquaSignal / NOEMA-2026-029 v1.1:** the separate ENI SEIS II East / EEA C11 presentation specifies nitrate as mg NO3/L for groundwater and mg NO3-N/L for rivers/lakes. It is based on NEA-provided data, but identical version lineage with the separate WiseGeorgia page is unverified; the WiseGeorgia page-level conflict remains unresolved.
- **Historical coverage:** the EEA/ENI page describes 2016–2017 groundwater monitoring, 45 listed sites, data available for 34, and twice-yearly sampling. These are historical aggregate metadata, not current exposure.
- **Narrative boundary:** the page's “all but one above 10 mg NO3/L” and western sites below 1 mg NO3/L statements lack regional denominators in the text. NOEMA records scope ambiguity, not a proven contradiction or prevalence estimate.
- **AquaSignal engineering:** cross-source metadata, closed JSON Schema, regression tests, preprint v1.1, catalogue and portfolio next-step were updated.
- **INFRA-001:** Main was unprotected at observed SHA e658840; rulesets were empty. PR #429 was 14 ahead / 275 behind, diverged, mergeable=false and had zero submitted reviews. No settings were changed; owner action remains required.
- **NOEMA-005:** no new physical benchmark was run; existing frozen results were re-executed by CI only.
- **Portfolio:** five active streams; 56 Preliminary / 0 Published.

Full audit: [Run100 audit](docs/run-audits/2026-11-29-run-100.md).  
Research record: [NOEMA-2026-029](research/preprints/NOEMA-2026-029-aquasignal-c11-nitrate-basis-conflict-and-provenance-2026-11-29.md).  
Governance record: [INFRA-001 Run100 read-back](docs/run-audits/2026-11-29-run-100-infra001-governance-readback.md).  
Live portal: [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/).

---

# NOEMA Run99 — Bakuriani wastewater scope reconciliation and research-integrity hardening (2026-11-29)

**Starting Main:** `8ccc8b66203861f1af8497e9191a76499abd9056`  
**PR #464 exact head:** `e741023d7f3ff4c5c0b8be9ed5cd65f1b075f0f5` — merged as `5a2c1c156eb82e604ba8d98dc85ba867064dcec5`.  
**PR #463 exact head:** `d9a7603968c59cb4c98274527bc5ea9ab93de47d` — merged as `0ecb834b9f9e47c57729e1d3b8e187a7c90ce6e7`.  
**Research Main before this status sync:** `0ecb834b9f9e47c57729e1d3b8e187a7c90ce6e7`.  
**PR #465 exact head:** `64ad2bdcfeb9dc07ca92a2822a8023f6bdb3b949` — merged as final Run99 Main `2578c01a7faf308b163583ad41fb297616cfb491`.  
**Final governance read-back:** PR #429 remains 14 ahead / 266 behind; Main `protected=false`, 0 rulesets, 0 independent reviews.
**Portfolio:** five active streams; 56 Preliminary / 0 Published.

## Run99 results

- **NOEMA-009 / NOEMA-2026-065:** primary-source reconciliation of the historical UWSCG/ADB design assignment, the 2023 EIEC scoping hearing, July 2026 first-zone construction progress and active 2026 EIA. Historical asset statements are not current-condition verification; construction progress is not as-built acceptance or commissioning.
- **Construction:** UWSCG and the Ministry report 43% first-zone progress, 19.3 km water-supply and 17.3 km sewerage network arranged, and a budget above GEL 50.6 million. Exact equivalence to the active 2026 EIA boundary remains unestablished.
- **Seasonal context:** a peer-reviewed Montafon (Austria) winter-tourism WWTP study reports 4–5x short-term COD/N peaks below 12°C. It is context only, not a Bakuriani measurement.
- **Public hearing:** 29 December 2026, 14:00; written comments through 20 January 2027 inclusive.
- **NOEMA-005:** Run97 Fraction oracle now rejects malformed fixture lengths; frozen reproduction passed. No new benchmark is claimed.
- **INFRA-001:** Main `protected=false`, zero rulesets; PR #429 was 14 ahead / 237 behind on the research Main before status sync and is now 14 ahead / 266 behind final Main, unmergeable and without independent reviews.
- **Portfolio:** five active streams; 56 Preliminary / 0 Published. No new stream or Published result.

Full audit: [Run99 audit](docs/run-audits/2026-11-29-run-99.md).  
Research record: [NOEMA-2026-065](research/preprints/NOEMA-2026-065-bakuriani-didi-mitarbi-wastewater-eia-2026-11-29.md).  
Live portal: [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/).

---

# NOEMA Run98 — Wastewater EIA evidence discovery and Run97 provenance correction (2026-11-29)

**Starting Main:** b2c0a1a725badd7abfc9729c060879b4a8e99ef2  
**PR #459 merge:** 17f593757df547de397f10c68bf9741dbe41393e  
**PR #460 merged Main:** e41257fb75869fe30273071e03c81d538b9e8cb1  
**Research PR:** [#460 — NOEMA-009 Bakuriani/Didi Mitarbi wastewater EIA](https://github.com/maisuradzee/bibmom/pull/460) — merged.
**Portfolio:** five active streams; 56 Preliminary / 0 Published.

## Run98 results

- **NOEMA-005 / NOEMA-2026-064:** PR #459 added a 64 MiB native C11/OpenMP comparison: seven methods, two deterministic cancellation layouts, 1/2/4 observed threads, 42 configurations and 420 measured reductions. Full Neumaier state matched the exact Fraction reference in 60/60 runs; Kahan state + Neumaier merge 30/60; Kahan state + Kahan merge 10/60; scalar Kahan 10/60; long double 40/60; naive and pairwise 0/60.
- **Provenance correction:** Run98 found the original Run97 timing medians did not reproduce from the SHA-256-pinned raw samples. The raw gzip and source/runner hashes were unchanged. The summary was rebuilt from all 420 raw samples, the manifest summary digest was updated, and the preprint table was corrected. This is a derived-metadata correction, not a new benchmark execution.
- **Performance boundary:** one managed KVM x86-64 guest only; no bare-metal or independent physical-host replication. Corrected medians are descriptive, include OpenMP team creation/join, and are not DRAM-bandwidth or general speedup claims.
- **NOEMA-009 / NOEMA-2026-065:** NEA and the Environmental Assessment Portal identify an active EIA process for the Bakuriani/Didi Mitarbi sewerage and wastewater-treatment project. Public hearing: 29 December 2026, 14:00, Bakuriani cinema building. Written comments accepted through 20 January 2027 inclusive. The portal also lists deficiency letter no. 2939 dated 30 September 2024, the same date as the terminated EIA procedure, but the letter body was not extracted and causality is unverified. The current EIA technical report was not extracted; no local pollution, approval or health-impact claim is made.
- **INFRA-001:** PR #429 remains open and unmerged; 14 ahead / 223 behind, diverged, GitHub mergeable=false against Main after PR #460. Owner-side branch-protection read-back is still required; no settings were changed.
- **AquaSignal / NOEMA-006:** NEA groundwater RAR bytes remain unreceived/ unhashed; the 1 December 2026 annual monitoring-plan submission deadline had not elapsed at the 29 November snapshot.
- **NOEMA-007:** end-to-end warning receipt, comprehension, protective-action and outcome denominators remain unavailable.
- **NOEMA-009:** Georgia's fourth-round SDG 6.5.2 report and basin-area denominator evidence remain outstanding.

## CI and deployment

- PR #459 exact head `df46e2f54e6436826a0bff8d8fc9c2d8b89cb0df`: Quality CI run #4039 and WRP cross-format reproduction run #147 passed; merged as `17f593757df547de397f10c68bf9741dbe41393e`.
- PR #460 exact head `d1f4778d9e266ead2e44667a26a40128267e9ab1`: Quality CI run #4053 passed 1,424 tests (one MPFR skip), including schema, frozen-result, site-build and publication-boundary checks; WRP cross-format reproduction run #161 passed. Merged as `e41257fb75869fe30273071e03c81d538b9e8cb1`.
- Post-merge Main Quality CI and GitHub Pages deploy job are not independently verified in this run; the public site is not claimed updated.
- MPFR development-library skip remains separately disclosed in the CI environment.

Detailed report: [Run98 audit](docs/run-audits/2026-11-29-run-98.md).  
New research: [NOEMA-2026-065](research/preprints/NOEMA-2026-065-bakuriani-didi-mitarbi-wastewater-eia-2026-11-29.md).

---

# NOEMA Run96 — Native OpenMP reproduction and governance read-back (2026-11-29)

**Starting Main:** 8a428fd4b80f57f8946b8bcebe276fa1d9ae5a2a  
**PR #455 merge:** 616b9c472e5b2122933a33459c41aa3c08494410  
**PR #456 merge:** ca0fe7e07a46729079491d9b4164d4bc6027a368  
**Portfolio:** five active streams; 53 Preliminary / 0 Published.

## Run96 results

- **NOEMA-005 / NOEMA-2026-062:** native C11/OpenMP 256 MiB reduction experiment; two cancellation layouts, five methods, 1/2/4 observed threads, 30 configurations and 600 measured reductions.
- **Numerical result:** Neumaier `(sum, compensation)` state matched the Fraction-derived exact reference in 120/120 runs. Naive 0/120, Kahan 20/120, ABI-dependent `long double` 80/120, pairwise 0/120.
- **Performance boundary:** one managed KVM x86-64 container only. Neumaier 4-thread/1-thread median ratios were 2.879x and 3.3408x for the two synthetic layouts. Timings include OpenMP team creation/join; effective input throughput is not DRAM bandwidth. No bare-metal or general speedup claim.
- **INFRA-001:** Main branch metadata reports protected=false and rulesets collection is empty. PR #429 is 14 ahead / 176 behind, diverged, zero submitted independent reviews; no rebase/merge or settings change.
- **AquaSignal / NOEMA-006:** NEA RAR remains not retrieved/hashed; 1 December annual-plan deadline had not elapsed on 29 November.
- **NOEMA-007 / NOEMA-009:** reviewed with no new primary field/API data; no new result claimed.

Exact-head PR #455 Quality CI and WRP reproduction passed; PR #456 Quality CI passed. Post-status-sync Main CI and Pages deployment are checked separately after merge.

Detailed report: [Run96 audit](docs/run-audits/2026-11-29-run-96.md).

---

# NOEMA Run95 — Georgia MHEWS progress reconciliation and ARM64 artifact re-verification (2026-11-29)

**Starting Main:** f881b7f2ef1f2c2e0cce5dd47e0f25a016713375  
**Main after PR #450:** 86fabf40ce8d17161c476ed9183d23a770901bb5  
**Final Main after PR #452:** a59be47443f9a88531d441ec1d745590a1a29439  
**Research branch:** research/noema007-mhews-progress-reconciliation-main-reconciled-2026-11-29  
**Merged PR:** #452 (merge commit a59be47443f9a88531d441ec1d745590a1a29439)  
**Portfolio:** five active streams; 52 Preliminary / 0 Published.

## Run95 results

- **NOEMA-007 — NOEMA-2026-061:** UNDP's dated 2025 story reports 143/154 stations (130 hydrometeorological + 13 agrometeorological). Undated project pages report 150/154 (94 meteorological + 43 hydrometeorological + 13 agrometeorological). The component sums reproduce, and 150/154 is 97.4%. The seven-station difference is not a verified commissioning increase because the dates and taxonomies differ.
- **Community progress:** source pages describe 45 Western communities with local plans, 15 with ongoing risk-reduction measures, and prospective targets of 50 Western communities by end-May 2026 and 50 Eastern communities through end-2027. These are different milestones, not additive completion counts.
- **Projected reach:** up to 1.7 million people / approximately 40% is a UNDP project-reported projection, not an observed beneficiary or protective-action outcome.
- **NOEMA-005:** all twenty artifact ZIPs from Runs64,65,66,74,76 and their sanitized JSON reports were independently downloaded and rechecked against the manifest. Byte counts and SHA-256 values matched. The five-batch result remains 38,400 threaded / 3,600 serial measurements; compensation-state exactness 9,600/9,600; no general wall-time speedup.
- **AquaSignal:** the NEA control-well terminology correction remains in force; the 2021–2025 groundwater RAR is still not retrieved or hashed.
- **INFRA-001:** Main after PR #450 remains protected=false with zero rulesets. PR #429 is 14 commits ahead and 167 commits behind Main, mergeable=false; owner action and independent review remain required.

## Evidence boundaries

Official UNDP programme pages are primary source statements, not independent impact evaluations. Station presence does not establish commissioning, uptime, telemetry quality or forecast skill. Local plans and ongoing measures do not establish that a warning was received, understood or acted upon. The 1.7m/40% value is a projected reach figure.

## Verification

- PR #450 Run94 status update merged at 86fabf40ce8d17161c476ed9183d23a770901bb5.
- PR #452 exact-head Quality CI: [46281186368](https://github.com/maisuradzee/bibmom/actions/runs/46281186368) — success.
- PR #452 exact-head WRP reproduction: [46281186366](https://github.com/maisuradzee/bibmom/actions/runs/46281186366) — success.
- Final Main Quality CI after PR #452: [46281270291](https://github.com/maisuradzee/bibmom/actions/runs/46281270291) — success, 1,395 tests, one optional MPFR skip.
- Final Main WRP frozen reproduction: [46281270347](https://github.com/maisuradzee/bibmom/actions/runs/46281270347) — success.
- Final Main Pages deployment: [46281270267](https://github.com/maisuradzee/bibmom/actions/runs/46281270267) — success.
- The earlier PR #451 branch was closed as superseded after its unique NOEMA-2026-061 evidence was reapplied on current Main through PR #452. The five-batch NOEMA-2026-060 record from PR #450 was preserved.
- PR #452 exact-head Quality CI and WRP reproduction passed; PR #452 was merged at a59be47443f9a88531d441ec1d745590a1a29439. Main post-merge Quality CI and Pages status are recorded below.

## Records

- [NOEMA-2026-061 preprint](research/preprints/NOEMA-2026-061-georgia-mhews-progress-reconciliation-2026-11-29.md)
- [MHEWS source snapshot](data/noema-007/georgia-mhews-progress-reconciliation-2026-11-29.json)
- [MHEWS reproducer](scripts/reproduce_noema007_mhews_progress.py)
- [NOEMA-2026-060 five-batch result](research/preprints/NOEMA-2026-060-noema005-arm64-30-repeat-replication-2026-11-29.md)
- [Run95 audit](docs/run-audits/2026-11-29-run-95.md)
- [Research catalogue](data/research.json)
- [Research portfolio](data/research-portfolio.json)

No new research stream was added. NOEMA-2026-061 remains Preliminary; no independent external review has been performed.


## NOEMA Run94 — archived snapshot

**Initial Main observed:** a26fb7179cc4fc7a696701517cd1728ce65ff797  
**Research Main after PR #449:** f881b7f2ef1f2c2e0cce5dd47e0f25a016713375  
**Merged:** PR #448 (AquaSignal control-well terminology correction) and PR #449 (NOEMA-005 30-repeat ARM64 protocol and frozen-result infrastructure). PR #447 was superseded by #449 and closed; its branch remains for artifact provenance.  
**Portfolio:** five active streams; 51 Preliminary / 0 Published. No new stream was added.

## Run94 results

- **NOEMA-005:** five successful four-cell hosted ARM64 batches (#64, #65, #66, #74, #76), 30 repetitions per configuration. Total: 38,400 threaded and 3,600 serial-baseline measurements. Neumaier (sum, compensation) state matched the exact rational reference in 9,600/9,600 runs; naive scalar partials 0/9,600; scalar Neumaier and worker-local math.fsum each 8,400/9,600. Only 25/320 configuration medians exceeded 1.0 and 19/20 run/cell medians were below 1.0. No general wall-time speedup is supported.
- **NOEMA-005 concurrency:** free-threaded process-CPU/wall ratio above 1.05 occurred in 3,497/4,800 Neumaier-state repetitions; GIL-enabled in 5/4,800. This is evidence of concurrent CPU use for this workload, not wall-time benefit. Median tracemalloc peak was 25,375 bytes GIL-enabled and 287,315 bytes free-threaded; this is not RSS or total native memory.
- **AquaSignal:** PR #448 corrected the NEA 2025 nitrate field table's source-native category from “household well” to “control well”. Aggregate remains 30 springs + 19 boreholes + 1 control well = 50 points. No nitrate detection or contamination prevalence is inferred. The 2021–2025 groundwater RAR remains linked but not retrieved or hashed; the 2026-12-01 annual-plan submission deadline was still upcoming in this 2026-11-29 snapshot.
- **NOEMA-007 / NOEMA-009:** no new authorised event-level warning/after-action dataset or fourth SDG 6.5.2 country submission was obtained. Existing planning and transboundary evidence remains separately classified; no operational effectiveness or updated 6.5.2 percentage is claimed.
- **INFRA-001:** Main metadata reports protected=false and the rulesets endpoint is empty. PR #429 remains 14 ahead / 167 behind Main, mergeable=false, with no independent security review. Issue #362 was updated; no protection setting was changed.

## Verification

- PR #448 exact-head Quality CI [46278048290](https://github.com/maisuradzee/bibmom/actions/runs/46278048290) and WRP reproduction [46278048260](https://github.com/maisuradzee/bibmom/actions/runs/46278048260) passed.
- PR #449 exact-head Quality CI [46279284412](https://github.com/maisuradzee/bibmom/actions/runs/46279284412): 1,385 tests, one optional MPFR skip.
- PR #449 ARM64 replication [46279284404](https://github.com/maisuradzee/bibmom/actions/runs/46279284404): all four cells succeeded.
- Run75 failed on an expected-repetition CLI mismatch; validator and tests were corrected before Run76. Run75 is excluded.
- Final Main Quality CI [46279666500](https://github.com/maisuradzee/bibmom/actions/runs/46279666500): 1,385 tests, one optional MPFR skip.
- Final Main Pages deployment [46279666468](https://github.com/maisuradzee/bibmom/actions/runs/46279666468): success.

## Records

- [Run94 full audit](docs/run-audits/2026-11-29-run-94.md)
- [NOEMA-2026-060 — five-batch ARM64 replication](research/preprints/NOEMA-2026-060-noema005-arm64-30-repeat-replication-2026-11-29.md)
- [Five-batch aggregate](data/noema-005/arm64-30-repeat-aggregate-2026-11-29.json)
- [Artifact manifest and SHA-256 links](data/noema-005/arm64-30-repeat-artifact-manifest-2026-11-29.json)
- [Research catalogue](data/research.json)
- [Research portfolio](data/research-portfolio.json)
- [PR #448](https://github.com/maisuradzee/bibmom/pull/448) · [PR #449](https://github.com/maisuradzee/bibmom/pull/449)
- [NOEMA Research Portal](https://maisuradzee.github.io/bibmom/)

---

## Historical snapshots

## NOEMA Run93 — archived snapshot (original report)

**Starting Main:** `a26fb7179cc4fc7a696701517cd1728ce65ff797`  
**Merged this run:** [PR #444](https://github.com/maisuradzee/bibmom/pull/444) — NOEMA-007 station-readiness contract; [PR #445](https://github.com/maisuradzee/bibmom/pull/445) — NOEMA-005 three-batch ARM64 experiment-002 evidence.  
**Portfolio:** five active streams; catalogue contains 49 preliminary records and zero independently reviewed published records. No new stream was added.

## Run93 results

- **NOEMA-005:** three separate four-cell hosted ARM64 batches (Run51, Run52, Run58), each 256 configurations / 768 measured threaded runs. Neumaier compensation-state matched the correctly rounded reference in 576/576 runs across the three batches; scalar Neumaier and worker-local math.fsum each in 504/576; naive scalar in 0/576. For Neumaier-state, CPU-time/wall-time >1.05 occurred in 0/288 GIL-enabled and 211/288 free-threaded samples. Run52's two macOS cell medians above 1.0 did not repeat in Run58; no robust wall-time speedup is established.
- **NOEMA-007:** UNDP's undated project page reports 150/154 planned stations “in place” (94 meteorological + 43 hydrometeorological + 13 agrometeorological). The derived 97.4% is placement arithmetic only, not commissioning, uptime, telemetry, data quality or forecast skill. These operational metrics remain unknown.
- **AquaSignal:** a further direct download attempt for the NEA 2021–2025 groundwater RAR did not retrieve bytes; no archive hash or internal data inspection is claimed. The 2027 monitoring-plan submission deadline of 2026-12-01 remains upcoming.
- **INFRA-001:** PR #429 remains open and unmergeable; against current Main it is 14 commits ahead / 81 behind with zero submitted reviews. No rebase, merge or restore was attempted. Main protection was not re-read in this run.

## Verification

- PR #444 Quality CI [#46274718573](https://github.com/maisuradzee/bibmom/actions/runs/46274718573): passed, 1,348 tests; one optional MPFR test skipped.
- PR #445 exact-head Quality CI [#46275439596](https://github.com/maisuradzee/bibmom/actions/runs/46275439596): passed, 1,364 tests; one optional MPFR test skipped.
- ARM64 experiment-002 batches: [Run51](https://github.com/maisuradzee/bibmom/actions/runs/46254089134), [Run52](https://github.com/maisuradzee/bibmom/actions/runs/46274612374), [Run58](https://github.com/maisuradzee/bibmom/actions/runs/46275153969) — all four cells succeeded in each batch.
- A duplicate ARM64 workflow started after the final PR reopen was cancelled; it is not included in the research record.
- Post-merge Main push CI and GitHub Pages deployment are **not verified** in this run; the available workflow lookup did not return push-triggered runs. Do not treat the public site as confirmed updated.

## Records

- [Run93 full audit](docs/run-audits/2026-11-29-run-93.md)
- [Research catalogue](data/research.json)
- [Research portfolio](data/research-portfolio.json)
- [NOEMA-005 Run51 summary](data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run89.json)
- [NOEMA-005 Run52 summary](data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run52.json)
- [NOEMA-005 Run58 summary](data/noema-005/arm64-threaded-benchmark-summary-2026-11-29-run58.json)
- [NOEMA-007 readiness record](data/noema-007/georgia-mhrm-status-reconciliation-2026-11-29.json)

---

## NOEMA Run91 — transboundary cooperation and Georgia multi-hazard basin planning (2026-11-29)

- **Starting Main:** `228e3b321eed7480f10b51edd42ec53638ea3e63`. **Final research Main:** `7ac2633da44beb51da30def5a1417809b313de83`.
- **PR #438 merged:** NOEMA-2026-056 adds a temporal reconciliation of the 2023 Georgia SDG 6.5.2 baseline with the 2025 Khrami-Debed(a) MoU and 2026 UNECE implementation evidence. The 2023 zero is historical, not a current post-MoU value. All four operational criteria remain individually unverified; no new percentage is calculated.
- **PR #439 merged:** NOEMA-2026-057 records the four previously prepared basins and the seven additional basins discussed in the 25 November 2026 consultation. Consultation is not plan approval or operational warning capability.
- **Portfolio:** five active streams; 48 Preliminary / 0 Published. No sixth stream added.
- **AquaSignal:** NEA's 2026-11-26 article confirms that the 2021–2025 groundwater monitoring report and nitrate-risk field methodology were prepared and links the RAR archive. Run91 followed the direct article link and retried the exact FTP URL with a separate container download utility; both failed without retrieving bytes. No SHA-256, archive contents, data dictionary or reuse terms are claimed. The 2026-12-01 annual-plan submission deadline remains upcoming; submission and ministerial approval are not verified. Annual-plan submission deadline remains upcoming as of 2026-11-29. Submission and approval are not verified. The 2021–2025 RAR archive remains linked but not retrieved or hashed.
- **NOEMA-005:** no new physical CPU run; existing frozen OpenMP evidence reproduced in CI. Bare-metal x86-64/ARM64 and hardware memory counters remain outstanding.
- **INFRA-001:** Main branch API reports `protected=false`; rulesets endpoint is empty; detailed classic protection endpoint returns 403. PR #429 is 14 ahead / 52 behind, mergeable=false, with zero independent reviews. Its stale description was corrected and Issue #362 updated; no protection setting was changed.
- **Exact-head PR CI:** #438 [#46266551492](https://github.com/maisuradzee/bibmom/actions/runs/46266551492) passed; #439 updated head [#46266690679](https://github.com/maisuradzee/bibmom/actions/runs/46266690679) passed. Post-merge Main CI/Pages deployment for the final status-sync commit is pending verification.
- **Safety:** no personal/household data, exact vulnerable-community coordinates, non-public risk scores, raw private samples, credentials, keys or private backups were added. No new Supabase project or other project's database was used.

[Run91 full audit](docs/run-audits/2026-11-29-run-91.md)

---

## NOEMA Run90 — Georgia SDG 6 WASH evidence and AquaSignal archive-access audit (2026-11-29)

- **Starting Main:** `6d924a70939d3ed804ff5d4e69623480389582df`. **Research-content Main after PR #433:** `801d0c636768f66fad0fa06a4a2604091b5bad6d`. **Run90 status-sync PR #434 merged as:** `4f68ece0ccf556f901545d694a21a044978eef9d`.
- **PR #432 merged:** AquaSignal's official NEA 2021–2025 groundwater RAR link and two failed retrieval attempts are recorded. No archive bytes, SHA-256, contents, data dictionary or reuse terms are claimed.
- **PR #433 merged:** added NOEMA-2026-055 under existing NOEMA-2026-009. A follow-up source-page detail records generated domestic wastewater flow mix (68% sewers, 4.1% septic tanks, 28% other facilities; 100.1% due rounding) without interpreting it as household shares or treatment performance. Georgia's SDG 6 page displays 71% safely managed drinking-water services (2024), 63% safely managed sanitation (2024), 50% safely treated domestic wastewater flow (2024), 92% monitored water bodies with good ambient quality (2023), and 0% transboundary basin area with an operational cooperation arrangement (2023). These five indicators have different units/denominators/periods and are not combined.
- **Portfolio:** five active streams; 46 Preliminary / 0 Published. No sixth stream added.
- **AquaSignal:** the 2026-12-01 annual monitoring-plan submission deadline remains upcoming as of this 2026-11-29 snapshot; submission and approval are not verified. No non-submission inference is made.
- **NOEMA-005:** no new physical CPU experiment; bare-metal x86-64, physical ARM64, NUMA and DRAM counters remain outstanding.
- **NOEMA-007:** no new authorised Georgian event-level warning-to-action data; operational pilot remains data/partner blocked.
- **INFRA-001:** Main is freshly confirmed `protected=false`, rulesets endpoint is empty; detailed protection endpoint returns 403. PR #429 remains diverged (14 ahead / 46 behind), not mergeable and without submitted independent review. Issue #362 updated; owner action remains required.
- **Final Main Quality CI:** [#46262140173](https://github.com/maisuradzee/bibmom/actions/runs/46262140173) — 1,323 passed, 1 skipped. [Final WRP reproduction](https://github.com/maisuradzee/bibmom/actions/runs/46262140190) succeeded. [Final Pages build/deploy](https://github.com/maisuradzee/bibmom/actions/runs/46262140159) succeeded.
- **Safety:** no private household/well records, coordinates, raw samples, credentials or backup bytes were added; no Supabase project or other project's database was created or used.

[Run90 full audit](docs/run-audits/2026-11-29-run-90.md)

---

## NOEMA Run89 — Global WASH evidence and Georgia water-law implementation (2026-11-29)

- **Starting Main:** 50aac5e905fcf09b13c433acd82824d56c5d9231. **NOEMA-009 PR #430 merged:** 2f45cb1aeac5e083c308f69d613ca87779f66f78.
- **Portfolio:** five active streams; 45 Preliminary / 0 Published after adding NOEMA-2026-054. No sixth stream added.
- **NOEMA-2026-009 / Global WASH:** UN-Water SDG 6.3.2 portal reports 56% global monitored water bodies good in 2023; World components are rivers 49.7%, open water 52.2%, groundwater 79.9%. The reporting set is 123 countries/areas and covers 80% of world population, 88% of economy and 81% of land. These coverage values describe reporting-set representation, not drinking-water access. Georgia's 2023 row is overall 92 and groundwater 92; river/open-water cells are blank and the page does not expose numerator, denominator or site count. Under the official method, each water body is classified good when at least 80% of monitoring values meet national targets; 92% is the share of assessed water bodies classified good, not a 92% sample pass rate. The portal snapshot remains separate from the UN report's approximate “around half” and fixed 2017-2023 reporting count.
- **API access:** JMP and SDG6 API documentation was reviewed; the JMP OpenAPI document declares no authentication scheme, but actual authentication behavior was not verified. No live JMP/SDG6 payload, raw file or SHA-256 was obtained.
- **AquaSignal / NOEMA-2026-054:** Government Decree 447 (2026-09-15) confirms NEA must submit the annual State Water Monitoring Plan to the Minister by **2026-12-01**. This snapshot is 2026-11-29, so the deadline is two days away; submission and ministerial approval were not verified and no non-submission inference is made. Decree 447 also requires representative risk-based monitoring, standardised data storage and public access subject to law. Order 2-313 and Decree 424 are in force from 2026-09-01. Decree 424 covers new freshwater drinking-water boreholes deeper than 20m, including unsuccessful/dry wells, but excludes wells drilled before 2026-09-01; the passport can record that no sample was taken and includes personal identifiers/precise coordinates that are not stored publicly. Article 37 sets future 2027-09-01 drinking-water, report, methodology, nitrate-zone, water-protection and wastewater deliverables. Other 2026-09-01 acts not individually verified are tracked as overdue_unverified, not as non-compliance.
- **NOEMA-005:** no new physical CPU benchmark. Existing frozen native/OpenMP results remain hosted/single-environment evidence; bare-metal x86-64, physical ARM64, NUMA and DRAM counters remain outstanding.
- **NOEMA-007:** no new Georgian field data or MHEWS Appendix C country-row join; privacy-reviewed warning-to-action pilot remains data/partner blocked.
- **INFRA-001:** PR #429 head 0b2116c3c6109b398ac5ee450e8ae32dd79c5039 passed exact-head Quality CI #46256441242 (1,313 tests, 1 MPFR skip) and WRP reproduction #46256441300. Run89 fixed signed metadata consistency: queue_job_count, audit_event_count and audit_last_hash are checked against staged SQLite before destination creation; unsupported schema versions fail closed. PR #429 remains open pending independent external security review.
- **Governance:** Main protection was not re-read in Run89; the last direct observation is Run88 (protected=false, zero repository rulesets). The current open-PR count is checked separately in the final audit.
- **Deployment:** PR #430 exact-head Quality CI and WRP reproduction passed; post-merge Main CI and GitHub Pages deploy job were not exposed by the connected workflow-run reader, so Pages is not declared updated.
- **Safety:** no private well passports, owner identifiers, precise well coordinates, household microdata, raw water samples, credentials or private backups were added. No Supabase project or other project's database was created or used.

## NOEMA Run89 — SDG 6.3.2 country-row discovery and signed-restore CI audit (2026-11-29)

- **Starting Main:** 50aac5e905fcf09b13c433acd82824d56c5d9231.
- **Portfolio:** five active streams; 44 Preliminary / 0 Published before this update. No sixth stream added.
- **NOEMA-2026-009 / Global WASH:** the UN-Water SDG 6.3.2 portal page reports 56% of monitored water bodies with good ambient quality in 2023 and 123 countries/areas reporting in the last five years. Its Georgia row shows overall 92 and groundwater 92; river/open-water cells are blank and the page does not expose numerator, denominator or site count. These are ambient-water indicators, not drinking-water potability, household exposure or utility compliance. The 6.3.2 method classifies each water body as good at >=80% measurement compliance with national targets, then reports the share of assessed water bodies classified good. The portal snapshot is kept separate from the UN SDG 6 report's approximate “around half” and fixed 2017-2023 reporting count of 124.
- **API access audit:** WHO/UNICEF JMP documents JSON/CSV country-year WASH API endpoints; UN-Water documents JSON/XML indicator API with pagination. The live JMP/SDG6 requests timed out or could not resolve in this runtime. No API payload, raw file, byte count or SHA-256 is claimed.
- **NOEMA-009 component detail:** World 2023 SDG 6.3.2 reports rivers 49.7%, open water bodies 52.2%, groundwater 79.9%; reporting-set coverage is 80% of population, 88% of economy and 81% of land. These are not household drinking-water coverage. The JMP OpenAPI document declares no auth scheme; actual authentication behavior was not verified.
- **AquaSignal:** no new NEA RAR or NFA water-only sample payload was retrieved. The 2027 monitoring plan's submission, approval and publication states remain separate follow-up checks after the recorded 2026-12-01 deadline.
- **NOEMA-005:** no new physical CPU benchmark. Existing frozen native/OpenMP results remain single-host or hosted evidence; bare-metal x86-64, physical ARM64, NUMA and DRAM counters remain outstanding.
- **NOEMA-007:** no new Georgian field data or MHEWS Appendix C country-row join. Privacy-reviewed warning-to-action pilot remains a data/partner blocker.
- **INFRA-001:** Main is at 50aac5e905fcf09b13c433acd82824d56c5d9231. PR #429's latest head is 0b2116c3c6109b398ac5ee450e8ae32dd79c5039. Exact-head Quality CI #46256441242 passed 1,313 tests (1 skipped) and WRP reproduction #46256441300 passed. Run89 code review found signed manifest fields queue_job_count, audit_event_count and audit_last_hash were not checked against the staged SQLite database; the branch now verifies all three plus supported database_schema_version before destination creation, with re-signed mismatch tests. The earlier status-history regression was fixed by restoring prior Run85/Run86/Run88 evidence. PR #429 remains open and has no independent external security review. The prototype still does not decrypt ciphertext or prove provider retention, freshness/anti-rollback, key revocation or clean-host recovery.
- **Governance:** Issue #362 remains open. The last direct Main protection observation was Run88 (protected=false, zero repository rulesets); the connected integration did not re-read protection in Run89. Do not carry Run88's 39-open-PR count forward as current.
- **Current Main artifact-cleanup workflow:** manual-only dispatch, explicit confirmation, fixed six run IDs, job-scoped actions:write; the cleanup itself was not executed. Full-SHA pinning and independent security review remain outstanding.
- **Publication boundary:** no raw household/respondent microdata, private utility records, private water samples, exact vulnerable-site coordinates, credentials or private backups added. No Supabase project or other project's database used.



## NOEMA Run88 — global WASH discovery and Run87 CPU-thread repeat (2026-11-29)

- **Feature Main after PRs #415 and #417:** `ee21637c1f79563592ee905498610f017ebffc44`; **final Main after status-sync PR #418:** `b77e1bbc596b4b75c27e464733486d9f5033db6e`.
- **NOEMA-005 / PR #415:** native C/OpenMP Run87 used a 256 MiB deterministic cancellation input, four algorithms, 1/2/4 workers and five repetitions/cell. Neumaier serial/tree state was exact in 30/30 runs; naive and Kahan partial sums were exact in 0/30. This is one four-CPU-equivalent KVM run, not physical-host replication or a general speedup result.
- **Global WASH / NOEMA-2026-009 / PR #417:** added a fifth independent active stream and Preliminary study [NOEMA-2026-049](research/preprints/NOEMA-2026-049-global-wash-monitoring-to-action-gap-2026-11-29.md). WHO/UNICEF, UN SDG 6 and peer-reviewed evidence are recorded with separate periods, populations, units and denominators. No Georgia-specific or causal inference is made.
- **Portfolio/catalogue:** five active streams; 43 Preliminary / 0 Published. New WASH evidence snapshot/schema and comparability tests are in `data/noema-009/` and `tests/test_noema009_global_wash_evidence.py`.
- **AquaSignal:** the NEA 2021–2025 RAR access lead remains metadata-only; archive bytes, SHA-256 and data dictionary are still not retrieved. NFA water-only sample denominators remain outstanding.
- **NOEMA-007:** no new field data this run; MHEWS Appendix C and a privacy-reviewed Georgian warning-to-action pilot remain next.
- **INFRA-001:** final Run88 read after PR #418 shows Main `protected=false`, 0 rulesets; PR #358 remains Draft (6 commits ahead, 200 behind); 39 open PRs remain, all Draft. Issue #362 final comment [#7254427159](https://github.com/maisuradzee/bibmom/issues/362#issuecomment-7254427159) records owner action.
- **Exact-head CI:** PR #415 [#46251242429](https://github.com/maisuradzee/bibmom/actions/runs/46251242429) passed 1,273 tests (1 MPFR skip). PR #417 [#46251786356](https://github.com/maisuradzee/bibmom/actions/runs/46251786356) passed 1,281 tests (1 MPFR skip); WRP reproduction [#46251786359](https://github.com/maisuradzee/bibmom/actions/runs/46251786359) succeeded. Status-sync PR #418 [#46252138965](https://github.com/maisuradzee/bibmom/actions/runs/46252138965) passed 1,281 tests (1 MPFR skip); final Main Quality CI [#46252198642](https://github.com/maisuradzee/bibmom/actions/runs/46252198642), WRP reproduction [#46252198657](https://github.com/maisuradzee/bibmom/actions/runs/46252198657) and Pages deploy [#46252198626](https://github.com/maisuradzee/bibmom/actions/runs/46252198626) all succeeded.
- Full audit: [Run88](docs/run-audits/2026-11-29-run-88.md). Post-merge Main Quality CI [#46251863448](https://github.com/maisuradzee/bibmom/actions/runs/46251863448) passed 1,281 tests (1 MPFR skip); WRP cross-format reproduction [#46251863447](https://github.com/maisuradzee/bibmom/actions/runs/46251863447) and GitHub Pages deployment [#46251863423](https://github.com/maisuradzee/bibmom/actions/runs/46251863423) succeeded.

## NOEMA Run86 — groundwater evidence and accessible warning-to-action (2026-11-29)

## NOEMA Run86 — groundwater evidence and accessible warning-to-action (2026-11-29)

- **Final Main after PR #413:** `35b52584a35eeb146b26f032446b8e017fcf8a5e`. PR #413 merged after exact-head Quality CI; post-merge Main Quality CI and GitHub Pages deployment both succeeded.
- **AquaSignal / NOEMA-2026-006 — Preliminary NOEMA-2026-046:** PR [#410](https://github.com/maisuradzee/bibmom/pull/410) merged. The official NEA 2024 Annual Report reports 72 groundwater points and 394 lab samples (142 chemical, 137 microbiological, 100 heavy metals, 15 petroleum products), eight regional row totals, 42 nitrate-risk field-study points and two stations added during 2024. The 42 are not confirmed positives; two is not the network total. Surface-water 237 points / 2,168 samples and 12 monthly Black Sea stations are separate matrices. Cross-publication agreement with the UNECE/WHO self-report is not independent measurement verification. The 72 vs 66 wells + 8 springs discrepancy, sample uniqueness and surface-water 237 vs 331-point/137-water-body reporting frames remain unresolved.
- **NOEMA-007 — Preliminary NOEMA-2026-047:** PR [#411](https://github.com/maisuradzee/bibmom/pull/411) merged. Added a synthetic-only accessibility contract measuring human receipt, comprehension and action feasibility separately by channel/language/format. UNDRR's 2023 survey reports 6,342 responses from 132 countries, 11% awareness of national DRR plans, 14% subnational, 8% local plans addressing disability needs and 86% no community-level DRR participation. These are global inclusion signals, not Georgian estimates. No Georgian pilot or causal effect is claimed.
- **NOEMA-005:** frozen summation/OpenMP results were re-executed in exact-head CI; no new physical CPU benchmark. Bare-metal x86-64, ARM64 and NUMA/hardware-counter runs remain outstanding.
- **INFRA-001:** current Main branch object reports `protected=false`; rulesets count 0. PR #358 remains Draft and diverged (Main 152 commits ahead of merge base; PR 6 commits ahead). The classic protection detail endpoint returns 403 to the integration. Issue #362 received Run86 governance comments.
- **Portfolio/catalogue:** four active streams; Main now has 41 Preliminary / 0 Published. Post-merge Pages deployment succeeded and published 41 generated HTML pages.
- **Exact-head and post-merge checks:** PR #410 [#46247154034](https://github.com/maisuradzee/bibmom/actions/runs/46247154034) passed 1,244 tests (1 skipped); PR #411 [#46247427922](https://github.com/maisuradzee/bibmom/actions/runs/46247427922) passed 1,255 tests (1 skipped); PR #413 [#46248475786](https://github.com/maisuradzee/bibmom/actions/runs/46248475786) passed 1,263 tests (1 skipped). WRP cross-format reproduction [#46248475753](https://github.com/maisuradzee/bibmom/actions/runs/46248475753), post-merge Main Quality CI [#46248547625](https://github.com/maisuradzee/bibmom/actions/runs/46248547625) and Pages deploy [#46248547619](https://github.com/maisuradzee/bibmom/actions/runs/46248547619) succeeded.
- Full audit: [Run86](docs/run-audits/2026-11-29-run-86.md).

## NOEMA Run85 — WRP 2025 cross-format reproduction and governance audit (2026-11-29)

- **Main after PR #406:** `70be78de875a5330224eb82d1bfbc1630ea9f616`; status-sync PR #407 then merged as final Main `024ceaa6c85a9e88a8d4be70d3dbe2d51b19a99a`.
- **Post-PR #408 governance refresh:** final Main `d5ab79246084692a1cfeaa32e112d521618ccb19`; latest reciprocal compare shows Main has 142 commits not present in PR #358, while PR #358 has 6 commits not present in Main. There are 39 open PRs; Issue #362 received comment 7253455620. Branch protection was not re-read.
- **AquaSignal:** PR [#406](https://github.com/maisuradzee/bibmom/pull/406) merged. The pinned WRP 2025 CSV and existing Parquet reproduce WP22443 code 1 + code 3 at 12.957198% exact / 13% publisher-rounded. Georgia is n=1,000, 2.771469% exact / 3% rounded. This is self-reported serious harm, not laboratory contamination or potability.
- **NOEMA-007:** the same pinned CSV now regenerates the warning/action and water-harm aggregates; both frozen JSON snapshots match exactly. No MHEWS cross-level join or causal claim is made.
- **Portfolio:** four streams retained; 39 Preliminary / 0 Published. NOEMA-005 had frozen-result CI reproduction but no new physical benchmark.
- **Governance:** PR #358 remains Draft and diverged from Main: Main has 135 commits not present in PR #358, while PR #358 has 6 commits not present in Main; 39 PRs remain open after PR #407 merged. Last direct protection observation from Run83 was `protected=false`, rulesets 0; no fresh protection read or settings change in Run85. Issue #362 received a new audit comment.
- **Exact-head checks:** Quality CI [#46244421699](https://github.com/maisuradzee/bibmom/actions/runs/46244421699) passed 1,230 tests (1 skipped); CSV cross-format [#46244421737](https://github.com/maisuradzee/bibmom/actions/runs/46244421737) and independent Parquet reproduction [#46244421656](https://github.com/maisuradzee/bibmom/actions/runs/46244421656) succeeded. Post-merge Main CI and Pages deployment are not independently verified; Pages is not claimed updated.
- Full audit: [Run85](docs/run-audits/2026-11-29-run-85.md).

## NOEMA Run82–83 — 2026-11-29

- **Feature Main after Run83:** `c902b52fbbb777c3d1cbefe2632e9f4b0b933e9b`.
- **Run82 / NOEMA-005:** PR [#402](https://github.com/maisuradzee/bibmom/pull/402) merged. Native C/OpenMP 256 MiB cancellation scan: 60 measured rows across 12 cells; full-state Neumaier serial/tree were exact in 30/30 runs, while naive and Kahan partial sums were exact in 0/30. Four workers ran under a four-CPU-equivalent KVM quota. Effective scan throughput is bytes/wall-time, not DRAM bandwidth. An unsupported last-level-cache comparison was removed because cache size was not recorded.
- **Run83 / NOEMA-007:** PR [#403](https://github.com/maisuradzee/bibmom/pull/403) merged. Added a fail-closed metadata bridge between UNDRR/WMO MHEWS 2026 country-capability counts and LRF WRP 2026 respondent-level warning-action aggregates. The current pair is blocked; no cross-source correlation or causal claim is made. Added Preliminary [NOEMA-2026-044](research/preprints/NOEMA-2026-044-mhews-wrp-cross-level-evidence-bridge-2026-11-29.md).
- **Portfolio:** four active streams; 38 Preliminary records; 0 Published.
- **AquaSignal:** no authorized NEA RAR or NFA XLSX payload was retrieved. The recorded 2027 monitoring-plan submission deadline is 2026-12-01 and had not passed on this review date.
- **Governance:** Main remains `protected=false`, repository rulesets count 0, 39 open PRs; PR #358 remains Draft on stale base SHA `4c220f4208aa43a8075523476a9bc9d185cd2b51`. Issue #362 received a Run83 post-merge re-check.
- **Validation:** PR #402 and #403 exact-head Quality CI passed. Final Main Quality CI [#46237434786](https://github.com/maisuradzee/bibmom/actions/runs/46237434786) and Pages deploy [#46237434808](https://github.com/maisuradzee/bibmom/actions/runs/46237434808) succeeded. Site build generated 38 Preliminary HTML pages and 0 Published pages.
- Full audit: [Run83](docs/run-audits/2026-11-29-run-83.md).

## NOEMA Run81 — 2026-11-29

- **Feature Main before status synchronization:** `ffb730500056353c71c9f82f11a38f3db1df54c4`.
- **NOEMA-005:** native OpenMP Run81; 192/192 measured results exact. Four-vs-one median speedup 3.412× in one KVM guest; dynamic scheduling and pairwise-tree merge show no stable general advantage.
- **NOEMA-007:** added a 111-study/54-country warning-effectiveness review synthesis and a source-resolution audit; no causal or Georgia-specific effect is claimed.
- **Portfolio:** four active streams; 36 Preliminary records; 0 Published.
- **AquaSignal:** NFA/NEA payloads remain unverified; the project-recorded 2027 plan deadline is 2026-12-01 and had not passed on this review date.
- **Governance:** Main still reports `protected=false`, rulesets count 0, 40 open PRs; PR #358 remains Draft on an old base. Issue #362 is open.
- PRs #397–#399 passed exact-head Quality CI; Main Quality CI and Pages deploy after PR #399 both succeeded.
- Full audit: [Run81](docs/run-audits/2026-11-29-run-81.md).

## NOEMA Run79 — NFA workbook provenance and FP068 beneficiary-target crosswalk

## NOEMA Run80 — 2026-11-29

- **Feature Main:** `312a21de3453cf194ca43e2b2cc27159f1f16ca5`
- **NOEMA-005:** native OpenMP Run80; full Neumaier state exact in 40/40 measured cases. One managed KVM guest only; not bare-metal or independent-host replication.
- **NOEMA-007:** metadata-only SQLite aggregate-release ledger prototype; six synthetic tests, including an eight-thread concurrent release gate. Not differential privacy or production-approved.
- **Portfolio:** four active streams; 34 Preliminary records after the Run80 catalogue sync; 0 Published.
- **Governance:** Main currently reports `protected=false`; owner action remains tracked in Issue #362.
- Full audit: [Run80](docs/run-audits/2026-11-29-run-80.md).


**Date:** 2026-11-29  
**Main after feature PRs #391–#392:** 085ade96aea08f99ae0371689e1c63d0a9019f3c  
**Portfolio:** 4 active streams; 32 catalogue entries; 32 Preliminary / 0 Published.

- **AquaSignal:** NFA's 2025 violations page and XLSX link resolve, but the workbook was not retrieved. The reader returned HTTP 400 for the spreadsheet content type and the container failed local DNS before connecting. No bytes, SHA-256, worksheet inventory or drinking-water denominator were obtained; these are tool/runtime limits, not an NFA outage.
- **NOEMA-007:** UNDP's up-to-1.7M direct-benefit aim and GCF's 3.7M anticipated-resilience figure are separate, non-comparable target metrics. GCF's page body returned 403; its 3.7M and 2027-04-12 completion date are metadata-only. LORTA baseline (2,103 households; 1,065 treatment / 1,038 control) and July 2027 endline are evaluation design/timeline facts, not impact results.
- **NOEMA-005:** Run75 frozen artifacts reproduced in exact-head CI. The current runtime is a KVM x86-64 guest with 5 visible CPUs and a 4-CPU quota; no new benchmark or physical-host replication was performed.
- **INFRA-001:** rulesets API returned an empty collection; classic branch-protection details remain unreadable to the integration (403). PR #358 remains Draft on an old base; owner action and independent security/restore review are still required.
- **PRs:** [#391](https://github.com/maisuradzee/bibmom/pull/391) and [#392](https://github.com/maisuradzee/bibmom/pull/392) merged after exact-head CI (1,189 and 1,190 tests passed respectively; one skip each). [Run79 full audit](docs/run-audits/2026-11-29-run-79.md).

---
## NOEMA Run 78 — NFA sample denominator and Georgia landslide warning-to-action evidence

**Date:** 2026-11-29  
**Latest verified research Main before this status-sync PR:** 5a6f987bb4723bf1de75ec94dda0b3d3895716fe  
**Portfolio:** 4 active streams; 32 Preliminary / 0 Published.

- **AquaSignal:** official NFA 2026 programme PDF confirms 550 base drinking-water samples plus approximately 200 additional packaged-water samples (750 planned). The new execution ledger keeps these plan counts separate from actual collection/testing and rejects planned totals as analyte-specific denominators. The 2027 water-monitoring-plan submission deadline is 1 December; as of 29 November no receipt was verified in the sources checked, without inferring non-submission.
- **NOEMA-007:** new Georgia landslide crosswalk separates NEA's 28 monitored landslide bodies / 22 server-integrated systems from UNDP's 11 landslide-prone locations and 150 mixed observation stations. These counts are not directly comparable. Monitoring and ICT dissemination capability do not prove event-level warning delivery, human action or impact.
- **NOEMA-005:** frozen Run75 KVM/OpenMP result reproduced in exact-head PR CI; no new physical CPU experiment. Bare-metal x86-64 and physical ARM64 remain outstanding.
- **INFRA-001:** repository rulesets endpoint returned an empty array; classic branch-protection details returned 403 to the integration. PR #358 remains Draft on an old base; owner protection/read-back and independent security review remain blockers.
- **PRs:** [#386](https://github.com/maisuradzee/bibmom/pull/386) and [#387](https://github.com/maisuradzee/bibmom/pull/387) merged after exact-head CI. A follow-up standards correction removes the REPRODUCED RESULT label from synthetic unit tests; they are software validation only. Main Quality CI and GitHub Pages also succeeded after PR #387 for SHA `5a6f987bb4723bf1de75ec94dda0b3d3895716fe` (CI [46220769900](https://github.com/maisuradzee/bibmom/actions/runs/46220769900); Pages [46220769915](https://github.com/maisuradzee/bibmom/actions/runs/46220769915)). [Run78 full audit](docs/run-audits/2026-11-29-run-78.md).
---

## NOEMA Run 76 — source provenance, FP068 output evidence and test-discovery correction

**Date:** 2026-11-29  
**Starting Main:** cb8c25e2b3515ca46457b8611e999b1a9d5018ff  
**Feature Main after PRs #376–#379:** 730fcf57b9b02789927372400bc13d060a39ef2e  
**Portfolio:** 4 active streams; catalogue 30 Preliminary / 0 Published. NOEMA-2026-036 remains Draft/Preliminary and outside the public catalogue.

- **AquaSignal / Decree №447 Annex:** PR #376 records the official Matsne attachment listing for the corrected 46,049-byte `447-დან.docx` and its exact download endpoint. The web reader rejected `application/msword`; the container download failed without transport metadata. No bytes, SHA-256, extracted Annex text or reuse terms were obtained. The linked source is not labelled unavailable or retrieved; the Legali.ge transcription remains secondary-only and no Annex-specific schedule is operationalized.
- **NOEMA-007 timeline follow-up:** GCF's FP068 page lists Under implementation with estimated completion 2027-04-12, while UNDP's Adaptation page lists project dates 2018–2025. Neither retrieved page shows a clear last-updated timestamp; the discrepancy is unresolved and no closure or approved extension is inferred.
- **NOEMA-007 / Georgia FP068:** PR #377 extends the public aggregate ledger. The undated UNDP page reports 100 vulnerable communities identified; 45 western communities with planning; 15/45 with non-structural measures underway; implementation in the remaining 30 said to begin in autumn 2025; and 50 eastern communities to be covered from 2026. It reports flood-protection works at 15 locations, 12 completed, the final/largest GCF-funded facility under construction, and two residual site statuses not individually stated. It also reports activity in 46 municipalities, more than 10,000 people trained, more than 200 young people in a Green Camp, and 128 scholarship recipients across eight universities. These are implementer-reported outputs, not warning receipt, comprehension, protective action or impact.
- **NOEMA-007 source metadata:** PR #379 records the GCF catalogue entry for the 2025 FP068 Annual Performance Report (UNDP submission, cover date 30 July 2026, 833 KB). The catalogue says it is under GCF Secretariat review and may change. The page returned 403 to the reader; the PDF body was not retrieved or inspected. No report findings are extracted.
- **Test discovery correction:** Exact-head logs for PRs #376 and #377 showed that newly added top-level test functions were not executed because CI uses `unittest discover`. PR #378 converted four AquaSignal and eleven FP068 assertions into `unittest.TestCase` methods. Exact-head CI then discovered and passed all 15. PR #379 added and passed one further metadata guard.
- **NOEMA-005:** Frozen native/CPU-thread reproductions and runtime/memory smoke checks passed in exact-head CI. No new physical-host experiment was performed. Bare-metal x86-64 and physical ARM64 remain open requirements; one MPFR test class was skipped because the MPFR development library is unavailable.
- **INFRA-001:** PR #358 remains Draft, with no submitted reviews; it is 6 commits ahead / 49 behind Main (merge base `4c220f4208aa43a8075523476a9bc9d185cd2b51`). Issue #362 remains open. Rulesets were last observed empty; classic branch-protection details returned 403 to the integration. No administrative protection change is claimed.
- **Governance:** 39 PRs were open at the final check. Only the Run76 PRs were merged, after exact-head CI and public-content checks. No legacy Draft PR was auto-merged.
- **Safety:** No household-level records, exact well coordinates, private samples, secrets, private backup contents, new Supabase project or other project's database were added or used.

Exact-head CI:
- PR #376 [46212567547](https://github.com/maisuradzee/bibmom/actions/runs/46212567547) — success; 1,142 tests / 1 skipped. The new function-style tests were not discovered; this was corrected in PR #378.
- PR #377 [46212731475](https://github.com/maisuradzee/bibmom/actions/runs/46212731475) — success; 1,142 tests / 1 skipped. Its new function-style tests were likewise not discovered; corrected in PR #378.
- PR #378 [46212918306](https://github.com/maisuradzee/bibmom/actions/runs/46212918306) — success; 1,157 tests / 1 skipped, including all 15 newly discoverable AquaSignal/FP068 tests.
- PR #379 [46213045537](https://github.com/maisuradzee/bibmom/actions/runs/46213045537) — success; 1,158 tests / 1 skipped, including the GCF APR metadata guard.

PRs merged:
- [#376](https://github.com/maisuradzee/bibmom/pull/376) — `b1af3e825acddfd3c7c66aa2a13c8412df7b00e5`
- [#377](https://github.com/maisuradzee/bibmom/pull/377) — `f32d69f391b96caede0fc898663de9bb7cbb56d7`
- [#378](https://github.com/maisuradzee/bibmom/pull/378) — `52b76bbc79a4d416488b2fa828eb6d4a38b69634`
- [#379](https://github.com/maisuradzee/bibmom/pull/379) — `730fcf57b9b02789927372400bc13d060a39ef2e`

**Deployment:** PR build, schema validation, frozen-result reproduction and publication-boundary checks succeeded. A post-merge Main Quality CI run and GitHub Pages deployment for final feature Main `730fcf57` were not independently exposed by the available workflow-run query; therefore Pages is not claimed updated in this audit.

Full audit: [docs/run-audits/2026-11-29-run-76.md](docs/run-audits/2026-11-29-run-76.md).
---

## NOEMA Run 75 — completed and deployed

**Date:** 2026-11-29  
**Starting Main:** bb8a86114613b4349360d1e5dd1b119c04c9ba4a  
**Final Main:** de7240b72de4d72ec1c44ee882bede76d2013847  
**Portfolio:** 4 active streams; catalogue 30 Preliminary / 0 Published. NOEMA-2026-036 remains a Draft/Preliminary evidence map outside the public catalogue.

- **NOEMA-005:** The exact Run73 C/OpenMP source was rerun in a second managed KVM guest reporting Intel Xeon Platinum 8573C. 40 configurations / 800 reductions reproduced the same accuracy totals as Run73: naive 0/160, Kahan 40/160, full-state Neumaier 160/160, long double 120/160, pairwise 0/160. Neumaier 8/4 median ratios were mixed (0.953832 interleaved; 1.014561 grouped); no general 8-worker advantage is claimed. This is not a verified independent physical host, bare-metal or ARM64 result. [NOEMA-2026-035](research/preprints/NOEMA-2026-035-noema005-independent-kvm-replication-2026-11-29.md), [PR #370](https://github.com/maisuradzee/bibmom/pull/370).
- **NOEMA-007:** Added a public aggregate evidence-stage ledger for Georgia FP068. GCF IEU's February 2026 documentary scorecard rates risk knowledge and detection/observation High, warning communication and preparedness Moderate; the FP068 site-visit cell is blank. LORTA baseline n=2,103 (1,065 treatment / 1,038 control) is evaluation-design metadata, not impact evidence; endline expected July 2027. NEA's 25 Nov seven-basin consultation and 16 Nov COP31 presentation are dated events, not final plan adoption or proof of alert receipt/action. [NOEMA-2026-036 draft](research/drafts/NOEMA-2026-036-georgia-fp068-evidence-ledger-2026-11-29.md), [PR #373](https://github.com/maisuradzee/bibmom/pull/373).
- **AquaSignal:** NEA's 26 Nov announcement confirms the scope of the 2021–2025 groundwater report and nitrate-risk field methodology (groundwater status, automatic monitoring, historical-data digitization and future network development). The linked RAR could not be retrieved: browser reader returned HTTP 400 for application/octet-stream and direct container download failed. No report bytes, SHA-256 or numerical results are claimed.
- **INFRA-001:** PR #358 remains Draft, no submitted reviews, 6 commits ahead / 44 behind final Main. Rulesets API returned an empty list; classic branch-protection detail API returned HTTP 403 to the integration, so detailed protection settings cannot be independently re-read. Issue [#362](https://github.com/maisuradzee/bibmom/issues/362) remains open for repository-owner action. PR #358 must be refreshed and independently reviewed before any merge.
- **Governance backlog:** 39 PRs were open at final audit; all were Draft. They were not auto-merged. The 2026-11-29 comparison for PR #358 is 6 ahead / 44 behind; other legacy drafts require their own current-head review before any action.
- **Safety:** No new Supabase project or other project database was created or used. No household-level records, private well coordinates, owner/contact data, secrets or backup contents were added to public Git.

Exact-head CI:
- PR #370 [46211238754](https://github.com/maisuradzee/bibmom/actions/runs/46211238754) — success.
- PR #373 [46211536339](https://github.com/maisuradzee/bibmom/actions/runs/46211536339) — 1,142 passed / 1 skipped; draft completeness, schema validation, frozen reproduction, site build and publication boundary passed.
- PR #374 [46211821666](https://github.com/maisuradzee/bibmom/actions/runs/46211821666) — 1,144 passed / 1 skipped; all required checks passed.

Post-merge Main Quality CI for final Main de7240b72de4d72ec1c44ee882bede76d2013847 succeeded (1,144 passed / 1 skipped; [46211886461](https://github.com/maisuradzee/bibmom/actions/runs/46211886461)). GitHub Pages deployment succeeded ([46211886468](https://github.com/maisuradzee/bibmom/actions/runs/46211886468)); site build reported 0 Published / 30 Preliminary / 30 generated pages.

Full audit: [docs/run-audits/2026-11-29-run-75.md](docs/run-audits/2026-11-29-run-75.md).
---

## NOEMA Run 73 — native OpenMP algorithm comparison

**Date:** 2026-11-29  
**Main after PR #364:** `4b49703bc4a719861fd2fc9f2306e7b2becdaf1d`

- 40 configurations, 800 timed reductions, five algorithms, two deterministic cancellation layouts and requested/observed OpenMP teams of 1/2/4/8.
- Neumaier worker-local sum plus compensation matched the analytic reference in 160/160 repetitions. Naive: 0/160; Kahan: 40/160; `long double`: 120/160; recursive pairwise: 0/160 on these fixtures.
- The host was an x86-64 KVM guest with a four-CPU-equivalent cgroup quota. Results are synthetic and virtualized, not bare-metal or independent-host replication.
- Frozen raw/derived artifacts, source, runner, manifest and schemas were added; exact-head CI [46207409626](https://github.com/maisuradzee/bibmom/actions/runs/46207409626) succeeded.
- Research record: [NOEMA-2026-033](research/preprints/NOEMA-2026-033-noema005-openmp-algorithm-comparison-2026-11-29.md).

---

## NOEMA Run 72 — drinking-water reporting completeness and resident-array scaling re-analysis

**Date:** 2026-11-29  
**Starting Main:** 4b31d61636264c182fb89975ee8c96e87694a253  
**Feature Main after PR #360 and PR #361:** 4c7cbc3ffe2344097ebfb4f018c691d8af7a76d7  
**Portfolio:** 4 active streams; catalogue 28 Preliminary / 0 Published.

- **AquaSignal / NOEMA-2026-016 v1.1:** the Government of Georgia's sixth-cycle UNECE/WHO drinking-water report lists E. coli non-compliance percentages without exact denominators or urban/rural split; the table-specific sample-origin field is blank; arsenic, fluoride, lead and nitrate chemical-compliance percentages are blank. Missing values are preserved as not-reported, not zero. PR [#360](https://github.com/maisuradzee/bibmom/pull/360) merged as 92d5d2aa49edbdf42f90ed6428e93ad450a0a565.
- **NOEMA-005 / NOEMA-2026-032 v1.1:** Run 71's 96 MiB resident-array experiment remains one managed x86-64 KVM result. Run 72 derived 8/4 median ratios 0.991092, 1.017853, 1.000776 and 0.985363; directions are mixed and do not support a general eight-worker advantage. PR [#361](https://github.com/maisuradzee/bibmom/pull/361) merged as 4c7cbc3ffe2344097ebfb4f018c691d8af7a76d7.
- **NOEMA-007:** no new authorized Georgian warning-event/receipt data or independent survey review; no new local effectiveness estimate.
- **INFRA-001:** PR [#358](https://github.com/maisuradzee/bibmom/pull/358) exact-head CI passed but its base is stale/diverged; it was converted to Draft pending current-base refresh and independent security review. Owner action for Main protection is tracked in [issue #362](https://github.com/maisuradzee/bibmom/issues/362).

Exact-head CI: PR #360 [46201079331](https://github.com/maisuradzee/bibmom/actions/runs/46201079331) — 1,117 passed / 1 skipped; PR #361 [46201271520](https://github.com/maisuradzee/bibmom/actions/runs/46201271520) — 1,119 passed / 1 skipped. Both site builds reported 0 Published, 28 Preliminary and 28 generated HTML pages. Post-merge Main CI and Pages deployment were not independently verified; Pages is not claimed updated.

Full audit: [docs/run-audits/2026-11-29-run-72.md](docs/run-audits/2026-11-29-run-72.md).

---

## NOEMA Run 70 — groundwater denominator audit and native OpenMP oversubscription

**Date:** 2026-11-29  
**Starting Main:** dace04a9c9fbf8a54ec8427cb5505113563e4e2f  
**Feature Main after PR #354 and PR #355 (before this portfolio-audit PR):** c1250f32c386a60626484b404e14a680715e1af7  
**Portfolio:** 4 active streams; catalogue after this PR: 27 Preliminary / 0 Published.

- **AquaSignal / NOEMA-2026-030:** the Government of Georgia's sixth-cycle UNECE/WHO report says 72 groundwater assessment points, 66 wells and 8 springs. The component counts sum to 74 if disjoint, two above the stated 72; the report does not reconcile the difference or define the relationship. In 2024 it reports 394 samples and categories 142/137/100/15; arithmetic matches, but category exclusivity is unstated. The 42 nitrate-risk field-study points are not 42 positive detections. The separate 56-to-88 network target is not proven comparable to the 72 assessment points. Added a fail-closed count audit, schema, public aggregate snapshot and seven focused tests. The NEA 2021–2025 report announcement is recorded, but its linked RAR was not retrieved; no archive checksum or reuse terms are claimed. [PR #354](https://github.com/maisuradzee/bibmom/pull/354), merged as b4bbdf59bbdf48c7a4dc82e1ff18aec9de172427; exact-head CI [46196822915](https://github.com/maisuradzee/bibmom/actions/runs/46196822915) succeeded.
- **NOEMA-005 / NOEMA-2026-031:** native C/OpenMP run, two cancellation layouts, 20 cases and 400 measured runs in one managed x86-64 Linux container. Five CPUs were visible; cgroup quota was four CPU-equivalents; 1/2/4/8 actual worker counts were observed. Naive partials were exact in 0/160 OpenMP runs; worker-local Neumaier state in 160/160. Eight-worker medians were 1.218x–2.099x slower than four-worker medians in all four layout/method comparisons. Raw gzip report, source, runner, manifest, schemas, verifier and tests are included. This is a virtualized-container result, not bare-metal or independent-host replication; no production algorithm changed. [PR #355](https://github.com/maisuradzee/bibmom/pull/355), merged as c1250f32c386a60626484b404e14a680715e1af7; exact-head CI [46196891368](https://github.com/maisuradzee/bibmom/actions/runs/46196891368) succeeded.
- **NOEMA-007:** reviewed the active stream; no new authorized real warning-event/receipt dataset was acquired. The existing timing contract remains synthetic; no operational effectiveness or population result is claimed.
- **INFRA-001:** reviewed backup_manifest.py and verified_restore.py. Existing primitives verify exact manifest bytes with Ed25519 and caller-supplied trusted keys, hash regular files through O_NOFOLLOW descriptors, detect descriptor mutation, and stage exact restore bytes in private temporary storage before rechecking digest/length. No new bypass was identified. A usability hardening opportunity remains: callers must manually connect signature verification to verified restore; a high-level signed-restore wrapper would reduce misuse. Main branch protection remains an owner/admin blocker.
- **Research catalogue:** 27 Preliminary / 0 Published after this PR; all four portfolio streams reviewed 2026-11-29. No fifth stream was added.

The new records remain Preliminary pending independent review. No current groundwater contamination prevalence, population exposure, legal-compliance conclusion or general CPU speedup is claimed. See [Run 70 full audit](docs/run-audits/2026-11-29-run-70.md).

---

## NOEMA Run 69 — C11 nitrate-basis conflict and public URL credential guard

**Date:** 2026-11-29  
**Starting Main:** `46ccfc8abcc66bdcd44784223482274c535cf69d`  
**Main after PR #351 and PR #352:** `a49fcfec9c2340dac7aeeba38d6a92c8ad2ee050`  
**Portfolio:** 4 active streams; 25 Preliminary / 0 Published after this run's catalogue update.

- **AquaSignal / NOEMA-2026-029:** the official WiseGeorgia C11 page's groundwater chart/table and threshold use mg NO3/L, while its general unit specification says mg NO3-N/L for groundwater too. The conflict is recorded as unresolved; no automatic basis selection or threshold comparison is allowed. Added a provenance-preserving Decimal conversion result that retains source/converted values, bases, rounded factor, operation and factor-source ID. Synthetic only; no sample-level or current-exposure result. [PR #351](https://github.com/maisuradzee/bibmom/pull/351).
- **NOEMA-007:** public warning-source URLs now reject credential-like query parameter names after NFKC normalization and bounded percent-decoding, plus user-info, invalid ports, fragments, control characters and excessive query fields. This is metadata hygiene, not source authentication or SSRF protection. [PR #352](https://github.com/maisuradzee/bibmom/pull/352).
- **NOEMA-005:** frozen CPU-thread reproductions passed CI; no new bare-metal x86-64 or physical ARM64 experiment was run.
- **INFRA-001:** 39 open PRs and 0 open Issues. PR #323 and #291 remain Draft/diverged; repository rulesets are empty and branch-protection API access is denied to this integration. Owner action is still required.
- **Research catalogue:** 25 Preliminary / 0 Published; all four portfolio streams reviewed 2026-11-29.

See [Run 69 full audit](docs/run-audits/2026-11-29-run-69.md).

---

## NOEMA Run 68 — warning receipt and impact-window timing contract

**Date:** 2026-11-29  
**Starting Main:** `024ffaa9e3f45f509f8dd7b604ebc3bfff954509`  
**Feature Main after PR #349 (before audit PR #350):** `787941cdf7e834fcd24db8a007d4fdeeab69a9d8`  
**Portfolio:** 4 active streams; final catalogue: 24 Preliminary / 0 Published; all four streams reviewed 2026-11-29.

- **NOEMA-007 / NOEMA-2026-028:** added a strict aggregate timing contract separating warning issuance, device delivery, direct human acknowledgement, operator-recorded receipt, respondent recall, forecast impact windows and observed-onset intervals. A synthetic fixture reproduces issue-to-impact bounds of 1,798–2,702 seconds and device-delivery-to-impact bounds of 1,470–2,430 seconds. Device delivery is explicitly not human receipt; actionability and population inference remain disabled. No real event data were used. PR [#349](https://github.com/maisuradzee/bibmom/pull/349) merged as `787941cdf7e834fcd24db8a007d4fdeeab69a9d8`; exact-head CI run [46186205441](https://github.com/maisuradzee/bibmom/actions/runs/46186205441) passed 1,078 tests with one skip. Sources: the UNDRR/CIMA Research Foundation 2024 MHEWS risk-knowledge handbook (WMO-hosted), the UNDRR 2017 early-warning definition and Kuller, Schoenholzer & Lienert (2021), Journal of Hydrology 602, 126708.
- **AquaSignal:** PR [#348](https://github.com/maisuradzee/bibmom/pull/348) merged as `024ffaa9e3f45f509f8dd7b604ebc3bfff954509`; exact-head PR CI passed 1,051 tests with one skip. Post-merge Main Quality CI [46185509855](https://github.com/maisuradzee/bibmom/actions/runs/46185509855) and Pages deployment [46185509823](https://github.com/maisuradzee/bibmom/actions/runs/46185509823) succeeded.
- **AquaSignal C11 cross-check:** the official WiseGeorgia C11 page says river/lake nitrate series are mg NO3-N/L, labels the groundwater chart and threshold as mg NO3/L, but its general unit section says nitrate is mg NO3-N/L for groundwater too. This is an internal source-page inconsistency; do not convert or compare groundwater values until NEA supplies an authoritative data dictionary or clarification. The 2016–2017 groundwater figures are historical only.
- **Annual-plan deadline:** Decree №447/2026 sets 2026-12-01 for NEA to submit the 2027 state water-monitoring plan to the Minister. As of 2026-11-29 the deadline is still upcoming; no compliance finding is made.
- **NOEMA-005:** Run 66 was reviewed; no new bare-metal x86-64 or physical ARM64 experiment was performed. Hosted/KVM evidence remains preliminary and environment-limited.
- **INFRA-001:** repository rulesets GET returned an empty list. Branch-protection GET returned 403 Resource not accessible by integration; although repository metadata reports admin permission, this connection cannot verify or change branch-protection settings. Owner/admin verification and a PR-only Main ruleset remain required.
- Post-merge Main Quality CI [46186277644](https://github.com/maisuradzee/bibmom/actions/runs/46186277644) passed 1,078 tests with one skip; Pages build/deploy [46186277636](https://github.com/maisuradzee/bibmom/actions/runs/46186277636) succeeded. No new stream was added. No research was promoted to Published.

No raw warning/device logs, respondent-level data, personal coordinates, private lab rows, credentials, signing keys or private backup payloads were added. No Supabase project was created and no other project's database was used.

See [Run 68 full audit](docs/run-audits/2026-11-29-run-68.md).

## NOEMA Run 67 — WiseGeorgia C10 data freshness audit

**Date:** 2026-11-28  
**Base Main:** `f3cf8bcc1def4cfad10bb4155c68003fc5606afe`  
**Portfolio:** 4 active streams; catalogue before this PR: 22 Preliminary / 0 Published.

- **AquaSignal / NOEMA-2026-027:** official WiseGeorgia C10 metadata shows BOD5 and ammonium coverage for 2004–2018, 17 rivers, 48 monitoring points, mostly monthly sampling; the page was published/last updated in June 2020 despite an annual update-frequency field. A deterministic gate classifies the page as historical-only and not a 2026 operational baseline. This does not prove that newer NEA/WIS data do not exist. [WIS C10 source](https://wis.mepa.gov.ge/Wis/C10?Id=2121).
- The page documents station annual means, basin/national aggregation, complete-series selection, gap filling up to three years and the 2016–2018 class-analysis inclusion rule. These methods were recorded, not rerun on raw data.
- **NOEMA-005:** Run 66 base-SHA and serial/process-clock semantics corrections merged in [PR #347](https://github.com/maisuradzee/bibmom/pull/347); raw samples and measured values unchanged.
- **NOEMA-007:** reviewed; no new authorised Georgian warning-event/after-action dataset was available.
- **INFRA-001:** Main still reports `protected=false`, `protection.enabled=false`, and zero repository rulesets. Draft #323 is 1 ahead / 74 behind; Draft #291 is 11 ahead / 143 behind. Owner/admin action remains required.
- No private station rows, precise coordinates, credentials or restricted attachments were added. No Supabase project was created.

See [Run 67 audit](docs/run-audits/2026-11-28-run-67.md).

## NOEMA Run 66 — biota/sediment transition and native OpenMP reduction

**Date:** 2026-11-28  
**Final Main:** `dde41f241c899b99fb0abea732f79e85b7febebd`  
**Portfolio:** 4 active streams; **22 Preliminary / 0 Published**.

- **AquaSignal / NOEMA-2026-025:** added a metadata-only tracker for Decree №447/2026 Articles 7(3)–(5). It separates the five Article 7(5) programme elements from the actual monitoring-start milestone. Article 7(4) sets 2028-01-01 for the start of monitoring substances requiring biota and bottom-sediment matrices. All programme elements and the start milestone remain `not_verified`; no NEA programme or site/substance/frequency list was retrieved. [PR #344](https://github.com/maisuradzee/bibmom/pull/344).
- **NOEMA-005 / NOEMA-2026-026:** native C11/OpenMP benchmark: 16 cases, 320 repetitions, two synthetic cancellation layouts and 1/2/4 workers. Neumaier state merge matched the exact fixture result in 120/120 OpenMP runs; naive scalar partials in 0/120. Four-worker median speedups were 2.018x and 1.689x versus matching serial Neumaier, but only on one managed virtualized x86-64 host with a four-core quota. No bare-metal or ARM64 replication. [PR #345](https://github.com/maisuradzee/bibmom/pull/345).
- **INFRA-001 audit:** GitHub reports `main.protected=false`, `protection.enabled=false`, and no repository rulesets. Main therefore has no active branch-protection/ruleset gate. Draft #323 is 1 ahead / 72 behind; Draft #291 is 11 ahead / 116 behind; neither has reviews and neither was merged. Owner/admin action is needed to enable PR-only protection and required quality checks; this connected tool set cannot change repository protection settings.
- **NOEMA-007:** reviewed; no authorized Georgian warning-event/after-action dataset was available, so no new population estimate or public aggregate was produced.
- Exact-head CI: #344 [1,041 passed / 1 skipped](https://github.com/maisuradzee/bibmom/actions/runs/46180512991); #345 [1,050 passed / 1 skipped](https://github.com/maisuradzee/bibmom/actions/runs/46181839654). Main Quality CI [1,050 passed / 1 skipped](https://github.com/maisuradzee/bibmom/actions/runs/46181937828) and GitHub Pages deployment [succeeded](https://github.com/maisuradzee/bibmom/actions/runs/46181937848) for the exact Main SHA.
- No research was promoted to Published; independent peer/editorial review remains required.

See [Run 66 full audit](docs/run-audits/2026-11-28-run-66.md).

## NOEMA Run 65 — annual-plan lifecycle evidence and two-phase survey dispositions

**Date:** 2026-11-28  
**Starting Main:** ba037f3e7fd5a3e9f1a3f912b736f45c2586aef3  
**Final Main after research merges:** dfc555456f897c0db587ec0bcf5483a7e00e3e6d  
**Active streams reviewed:** 4  
**Catalogue:** 20 Preliminary / 0 Published  
**New independent streams:** 0

- **AquaSignal / NOEMA-2026-024:** added a metadata-only annual-plan lifecycle contract that keeps NEA submission to the Minister, ministerial approval, public release, implementation and monitoring-data access independent. Government Decree №447/2026 is dated 2026-09-15; Article 3(2)(a) sets the 2026-12-01 submission deadline. As of the 2026-11-28 snapshot, the deadline is upcoming and no submission/approval/publication/implementation evidence was verified. No legal-compliance verdict or public-release deadline is inferred. The official 46,049-byte Annex attachment is listed but its application/msword payload was not retrieved or hashed; no Annex schedule is encoded. [PR #340](https://github.com/maisuradzee/bibmom/pull/340) merged; exact-head CI [46175029821](https://github.com/maisuradzee/bibmom/actions/runs/46175029821) passed **1,011 tests, 1 skipped**; site build: 19 Preliminary / 0 Published.
- **NOEMA-007 / NOEMA-2026-023:** added a screener-first two-phase aggregate contract that separately accounts for frame selection, screening dispositions, post-screener eligibility, main-interview invitation and item outcomes. AAPOR 2023 Standard Definitions 10th edition, Section 2 (pp.36–37), specifies separate screening/main-phase dispositions; Section 7 (p.90) requires weights for two-phase nonresponse subsampling. The model calculates only a descriptive question fraction and is not an AAPOR RR1–RR6 calculator; population estimates, confidence intervals, nonresponse-subsampling weights and public release remain disabled. Synthetic example only. [PR #342](https://github.com/maisuradzee/bibmom/pull/342) merged; exact-head CI [46175157228](https://github.com/maisuradzee/bibmom/actions/runs/46175157228) passed **1,027 tests, 1 skipped**; site build: 20 Preliminary / 0 Published.
- **PR #341** was closed as superseded because it was based on the pre-correction AquaSignal branch and included duplicate AquaSignal history. No changes from #341 were merged; current-Main PR #342 replaced it.
- **NOEMA-005:** frozen thread/benchmark reproductions passed CI; no new physical bare-metal x86-64 or ARM64 experiment was executed.
- **INFRA-001:** exact-diff audit completed for Draft PRs #323 and #291. #323 is based on 0938ea8e..., with 50 workflow steps; current Main has 48. Its scanner checks tracked UTF-8 text, skips binary/non-UTF-8 files and does not scan full Git history; the repo-local manifest/validator is not an external trust anchor. #291 is based on 726c9b3..., has 52 workflow steps and a 50-ID manifest, reintroduces research/** and engineering/** push triggers, and duplicates one README bullet. Both are mergeable=false, have no recorded reviews, and were not merged.
- Portfolio remains four active streams; catalogue is 20 Preliminary / 0 Published. No result was promoted to Published.
- **Post-merge Main push CI and GitHub Pages deployment are not independently verified in this run.** PR exact-head CI and site builds passed; these are not treated as proof of deployment.

- **AquaSignal registry-scope discovery:** Government Decree №424/2026 applies to freshwater drinking-water boreholes deeper than 20 m drilled from 2026-09-01; it excludes pre-existing boreholes and specified mineral/thermal/medicinal waters. The NEA's 2026-09-01 announcement additionally says household wells on citizens' homestead plots are excluded before and after that date. The registry is therefore not a complete sampling frame for all drinking-water sources. Its form contains owner identity/contact fields and exact coordinates; no such data or registry export was copied. [Decree №424/2026](https://matsne.gov.ge/ka/document/view/6991245) · [NEA announcement](https://nea.gov.ge/ge/News/2430).

No respondent-level survey records, personal well coordinates, raw laboratory rows, credentials, signing keys or private backup payloads were added. No Supabase project was created and no other project's database was used.

See [Run 65 full audit](docs/run-audits/2026-11-28-run-65.md).

# NOEMA — დამოუკიდებელი კვლევითი პლატფორმა

[![NOEMA quality checks](https://github.com/maisuradzee/bibmom/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/maisuradzee/bibmom/actions/workflows/ci.yml)

NOEMA აერთიანებს ცოდნის მოძიებას, წყაროების გადამოწმებას, ჰიპოთეზების ჩამოყალიბებას, კვლევების არქივირებასა და შედეგების გამოქვეყნებას.

## პრინციპები

- მტკიცებულებები, ინტერპრეტაციები და ჰიპოთეზები მკაფიოდ გამოიყოფა.
- არსებით მტკიცებებს ახლავს გადამოწმებადი წყაროები.
- კვლევის მეთოდი, შეზღუდვები და გაურკვევლობები დოკუმენტირდება.
- გამოქვეყნებამდე მასალა გადის სარედაქციო და ტექნიკურ შემოწმებას.
- ავტომატიზაცია არ ნიშნავს დაუდასტურებელი შედეგების ავტომატურ გამოქვეყნებას.

## NOEMA Run 64 — multi-limit water chemistry and question-base survey denominators

**Date:** 2026-11-28  
**Research baseline Main:** `66fcdc0a8d876d0bb84b32167049bbfba7b1926e`  
**Active streams reviewed:** 4  
**Catalogue:** 18 Preliminary / 0 Published  
**New independent streams:** 0

- **AquaSignal / NOEMA-2026-021:** added a backward-compatible chemical-measurement v2 contract preserving multiple method-specific limits (e.g. LT-MDL and LRL), explicit censoring-limit references and optional method-declared estimated intervals. Existing v1 remains unchanged. Synthetic tests only; no censoring estimator, Georgian sample data, potability or legal-compliance decision. [PR #336](https://github.com/maisuradzee/bibmom/pull/336) merged; exact-head CI [46169771239](https://github.com/maisuradzee/bibmom/actions/runs/46169771239) passed **984 tests, 1 skipped**; site build: 17 Preliminary / 0 Published.
- **NOEMA-007 / NOEMA-2026-022:** added a question-specific aggregate contract that separately partitions recruitment-frame eligibility, invitation/question dispositions and item outcomes. `all_asked` and `valid_responses_only` are distinct descriptive denominators; not-asked, don't-know, refused and item-missing are preserved. Unknown invitation disposition and zero denominator return null. Population estimates, confidence intervals, AAPOR RR1–RR6 and public release remain disabled. [PR #337](https://github.com/maisuradzee/bibmom/pull/337) merged; exact-head CI [46169964699](https://github.com/maisuradzee/bibmom/actions/runs/46169964699) passed **997 tests, 1 skipped**; site build: 18 Preliminary / 0 Published.
- **PR #336 test correction:** the first run failed only in a test-label expression that attempted to stringify an intentionally huge integer. The fixture was corrected to label by case index; the new exact head passed all quality gates. No production module failure was reported by that first run.
- **Main after PR #336:** `61fc2bb161c0d79c671ccf3fbd14982c3e247d59`; Main Quality CI [46169856770](https://github.com/maisuradzee/bibmom/actions/runs/46169856770) passed **984 tests, 1 skipped** and Pages deployment [46169856792](https://github.com/maisuradzee/bibmom/actions/runs/46169856792) succeeded.
- **Main after PR #337:** `66fcdc0a8d876d0bb84b32167049bbfba7b1926e`; Main Quality CI [46170044612](https://github.com/maisuradzee/bibmom/actions/runs/46170044612) passed **997 tests, 1 skipped** and Pages deployment [46170044610](https://github.com/maisuradzee/bibmom/actions/runs/46170044610) succeeded. Main site build: 18 Preliminary / 0 Published.
- **NOEMA-005:** no new physical/bare-metal CPU experiment. Existing frozen CPU-thread reports and benchmark reproductions passed CI; x86-64 bare metal and ARM64 remain required.
- **INFRA-001:** no new security implementation. PR #323 and #291 remain Draft on stale base SHAs and `mergeable=false`; independent security review, external trust anchor and clean-host restore remain blockers.
- **AquaSignal source access:** the NEA 2021–2025 groundwater RAR link remains identified, but archive bytes were not retrieved or hashed. The 2027 state water-monitoring-plan submission deadline of **2026-12-01** is still upcoming as of 2026-11-28; no breach is inferred. The separate **2027-09-01** nitrate-vulnerable-zone milestone remains a future legal requirement, not evidence that zones have already been designated.
- Portfolio remains four active streams. The catalogue contains **18 Preliminary / 0 Published**. No new stream was added and no result was promoted to Published.

No respondent-level survey records, personal well coordinates, private laboratory rows, household identities, credentials, signing keys or private backup payloads were added. No Supabase project was created and no other project's database was used.

See [Run 64 full audit](docs/run-audits/2026-11-28-run-64.md).

# NOEMA — დამოუკიდებელი კვლევითი პლატფორმა

[![NOEMA quality checks](https://github.com/maisuradzee/bibmom/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/maisuradzee/bibmom/actions/workflows/ci.yml)

NOEMA აერთიანებს ცოდნის მოძიებას, წყაროების გადამოწმებას, ჰიპოთეზების ჩამოყალიბებას, კვლევების არქივირებასა და შედეგების გამოქვეყნებას.

## პრინციპები

- მტკიცებულებები, ინტერპრეტაციები და ჰიპოთეზები მკაფიოდ გამოიყოფა.
- არსებით მტკიცებებს ახლავს გადამოწმებადი წყაროები.
- კვლევის მეთოდი, შეზღუდვები და გაურკვევლობები დოკუმენტირდება.
- გამოქვეყნებამდე მასალა გადის სარედაქციო და ტექნიკურ შემოწმებას.
- ავტომატიზაცია არ ნიშნავს დაუდასტურებელი შედეგების ავტომატურ გამოქვეყნებას.

## NOEMA Run 63 — censored water chemistry and survey-estimand boundaries

**Date:** 2026-11-28  
**Final Main after research merges:** 376114c1de6bac25ddfda66365f59e1ea86a5543  
**Active streams reviewed:** 4  
**Catalogue:** 16 Preliminary / 0 Published

- **AquaSignal / NOEMA-2026-019:** added a synthetic-only chemical measurement contract that preserves less-than/greater-than qualifiers, MDL/LRL/LOQ metadata and QA/QC; non-detects are never converted to zero. The v1 schema stores one limit only; interval-estimated results needing both detection and quantitation limits remain on hold. Microbial enumeration is explicitly excluded. [PR #331](https://github.com/maisuradzee/bibmom/pull/331) merged; exact-head CI passed 964 tests.
- **NOEMA-007 / NOEMA-2026-020:** event-level survey fractions are explicitly unweighted observed-sample fractions; population inference remains disabled without weights/design/variance metadata; endpoint receipts are not people reached. WRP 2025 source notes distinguish 24,249 warning-channel respondents from 16,996 warned respondents asked about ability to act, with 995 impacted respondents not asked the channel items. [PR #333](https://github.com/maisuradzee/bibmom/pull/333) merged; exact-head CI passed 969 tests.
- **NEA source access:** the 2026-11-26 announcement and direct RAR link are verified, but the binary payload was not retrieved or hashed. Decree №447 requires annual plan submission to the Minister by 1 December; as of 28 November the deadline remains upcoming. The Water Resources Management Law separately sets a 2027-09-01 ministerial milestone to identify groundwater nitrate-polluted/at-risk areas and define nitrate-vulnerable zones; designation is not yet evidenced.
- **NOEMA-005:** no new bare-metal CPU experiment. **INFRA-001:** no new production trust-anchor or clean-host restore implementation.
- PR #332 was closed as superseded by current-Main PR #333; its branch history was retained.
- PR site build and publication-boundary checks passed. Main post-merge CI and GitHub Pages deployment remain unverified.

See [Run 63 full audit](docs/run-audits/2026-11-28-run-63.md).

## NOEMA Run 62 — small-supply evidence routing and MHEWS provenance validation

**Date:** 2026-11-28  
**Starting Main:** `609103cfd79d615425fd36164262fb66ebb56a0c`  
**Final Main after research merges:** `7b69e7db6d5465569aecf505db41358aa749d6a8`  
**Active streams reviewed:** 4  
**Catalogue:** 14 Preliminary / 0 Published  
**New independent streams:** 0

- **AquaSignal / NOEMA-2026-017:** reviewed WHO's 2026 drinking-water fact sheet and small-water-supply guidance. The 2024 service-access estimates, 2022 faecal-contamination estimate and annual disease-burden estimate remain separate by reference year and definition. Added a synthetic-only evidence router that distinguishes sanitary inspection, laboratory result, sensor observation, Water Safety Plan review and operator action. It requires opaque supply references, rejects personal/precise-location fields and never emits potability, legal-compliance or public-alert decisions.
- **NOEMA-007 / NOEMA-2026-018:** added a closed Draft 2020-12 schema and validation-before-arithmetic for the UNDRR/WMO MHEWS 2026 source snapshot. 64/136 = 47.0588% describes reporting-country capability completeness, not population coverage. Cross-country mortality association is not treated as causal.
- **PR #327** merged as `fcdd1da3f37a1cc89250fea75d2b0dbffe13a459`; exact-head CI [46159336161](https://github.com/maisuradzee/bibmom/actions/runs/46159336161) passed **940 tests, 1 skipped**; site build: 13 Preliminary / 0 Published.
- **PR #328** merged as `7b69e7db6d5465569aecf505db41358aa749d6a8`; exact-head CI [46159414707](https://github.com/maisuradzee/bibmom/actions/runs/46159414707) passed **945 tests, 1 skipped**; site build: 14 Preliminary / 0 Published.
- **Main post-merge push CI and GitHub Pages deployment are not independently verified in this run.** PR site builds passed; this does not prove the post-merge Pages deployment.
- The official NEA 2021–2025 groundwater RAR remains uninspected and unhashed. The retrieval layer rejected the RAR as inaccessible, and a direct container retrieval attempt failed at DNS resolution. This is a runtime access limitation, not evidence that the NEA server is unavailable.
- The 2026-12-01 deadline for submitting the 2027 state water-monitoring plan is still upcoming as of this run. Submission, ministerial approval and publication remain separate unverified states; no breach is inferred.
- NOEMA-005: no new physical CPU benchmark. Existing frozen-result checks were exercised by PR CI.
- INFRA-001: remains active; independent review of the same-repository trust boundary, external high-water authority and clean-host restore are still required.

No personal well coordinates, sample-level health records, private backup payloads, credentials or signing keys were added. No Supabase project or external project database was created or used.

See [Run 62 audit](docs/run-audits/2026-11-28-run-62.md).

## NOEMA Run 61 — 2026-11-28

- ოთხივე აქტიური კვლევითი ნაკადი გადაიხედა; ახალი ნაკადი არ დამატებულა. კატალოგი: **12 Preliminary / 0 Published**.
- AquaSignal-ის ოფიციალური NEA 2025 ანგარიშის ხელახალი შემოწმებით დადასტურდა: მიწისქვეშა წყლები 124 = 74 რუტინული + 50 საველე-ინსტრუმენტული წერტილი; 74 ლაბორატორიული წერტილი და 681 ანალიზის ჯგუფური რაოდენობა; ნიტრატის 50 საველე წერტილი = 30 წყარო + 19 ჭაბურღილი + 1 საყოფაცხოვრებო ჭა.
- მნიშვნელოვანი scope correction: **73 პარამეტრული დაფარვის წერტილი ზედაპირული წყლის სექციას ეკუთვნის (გვ. 13), არა მიწისქვეშა წყლებს**. ნიტრატის ცხრილის სათაურია **„საყოფაცხოვრებო ჭა“ (household well)** და არა „საკონტროლო ჭა“. ეს კორექტირება უკვე Main-შია PR #316-ით.
- NFA-ს 624 შეუსაბამობა და 12% ეხება 5,000-ზე მეტ **სურსათისა და სასმელი წყლის ერთობლივ** სინჯს; ეს არ არის water-only მაჩვენებელი. სახალხო დამცველის 520 (2023) და 850 (2024) არის დაგეგმილი სინჯები და არა ფაქტობრივად აღებული რაოდენობა.
- [Draft PR #323](https://github.com/maisuradzee/bibmom/pull/323) ამატებს legacy encrypted RSA PEM header-ებისა და tracked symlink-ების fail-closed აღმოჩენას. Exact-head CI [46156943630](https://github.com/maisuradzee/bibmom/actions/runs/46156943630): **942 passed, 1 skipped**; 501 tracked UTF-8 ტექსტური ფაილი შემოწმდა, 3 binary/non-UTF-8 გამოტოვდა, configured findings — 0. PR რჩება Draft-ად დამოუკიდებელი security review-ის მოლოდინში.
- PR #312, #317 და #319 დაიხურა როგორც superseded; არ გაერთიანებულა. PR #318, #320, #322 და #324 დოკუმენტაციის sync გაერთიანდა; PR #321-მა CI-ის დუბლირებული push/PR გაშვებები შეამცირა და დაამატა branch concurrency. PR #322 CI [46156792970](https://github.com/maisuradzee/bibmom/actions/runs/46156792970) და PR #324 CI [46157111281](https://github.com/maisuradzee/bibmom/actions/runs/46157111281) თითოეულმა 927 passed, 1 skipped აჩვენა.
- NOEMA-005-ზე ახალი ფიზიკური ექსპერიმენტი არ ჩატარებულა; frozen reproductions წარმატებულია. NOEMA-007-ში ახალი ავტორიზებული ქართული warning-event/after-action მონაცემები არ მიღებულა.
- Starting Main `c83e530d4330c21166bc230e8eb645dcf0e1fe51`; post-PR #318 Main `34df60f181da4558c02d7c96d767dff1138bb61b`; post-PR #322 Main `0938ea8e81280486cf8d891741f3bb274a5a500e`; post-PR #324 Main `933a5d8afb734b77529ebcf7b0b7c0a3dbf1a341`; post-PR #325 Main `c59baec4f682a81e9cc7b66b15ea977eff7aec00`. Final Main Quality CI [46156865205](https://github.com/maisuradzee/bibmom/actions/runs/46156865205) და Pages deployment [46156865191](https://github.com/maisuradzee/bibmom/actions/runs/46156865191) წარმატებულია. PR #324-ის შემდეგ Main Quality CI [46157174875](https://github.com/maisuradzee/bibmom/actions/runs/46157174875) და Pages deployment [46157174866](https://github.com/maisuradzee/bibmom/actions/runs/46157174866) წარმატებულია. PR #325-ის შემდეგ Main Quality CI [46157372034](https://github.com/maisuradzee/bibmom/actions/runs/46157372034) და Pages deployment [46157372087](https://github.com/maisuradzee/bibmom/actions/runs/46157372087) ასევე წარმატებულია. Pages-ის პირველი deploy მცდელობა დროებითი HTTP 502-ით ჩავარდა; deploy job-ის ხელახლა გაშვება წარმატებით დასრულდა.
- PR #323 exact-head CI [46156943630](https://github.com/maisuradzee/bibmom/actions/runs/46156943630): 942 passed, 1 skipped; 501 UTF-8 text files scanned, 3 binary/non-UTF-8 skipped, zero configured findings. PR remains Draft pending independent security review. PR #325-ის შემდეგ Main `c59baec4f682a81e9cc7b66b15ea977eff7aec00`-ზე გადავიდა; PR #323-ის base `0938ea8...` მოძველებულია და merge-მდე branch refresh და ახალი exact-head CI სჭირდება.
- [Run 61-ის სრული აუდიტი](docs/run-audits/2026-11-28-run-61.md).

## NOEMA Run 60 — 2026-11-28

- ოთხივე აქტიური კვლევითი ნაკადი შენარჩუნებულია; კატალოგი: **12 Preliminary / 0 Published**. ახალი დამოუკიდებელი ნაკადი არ დამატებულა.
- [PR #311](https://github.com/maisuradzee/bibmom/pull/311) გაერთიანდა: AquaSignal-ის NEA 2025 რეგიონული აგრეგატები, დახურული Schema-ები, არითმეტიკული validator, წყლის მაჩვენებლების comparability gate და ახალი Preliminary ქვეკვლევა **NOEMA-2026-016**.
- NOEMA-2026-016-ის მთავარი საზღვარი: NFA-ს 2023 წლის 12% და 624 შეუსაბამობა ეხება **სურსათისა და სასმელი წყლის ერთობლივ** 5,000-ზე მეტ სინჯს; ეს არ არის სასმელი წყლის-only მაჩვენებელი. სახალხო დამცველის ანგარიშში 520 (2023) და 850 (2024) არის დაგეგმილი სასმელი წყლის სინჯები და არა ფაქტობრივად აღებული სინჯების რაოდენობა. ანგარიშში ასევე აღწერილია რეგიონული/მუნიციპალური ინფორმაციის შეზღუდული ხელმისაწვდომობა და კონსოლიდირებული პლატფორმის საჭიროება.
- დაემატა `noema_core/monitoring_frames.py`: გეგმიური განაწილება, შერეული food/water მაჩვენებელი, ზუსტი მრიცხველის/მნიშვნელის არქონა ან sampling-frame/სტანდარტის/მეთოდის metadata-ის ნაკლებობა ვერ გახდება water-only rate-ის საფუძველი.
- PR #311 exact-head Quality CI [46153938582](https://github.com/maisuradzee/bibmom/actions/runs/46153938582): **925 passed, 1 skipped**. Merge commit: `e9c0b8e4dd75aa169e95cdbe81a804c8f1b0b0cb`.
- Main Quality CI [46154013005](https://github.com/maisuradzee/bibmom/actions/runs/46154013005): **SUCCESS**. GitHub Pages deployment [46154013054](https://github.com/maisuradzee/bibmom/actions/runs/46154013054): **SUCCESS**.
- INFRA-001 [Draft PR #312](https://github.com/maisuradzee/bibmom/pull/312) exact-head CI შესრულდა Main base `053f6a744600625f3e8af1b669ba7c1c5ba1c051`-ზე; head `1e411f583f577d4b05994b38b6777811f9277b47`. CI [46154613559](https://github.com/maisuradzee/bibmom/actions/runs/46154613559): **938 passed, 1 skipped**; scanner-მა შეამოწმა 500 tracked UTF-8 ტექსტური ფაილი, გამოტოვა 3 binary/non-UTF-8 ფაილი და დააფიქსირა 0 configured finding. PR რჩება Draft-ად დამოუკიდებელი უსაფრთხოების რეცენზიის მოლოდინში; Main-ის შემდგომი ცვლილების შემდეგ merge-მდე საჭიროა ხელახალი refresh/CI.
- NOEMA-005-ზე ამ გაშვებაში ახალი ფიზიკური CPU ექსპერიმენტი არ ჩატარებულა; Run 59-ის frozen x86-64 KVM შედეგები უცვლელია. NOEMA-007-ში ახალი ავტორიზებული ქართული warning-event/after-action მონაცემები არ მიღებულა.
- [PR #313](https://github.com/maisuradzee/bibmom/pull/313) Run 60 დოკუმენტაციასა და პორტფელს აახლებს; exact-head CI [46154258110](https://github.com/maisuradzee/bibmom/actions/runs/46154258110): **925 passed, 1 skipped**; merged Main SHA `ba38115d99a39490c97487d33c2bf2337b3740d8`. Main Quality CI [46154330441](https://github.com/maisuradzee/bibmom/actions/runs/46154330441) და Pages deployment [46154330299](https://github.com/maisuradzee/bibmom/actions/runs/46154330299) წარმატებულია.
- [PR #314](https://github.com/maisuradzee/bibmom/pull/314) ასრულებს Run 60-ის მიმდინარე-head დოკუმენტაციის შემოწმებას; exact-head CI [46154523815](https://github.com/maisuradzee/bibmom/actions/runs/46154523815): **925 passed, 1 skipped**. Final Main Quality CI [46154593098](https://github.com/maisuradzee/bibmom/actions/runs/46154593098) და Pages deployment [46154593102](https://github.com/maisuradzee/bibmom/actions/runs/46154593102) წარმატებულია; Main SHA `053f6a744600625f3e8af1b669ba7c1c5ba1c051`.
- მოძველებული PR #306 და #307 დაიხურა როგორც superseded; მათი Git ისტორია შენარჩუნებულია. PR #291 კვლავ ცალკე review-ს საჭიროებს.

[Run 60-ის სრული აუდიტი](docs/run-audits/2026-11-28-run-60.md).

## NOEMA Run 57 — 2026-11-28

- ოთხივე აქტიური ნაკადი გადაიხედა; ახალი ნაკადი არ დამატებულა. კატალოგი: **11 Preliminary / 0 Published**.
- [PR #302](https://github.com/maisuradzee/bibmom/pull/302) ამკაცრებს NOEMA-005 Experiment 002-ის frozen verifier-ს: ზუსტად ექვსი runner/architecture/GIL-runtime cell, უნიკალური cell ID-ები, თითო cell-ზე 64 configuration და 192 measured run, თითო method-ზე 48 run, bounded counts და finite/ordered/consistent speedup summary. Mutation tests ამოწმებს per-cell corruption-ს მაშინაც, როცა global totals უცვლელია. ეს არის არსებული hosted snapshot-ის უფრო ძლიერი აუდიტი და არა ახალი CPU benchmark.
- PR #302 exact-head Quality CI [46139381431](https://github.com/maisuradzee/bibmom/actions/runs/46139381431): **878 passed, 1 skipped**. PR გაერთიანდა Main SHA a3e17a3169eb59cdbc85656d8be4dfec8d5f900c.
- INFRA-001 current-Main [Draft PR #304](https://github.com/maisuradzee/bibmom/pull/304) ამატებს 50-ვე named CI step-ის exact-body contract-ს და no-op/unlisted/unnamed-step regression tests-ს; ასევე tracked UTF-8 text credential preflight-ს. Exact-head CI [46139730927](https://github.com/maisuradzee/bibmom/actions/runs/46139730927): **889 passed, 1 skipped**; 474 tracked UTF-8 file შემოწმდა, 3 binary/non-UTF-8 file გამოტოვდა, findings არ ყოფილა.
- PR #304 რჩება Draft: manifest და validator ერთსა და იმავე public repository-შია, scanner pattern-based-ია და დამოუკიდებელ trust anchor-ს არ წარმოადგენს. საჭიროა დამოუკიდებელი security review; external high-water, encrypted offsite backup და clean-host restore არ განხორციელებულა.
- AquaSignal-ის 2026-12-01 გეგმის წარდგენის ვადა 2026-11-28 მდგომარეობით ჯერ არ იყო გასული; ახალი ოფიციალური გეგმა/receipt/approval ან NEA RAR payload არ მიგვიღია. NOEMA-007-ს ახალი ავტორიზებული Georgian warning-event მონაცემები არ დამატებია.
- PR #303 დაიხურა როგორც superseded და არ გაერთიანებულა. PR #291 კვლავ unmerged-ია და current-Main review სჭირდება.
- Post-merge Main Quality CI და Pages deployment PR #302-ის merge commit-ზე დამოუკიდებლად ვერ გადამოწმდა; PR-level site build და publication-boundary checks წარმატებულია, მაგრამ Pages განახლებულად არ გამოცხადებულა.

[Run 57-ის სრული აუდიტი](docs/run-audits/2026-11-28-run-57.md).

## NOEMA Run 56 — 2026-11-28

- ოთხივე აქტიური კვლევითი ნაკადი გადაიხედა; ახალი ნაკადი არ დამატებულა. კატალოგი: **11 Preliminary / 0 Published**.
- [PR #297](https://github.com/maisuradzee/bibmom/pull/297) ამატებს AquaSignal-ის Decree №447/2026 წლიური წყლის მონიტორინგის გეგმის evidence-intake პროტოტიპს. გეგმის ბაიტები და დანართები №1/№2 ჯერ არ მიგვიღია; შედეგი არის `NOT_ASSESSABLE_SOURCE_UNINSPECTED`, არა სამართლებრივი დარღვევა ან შესაბამისობის დასკვნა.
- [PR #298](https://github.com/maisuradzee/bibmom/pull/298) NOEMA-007-ის გაყინული 80.0% warning-receipt და 63.8% conditional action აგრეგატებიდან იღებს დაახლოებით 51.0/29.0/20.0 კომპოზიციას 100 დაზარალებულ ზრდასრულზე. ეს არ არის ახალი მიკრომონაცემთა ანალიზი, მიზეზობრივი შედეგი ან საქართველოს შეფასება; შედეგი ეთანხმება UNDRR-ის 2026-10-13 შეჯამებას.
- AquaSignal-ის PR #297 CI: **868 passed, 1 skipped**. NOEMA-007 PR #298 CI: **874 passed, 1 skipped**. ორივე ზუსტი head SHA შემოწმდა; ორივე PR გაერთიანდა.
- INFRA-001 Draft PR #291 არ გაერთიანებულა. სტატიკური აუდიტი აჩვენებს, რომ workflow contract ამოწმებს step ID-ებსა და aggregate gate-ს, მაგრამ თითოეული step-ის რეალურ command body-ს არ აფიქსირებს; ასევე URL preflight არ არის სრული secret scanner. საჭიროა command fingerprint/expected-command contract და დამოუკიდებელი security review.
- NOEMA-005-ზე ახალი ფიზიკური CPU ექსპერიმენტი არ ჩატარებულა. Run 55-ის hosted artifact reproduction უცვლელია; ფიზიკური x86-64/ARM64, RSS/native memory და DRAM counter-ები კვლავ ბლოკერია.
- Main research SHA: `88ff7ec9bf66eb6cf52087f8f2561f0ace866743`. GitHub Pages deploy: [46137522563](https://github.com/maisuradzee/bibmom/actions/runs/46137522563) — წარმატებული. Post-merge Main Quality CI [46137682863](https://github.com/maisuradzee/bibmom/actions/runs/46137682863) წარმატებით დასრულდა: **874 passed, 1 skipped**. GitHub Pages deployment [46137682856](https://github.com/maisuradzee/bibmom/actions/runs/46137682856) წარმატებით დასრულდა.

[Run 56-ის სრული აუდიტი](docs/run-audits/2026-11-28-run-56.md).

## NOEMA Run 55 — 2026-11-28

- ოთხივე კვლევითი ნაკადი გადაიხედა; ახალი ნაკადი არ დამატებულა. კატალოგი: **9 Preliminary / 0 Published**.
- [PR #285](https://github.com/maisuradzee/bibmom/pull/285) განაახლებს NOEMA-007-ს: `CountryIncomeLevel` მკაფიოდ არის ქვეყნის დონის კლასიფიკაციად მონიშნული და არა რესპონდენტის პირად შემოსავლად; დაემატა ოთხი აღწერითი percentage-point contrast. მიზეზობრივი ან დიზაინზე მორგებული ეფექტი არ არის ნავარაუდევი.
- [PR #288](https://github.com/maisuradzee/bibmom/pull/288) ამატებს NOEMA-005 Experiment 002-ის ექვსი hosted artifact-ის დამოუკიდებელ გამეორებას: 6/6 ZIP და 6/6 JSON SHA-256 დაემთხვა; 384 კონფიგურაცია და 1,152 გაზომილი გაშვება ხელახლა დაითვალა. სრული Neumaier state — 288/288 სწორი დამრგვალება; scalar Neumaier და worker-local `math.fsum` — 252/288; naive — 0/288. threaded კონფიგურაციებს serial baseline-ზე wall-time უპირატესობა არ ჰქონდათ.
- [PR #290](https://github.com/maisuradzee/bibmom/pull/290) აფიქსირებს AquaSignal-ის წყაროებზე წვდომის საზღვრებს: NEA-ს ოფიციალური RAR ბმული იხსნება, მაგრამ ამ გარემოში `application/octet-stream` payload ვერ ჩამოიტვირთა; SHA და დანართის შინაარსი უცნობია. Folketing Q199-ის საბოლოო პასუხის თარიღი 2026-11-16 დადასტურებულია, მაგრამ PDF-ის ტექსტი არ განხილულა.
- [PR #292](https://github.com/maisuradzee/bibmom/pull/292) განაახლებს NOEMA-007-ის საჯარო კატალოგს ვერსიამდე 1.2 და ინახავს ჯგუფების ერთეულის/მტკიცებულების შეზღუდვებს.
- INFRA-001-ის CI recovery წინადადება ჯერ Draft-ია: v3 branch-ის ზუსტ SHA-ზე CI წარმატებულია (875 tests, 1 skipped; 50/50 required steps), 51 draft შემოწმდა, ოთხი მხოლოდ metadata/heading repair გაკეთდა runner-ის დროებით გარემოში; 0 დარჩენილი validation error და 0 source URL issue. კვლევის შინაარსი, ტესტები და frozen results არ შეცვლილა. დამოუკიდებელი security review და მიმდინარე Main-ზე rebase კვლავ აუცილებელია; ცვლილება Main-ში არ გაერთიანებულა.
- კვლევითი Main baseline PR-ების შემდეგ: `cfa02bc52ea467b8f00bcd72266bdcefe07b2eda`. Main Quality CI: **858 passed, 1 skipped**. GitHub Pages build და deploy წარმატებულია.
- შემდეგი AquaSignal ვადა: **2026-12-01** — 2027 წლის სახელმწიფო წყლის მონიტორინგის გეგმის მინისტრისთვის წარდგენის შემოწმება. 2026-11-28 მდგომარეობით ვადა ჯერ არ იყო გასული; წარუდგენლობა ან სამართლებრივი დარღვევა არ დადგენილა.

[Run 55-ის სრული აუდიტი](docs/run-audits/2026-11-28-run-55.md)

## სტრუქტურა

- `index.html` — მთავარი გვერდი.
- `docs/NOEMA_OPERATING_MODEL.md` — DISCOVERY · RESEARCH · INNOVATION-ის ერთიანი სამუშაო მოდელი.
- `docs/AQUASIGNAL_MVP.md` — წყლის ხარისხის ოპერატორული ადრეული სიგნალის პროტოტიპის არქიტექტურა.
- `docs/AQUASIGNAL_EVENT_STORE.md` — ინციდენტების კერძო, append-only SQLite event store-ის უსაფრთხოების საზღვრები და აღდგენის შეზღუდვები.
- `docs/OFFSITE_BACKUP_ARCHITECTURE.md` — off-host backup/recovery არქიტექტურა; local detached Ed25519 manifest verification უკვე პროტოტიპად არსებობს, მაგრამ encryption/decryption, provider retention, anti-rollback high-water და clean-host restore ჯერ არ არის დანერგილი; `data/noema-backup-manifest.schema.json` განსაზღვრავს მკაცრ, საიდუმლო მასალის არმქონე metadata contract-ს.
- `docs/architecture/infra001-independent-trust-domain-and-clean-host-recovery.md` — Run 59-ის უსაფრთხო, vendor-neutral data/control/recovery plane დიზაინი; მხოლოდ არქიტექტურული წინადადებაა და დამოუკიდებელ უსაფრთხოების რეცენზიამდე წარმოებაში არ ინერგება.
- `noema_core/nitrate_nitrite.py` — Decimal-based nitrite basis conversion and a WHO-only combined nitrate/nitrite ratio requiring one same-sample drinking-water record; it does not decide Georgian legal compliance.
- `noema_core/nitrate_benchmarks.py` — source-provenance-aware nitrate reference comparison; rejects matrix/basis mismatches and never decides legal compliance or potability.
- `noema_core/aquasignal_groundwater.py` — metadata-only Decree №447 Article 7(1)-(2) readiness gate: uses hydrogeological-unit scope before groundwater-body designation and never assigns good/poor status; caller attestations are not cryptographic verification.
- `noema_core/annual_plan_deadline.py` — date-explicit classifier for the Decree №447 annual plan submission-to-Minister deadline; it separates submission evidence from public release and never infers non-submission or legal breach from missing public evidence.
- `noema_core/backup_manifest.open_verified_artifact()` — caller must provide a trusted `max_staged_byte_length`; the returned handle contains the exact hash-verified bytes, and callers must consume it rather than reopen the source path. The size cap is a resource bound, not encryption or a production restore pipeline.
- `noema_core/aquasignal.py` — AquaSignal-ის დეტერმინისტული, მხოლოდ გადაწყვეტილების მხარდამჭერი წესების ძრავა.
- `noema_core/aquasignal_store.py` — ინციდენტების replay-ზე დაფუძნებული SQLite persistence, SHA-256 audit chain და unsigned caller-supplied checkpoint-ის hash/count comparison.
- `noema_core/aquasignal_checkpoint.py` — exact canonical payload-ზე detached Ed25519 checkpoint verification, event-chain head matching და caller-managed external monotonic high-water guard; private keys და high-water storage ამ public prototype-ში არ ინახება.
- `noema_core/action_readiness.py` — NOEMA-007-ის event/area aggregate-only warning-to-action metrics validator; endpoint receipts და survey denominators განცალკევებულია.
- `noema_core/backup_manifest.py` — strict Draft 2020-12 manifest validator, streamed plaintext/ciphertext SHA-256/byte-length verifier და caller-supplied trusted Ed25519 public key-ით exact-byte detached-signature verification; decryption, provider retention, anti-rollback და restore ცალკე ეტაპებია.
- `open_verified_artifact()` returns the exact hash-verified bytes in a staged handle; restore callers must consume that handle rather than reopen the source path.
- `noema_core/restore_attestation.py` — same-host/offsite restore-drill attestation completeness gate; it never authenticates caller-supplied evidence by itself.
- `noema_core/mission.json` და `noema_core/mission.py` — მანქანურად წაკითხვადი მისია, ინფორმაციის წვდომის პოლიტიკა და ავტონომიური მოქმედებების წესები.
- `noema_core/jobs.py`, `noema_core/jobs_cli.py`, `noema_core/worker.py`, `noema_core/supervisor.py`, `noema_core/workflows.py`, `noema_core/scheduler.py` და `noema_core/service.py` — მდგრადი queue/worker, metrics და verified SQLite backup/restore CLI.
- `assets/styles.css` და `assets/articles.css` — მთავარი გვერდისა და კვლევითი სტატიების ვიზუალური სტილები.
- `data/research.json` — საჯარო, ვერსიაკონტროლირებადი კვლევების კატალოგი; `data/research.schema.json` განსაზღვრავს ჩანაწერების სტრუქტურას. ეს არის ამჟამინდელი სტატიკური კატალოგი და არა Supabase/სერვერული მონაცემთა ბაზა.
- `data/research-portfolio.json` და `data/research-portfolio.schema.json` — 3–5 აქტიური კვლევითი ნაკადის საერთო პორტფელი, თითოეული ნაკადის კითხვით, მეთოდით, წყაროებით, რისკებით, სტატუსითა და შემდეგი ნაბიჯით.
- `data/noema-003/` — NOAA-ს ფიქსირებული მონაცემთა ამონარიდი, NASA/HadCRUT5/NOAA snapshot-ები, provenance metadata და გამეორებადი შედეგები.
- `data/noema-005/` — binary64 ჯამის რიგითობის ექსპერიმენტის გაყინული შედეგები, ზუსტი reference შედარება და runtime/CPU-thread benchmark არტეფაქტები; 2026-11-27-ის ხუთი hosted GIL/free-threaded run pair (ათი artifact, 1,440 threaded run) sanitized `.json.gz.b64` ფორმით ინახება, thread IDs-ისა და დეტალური host build-ის გარეშე.
- `data/noema-007/` — Georgia basin-plan chronology and COP31 agency-reported early-warning capability signal; UNDRR/WMO 2026 early-warning და anticipatory-action aggregate snapshots, privacy-safe action-readiness schema და WRP 2025-ის დამოუკიდებლად გამეორებული warning/action aggregate; Parquet მხოლოდ ephemeral CI runner-ზე იტვირთება, საცავში რჩება მხოლოდ aggregate JSON.
- `data/noema-006/` — AquaSignal-ის WRP 2025 WP22443 water-harm aggregate, pinned source hashes და strict schema; self-reported harm ცალკეა შენარჩუნებული ლაბორატორიული წყლის ხარისხისგან.
- `scripts/reproduce_aquasignal_wrp2025_water_harm.py` და `.github/workflows/aquasignal-wrp2025-water-harm.yml` — WP22443-ის PROJWT-შეწონილი კატეგორიები და გამომცემლის code-1 + code-3 rounding rule-ის გამეორება.
- `scripts/reproduce_noema007_wrp2025.py` და `.github/workflows/noema007-wrp2025-reproduction.yml` — pinned WRP 2025 Parquet-ის Git blob/SHA-256 შემოწმება და PROJWT-შეწონილი warning/action აგრეგატების დამოუკიდებელი გამეორება.
- `research/drafts/` — სამუშაო ჩანაწერები; Pages არტეფაქტში არ შედის, თუმცა საჯარო GitHub საცავში იკითხება.
- `research/preprints/` — წინასწარი, მომხმარებლისთვის მკაფიო გაფრთხილებით გამოჩენილი კვლევები.
- `research/published/` — სრული გამოქვეყნების საკონტროლო სიის გამვლელი კვლევები.
- `research/TEMPLATE.md` — კვლევის დოკუმენტის შაბლონი.
- `.github/workflows/ci.yml` — საბაზისო შემოწმებები.
- `scripts/build_site.py` — Markdown კვლევების უსაფრთხო HTML-გვერდებად გარდაქმნა და საჯარო არტეფაქტის აწყობა.
- `scripts/validate_drafts.py` — დრაფტების მინიმალური სარედაქციო სისრულის ავტომატური შემოწმება.
- `scripts/verify_noema005_arm64_artifacts.py` — offline verifier for frozen ARM64 benchmark ZIP/raw-report SHA-256, raw-sample accuracy, CPU/wall ratios and recomputed median speedups; raw reports/thread IDs are not committed.
- `requirements-site.txt` — ფიქსირებული Markdown renderer ვერსია.
- `.github/workflows/deploy.yml` — საჯარო ფაილების შერჩევა და Pages deployment.

## მიმდინარე კვლევა

- [NOEMA-2026-006 AquaSignal](research/drafts/NOEMA-2026-006-aquasignal-water-early-warning.md) — სასმელი წყლის მონიტორინგის მონაცემების ადრეული სიგნალები; დოკუმენტური discovery, სინთეზური წესების ძრავა და ადგილობრივი event-store პროტოტიპი, საველე ვალიდაციის გარეშე.
- [AquaSignal — საქართველოს მიწისქვეშა წყლის მონაცემებზე წვდომა და ჭაბურღილების რეგისტრაციის სამართლებრივი ფარგლები](research/drafts/NOEMA-2026-006-georgia-water-data-access-update-2026-11-27.md) — ოფიციალური 2021–2025 ანგარიშის არქივის წვდომა და 2026 წლის №424 რეგულაციით შექმნილი ახალი რეესტრის ფარგლები; პირადი მონაცემები არ არის შეტანილი.

- [AquaSignal — საქართველოს წყლის მონიტორინგის ქსელების ინვენტარი](research/drafts/NOEMA-2026-006-georgia-water-monitoring-inventory-2026-11-26.md) — ოფიციალური ქსელების მასშტაბი და მონაცემთა ხელმისაწვდომობის ზღვარი.
- [AquaSignal — WRP 2025 drinking-water harm independent reproduction](research/preprints/NOEMA-2026-006-aquasignal-wrp2025-water-harm-reproduction.md) — WP22443-ის 7% + 6% = 13% გამომცემლის rounding rule-ით; self-reported harm და არა ლაბორატორიული contamination.
- [AquaSignal — საქართველოს დადგენილება №447: წყლის მონიტორინგის ოპერაციული მოთხოვნები](research/drafts/NOEMA-2026-006-aquasignal-georgia-decree447-water-monitoring-2026-11-28.md) — 1 დეკემბრის წლიური გეგმის ვადა, რისკზე დაფუძნებული/მიკრობიოლოგიური მონიტორინგი, გამოძიებითი პროგრამა და 2028 წლის ბიოტა/ნალექის გარდამავალი მოთხოვნა და 2027 წლის ნიტრატებისადმი მოწყვლადი ზონების იდენტიფიკაციის ვადა; ონკანის წყლის კონტროლი ცალკეა.
- [NOEMA-2026-011 — groundwater quantitative-status readiness and Decree №447 Annex source audit](research/preprints/NOEMA-2026-011-georgia-groundwater-quantitative-readiness.md) — Article 7(1)-(2) primary HTML facts; Annex 2 frequency/method rows remain secondary-transcription-only because the official DOCX was not retrieved or hashed.
- [NOEMA-2026-007 — WRP 2025 გაფრთხილების მიღებისა და მოქმედების შესაძლებლობის დამოუკიდებელი გამეორება](research/preprints/NOEMA-2026-007-wrp2025-warning-action-reproduction.md) — PROJWT-შეწონილი აგრეგატები, ზუსტი მნიშვნელები და საქართველოს 99-კაციანი ბაზის შეზღუდვა.
- [NOEMA-007 — საქართველოს შვიდი მდინარის აუზის MHRM გეგმების სტატუსის შეჯერება](research/drafts/NOEMA-2026-007-georgia-basin-readiness-2026-11-27.md) — NEA 25.11.2026 preparation/consultation notice compared with GEO Outlook's secondary 2024–2026 project-result claim; conflicting stage/ambiguous '4 basins' wording retained as UNRESOLVED_SOURCE_STATUS; no approval or 7/11 coverage claim.
- [NOEMA-2026-007 — საქართველოს ადრეული გაფრთხილების შესაძლებლობები: COP31-ის სააგენტოს სიგნალი](research/drafts/NOEMA-2026-007-georgia-cop31-early-warning-capabilities-2026-11-16.md) — NEA-ს მიერ აღწერილი დაკვირვების ქსელის გაფართოება, პროგნოზირების მოდერნიზაცია და meteo.gov.ge-ზე წვდომა; ეფექტიანობის მაჩვენებლები დამოუკიდებლად დადასტურებული არ არის.
- [NOEMA-2026-007 — საქართველოს გაფრთხილების უფლებამოსილებისა და შესაძლებლობების crosswalk](research/drafts/NOEMA-2026-007-georgia-warning-authority-crosswalk-2026-11-28.md) — NEA-სა და დეპარტამენტების ოფიციალური ფუნქციები, 278 სადგურის 2026-07-14 მდგომარეობით გამოცხადებული რაოდენობა, 298-ის წლის ბოლომდე მიზანი და მეწყრულ უბნებზე 28/22 ინფრასტრუქტურული მაჩვენებელი; სამიზნე მიღწეულ შედეგად არ ითვლება და გაფრთხილების ეფექტიანობა დაუდასტურებელია.

- [NOEMA-2026-001](research/drafts/2026-11-23-paleolithic-sign-systems.md) — პალეოლითური ნიშნები; მეთოდოლოგიური გადახედვა: [დამატება A](research/drafts/2026-11-23-methodological-reassessment.md).
- [NOEMA-2026-002](research/drafts/2026-11-23-signbase-coding-audit.md) — SignBase 2.0-ის ტექსტური კოდირების აუდიტი და საბაზისო heuristic-ის ტესტი.
- [NOEMA-2026-003](research/drafts/2026-11-23-noaa-globaltemp-trend-sensitivity.md) — NOAA GlobalTemp-ის ტენდენციის საწყისი წლის მგრძნობელობა და NASA GISTEMP/HadCRUT5-თან cross-dataset გამეორება.
- [NOEMA-2026-005 სამუშაო დრაფტი](research/drafts/NOEMA-2026-005-floating-summation-order.md) — სრული მეთოდოლოგია და ექსპერიმენტის ჟურნალი.
- [NOEMA-2026-005 წინასწარი მომხმარებლის ანგარიში](research/preprints/NOEMA-2026-005-floating-point-summation.md) — საიტზე გამოსაჩენი მოკლე ანგარიში; დამოუკიდებელი რეცენზია ჯერ არ დასრულებულა.
- [NOEMA-005 Run 59 — დამოუკიდებელი x86-64 KVM OpenMP გამეორება](research/drafts/NOEMA-2026-005-run59-independent-x86_64-kvm-replication-2026-11-28.md) — 48 method/worker cell, 960 timed run, 20 repetitions; full Neumaier state 20/20 ორივე synthetic layout-ში; timing აღწერითია და bare-metal შედეგს არ წარმოადგენს.
- Run 34-ის დამატებითი x86-64 real-thread შეჯამება: `data/noema-005/threaded-run-2026-11-27-summary.json` და Schema; 4 hosted artifact, 192 configuration, 576 measured run. Neumaier-state 192/192 სწორი, მაგრამ არცერთმა threaded configuration-მა serial baseline-ს wall-time-ით ვერ აჯობა.
- Run 36-ის დამატებითი x86-64 hosted artifact reproduction: `data/noema-005/threaded-run36-artifact-snapshot.json`, schema `data/noema-005/threaded-run36-artifact-snapshot.schema.json` და reproducer `scripts/reproduce_noema005_run36_threaded.py`. ოთხი PR-triggered artifact, 192 configuration და 576 measured run; Neumaier-state 192/192 სწორია, თუმცა free-threaded median speedup ორ batch-ს შორის 1.1459×-დან 0.9474×-მდე იცვლება. Raw thread IDs და დეტალური kernel/glibc build strings არ ინახება; snapshot-ში რჩება მხოლოდ coarse AWS/Azure runner-family; ფიზიკური მოწყობილობა არ შემოწმებულა.
- აუდიტის გამეორებადი სკრიპტი: `scripts/audit_signbase.py`; შედეგები: `data/audits/signbase-v2-audit-2026-11-23.json`.
- მოკლე მიმდევრობების ენტროპიის სიმულაცია: `scripts/short_sequence_bias_simulation.py`.
- NOEMA-003-ის NOAA ანალიზი: `scripts/analyze_noema003.py`; cross-dataset შედარება და HAC ლაგების 1–6 ტესტი: `scripts/compare_noema003_datasets.py`; მონაცემთა snapshot-ები, metadata და შედეგები: `data/noema-003/`.
- NOEMA-005-ის ექსპერიმენტი: `scripts/simulate_noema005_summation.py`; runtime/memory benchmark: `scripts/benchmark_noema005_summation.py`; სრული პროფილის workflow: `.github/workflows/noema005-full-benchmark.yml`; ტესტები: `tests/test_noema005_summation.py` და `tests/test_benchmark_noema005_summation.py`; numerical შედეგები: `data/noema-005/floating-summation-results.json`; benchmark protocol: `data/noema-005/benchmark-protocol.json`; სრული benchmark-ის შეჯამება: `data/noema-005/benchmark-full-profile-summary-2026-11-24.json`.
- NOEMA-007-ის WMO roadmap და anticipatory-action snapshots, aggregate-only action-readiness პროტოტიპი: `data/noema-007/wmo-roadmaps-2026-source-snapshot.json`, `data/noema-007/wmo-roadmaps-2026-derived-results.json`, `scripts/reproduce_noema007_wmo_roadmaps.py`, `data/noema-007/action-readiness-observation.schema.json`, `noema_core/action_readiness.py`; synthetic-only tests `tests/test_noema007_wmo_roadmaps.py` და `tests/test_noema007_action_readiness.py`. WMO-ს 35 validated roadmap-ის published aggregates-იდან 20/35 = 57.1429% შეიცავს მკაფიო budget allocation-ს; USD 1.38bn / 20 = დაახლოებით USD 69m თითო budgeted roadmap-ზე. ეს არ არის warning reach ან protection measure და underlying country-level data დამოუკიდებლად არ გადაგვიმუშავებია. UNDRR/WMO-ის 2026-11-11 განახლებაში 2025 წლის 154-დან 262-მდე active anticipatory-action frameworks-ის ზრდა (NOEMA arithmetic: 70.1299%), 146 activation, 9.6 მილიონი პირდაპირ მიღწეული ადამიანი და USD 119.9m pre-arranged financing არის source-reported aggregates; ეს არ ადასტურებს comprehension-ს, verified protective action-ს ან avoided loss-ს. Snapshot/script/test: `data/noema-007/anticipatory-action-2025-source-snapshot.json`, `scripts/reproduce_noema007_anticipatory_action.py`, `tests/test_noema007_anticipatory_action.py`.
- NOEMA-005-ის რეალური CPU-thread გაგრძელება: `scripts/benchmark_noema005_threaded_reduction.py`; ტესტები: `tests/test_benchmark_noema005_threaded_reduction.py`; GIL/free-threaded CI: `.github/workflows/noema005-threaded-benchmark.yml`; პროტოკოლი: `data/noema-005/threaded-benchmark-protocol.json`; ადგილობრივი GIL-control შეჯამება: `data/noema-005/threaded-benchmark-local-cpython-3.13.5-gil-summary.json`; სრული მეთოდოლოგიური დამატება: `research/drafts/NOEMA-2026-005-real-thread-benchmark-addendum.md`. შედეგების შეჯამებები: `data/noema-005/threaded-benchmark-gil-enabled-2026-11-25.json` და `data/noema-005/threaded-benchmark-free-threaded-2026-11-25.json`; preliminary გვერდი განახლებულია real-thread შედეგებით.
- NOEMA-005 experiment 002 (CPython 3.14.10/3.14.10t; hosted x86-64, ARM64 Ubuntu and ARM64 macOS): frozen sanitized aggregate `data/noema-005/experiment-002-summary.json`; schema `data/noema-005/experiment-002-summary.schema.json`; reproduction `scripts/reproduce_noema005_experiment_002.py`. Six runtime/runner cells, 384 configurations and 1,152 measured runs; full Neumaier state 288/288 correctly rounded, scalar Neumaier 252/288, worker-local `math.fsum` partials 252/288, naive scalar 0/288. No threaded configuration beat its matching serial baseline; result remains preliminary.
- NOEMA-005-ის 2026-11-26 real-thread repeat: `data/noema-005/threaded-rerun-2026-11-26.json`, `scripts/validate_noema005_threaded_rerun.py`, `tests/test_noema005_threaded_rerun.py` და `research/drafts/NOEMA-2026-005-threaded-rerun-audit-2026-11-26.md`. CPython 3.14.4-ის GIL-enabled/free-threaded run-ში Neumaier-state სიზუსტე იყო 48/48 ორივე რეჟიმში, მაგრამ median wall-time speedup — 0.7539× და 0.9519×; ეს არის ერთი hosted x86-64 VM-ის სინთეზური შედეგი და არა ზოგადი აჩქარების მტკიცებულება.
- NOEMA-005-ის OpenMP CPU/wall timing anomaly diagnostic: `scripts/noema005_openmp_timing_diagnostic.c`, `scripts/run_noema005_openmp_timing_diagnostic.py`, schema `data/noema-005/openmp-timing-diagnostic.schema.json`, tests `tests/test_noema005_openmp_timing_diagnostic.py`; per-thread CPU clocks, per-thread affinity, cgroup v2 cpuset/quota and process wall/CPU clocks are recorded in a privacy-minimal hosted-runner artifact. Frozen run 45954993085: 80 runs, 0 CPU/wall anomalies above 4.25, max ratio 4.008956678; raw compressed report and SHA-256 manifest are committed under data/noema-005. This is a diagnostic, not physical-hardware replication.
- NOEMA-005-ის native C/OpenMP accumulator comparison: `scripts/noema005_native_accumulator_benchmark.c`; runner `scripts/run_noema005_native_accumulator_benchmark.py`; report validator `scripts/validate_noema005_native_accumulator_report.py`; tests `tests/test_noema005_native_accumulator.py`; x86-64/ARM64 workflow `.github/workflows/noema005-native-accumulator.yml`; draft `research/drafts/NOEMA-2026-005-native-accumulator-2026-11-26.md`. Exact-head x86-64 and ARM64 CI reports are stored as workflow artifacts; the sub-experiment remains draft.
- NOEMA-005-ის დამოუკიდებელი MPFR 4.2.1 cross-check (hosted Ubuntu package): `tests/noema005_mpfr_rounding_harness.c`; ტესტი `tests/test_noema005_mpfr_rounding.py`; signed-range regression `tests/test_noema005_exact_rounding.py`; x86-64/ARM64 workflow `.github/workflows/noema005-native-accumulator.yml`; მეთოდოლოგია `research/drafts/NOEMA-2026-005-mpfr-crosscheck-2026-11-26.md`. 467 synthetic signed inputs თითოეულ hosted architecture-ზე მოწმდება MPFR_RNDN-ის წინააღმდეგ; შედეგი რჩება preliminary და არ წარმოადგენს physical-hardware replication-ს ან formal proof-ს.
- NOEMA-005-ის fixed-width exact accumulator overflow guard: `scripts/noema005_native_accumulator_benchmark.c`; native boundary harness `tests/noema005_accumulator_overflow_harness.c`; Python test `tests/test_noema005_accumulator_overflow.py`; მეთოდოლოგიური დრაფტი `research/drafts/NOEMA-2026-005-checked-overflow-2026-11-26.md`. PR #58 merged; exact-head quality, native x86-64/ARM64 and GIL/free-threaded CI passed. კვლევა preliminary რჩება დამოუკიდებელი numerical-method review-ის, representative workloads-ისა და physical-hardware replication-ის მოლოდინში.
- NOEMA-005-ის ARM64 replication: workflow `.github/workflows/noema005-arm64-replication.yml`; პროტოკოლი `research/drafts/NOEMA-2026-005-arm64-replication-protocol.md`; პირველი batch-ის შეჯამება `data/noema-005/arm64-threaded-benchmark-summary-2026-11-26.json`; სამი batch-ის განმეორების, report/archive hash-ებისა და run metadata-ს ფაილი `data/noema-005/arm64-repeat-validation-2026-11-26.json`; validator `scripts/validate_noema005_arm64_report.py`; ტესტები `tests/test_validate_noema005_arm64_report.py`, `tests/test_noema005_arm64_summary.py` და `tests/test_noema005_arm64_repeat_validation.py`. სამ ARM64 batch-ში Neumaier-state სიზუსტე 576/576 იყო; timing/CPU-wall დიაგნოსტიკა run-sensitive დარჩა. კვლევის სტატუსი რჩება preliminary. ARM64 benchmark workflow is path-filtered: a separate PR that changes only documentation/catalog files does not trigger the ARM64 matrix. In an existing PR that already changes benchmark/protocol paths, a later PR synchronization can still rerun it because pull_request path filtering evaluates the PR's full changed-file set.
- [NOEMA-2026-010 Run 51 — local OpenMP compensated reduction](research/preprints/NOEMA-2026-010-run51-local-openmp-compensated-reduction.md) — one KVM-virtualized x86-64 host with a four-CPU cgroup quota; full Neumaier state was correct on both adversarial layouts, but this is not bare-metal or independent second-device replication.
- `scripts/verify_noema005_run51_local_openmp.py` recomputes wall/CPU medians, speedup and effective input-scan rate from pinned raw samples and rejects tampered derived fields.
- NOEMA-005 ARM64 Run 33 frozen artifact verification: `data/noema-005/arm64-run33-artifact-verification-2026-11-28.json`, closed schema, offline verifier and regression tests; hosted ZIP/raw-report hashes and aggregates were rechecked. No new benchmark or physical-device replication is claimed.

## Workflow და ეტაპების ორკესტრაცია

`noema_core/workflows.py` ინახავს workflow run-ებსა და step-ებს იმავე SQLite ბაზაში. თითოეულ workflow-ს აქვს იდempotency key, DAG ციკლების/არარსებული დამოკიდებულებების ვალიდაცია, მხოლოდ მზადყოფნაში მყოფი ნაბიჯების dispatch და ჩავარდნილი prerequisite-ის ქვედა ნაბიჯების `blocked` მდგომარეობაში გადაყვანა. ყველა task type-ს უნდა ჰქონდეს trusted `HandlerRegistry`-ში რეგისტრირებული handler. `IntervalScheduler` ქმნის განმეორებად workflow გაშვებებს ინტერვალის მიხედვით, ინახავს თითოეული დაგეგმილი fire-ის სტატუსს და იცავს დუბლირებული გაშვებისგან. გამოტოვებული გაშვებისთვის არსებობს `catch_up_once` და `skip` პოლიტიკა. `WorkerSupervisor`-ის `scheduler` პარამეტრი ყოველ ციკლზე ამოწმებს due schedule-ებს, ქმნის workflow-ს, ასრულებს job-ებს და ავტომატურად აახლებს DAG-ს. ეს არის ინტერვალური scheduler; cron/calendar expression-ები და OS service deployment ჯერ არ არის დამატებული.

## სერვისის გაშვება

NOEMA-ს ერთჰოსტიანი runtime ირთვება ბრძანებით `python -m noema_core.service`. `--check` ამოწმებს mission policy-ს, SQLite/audit მთლიანობასა და შიდა self-check განრიგს. სერვისი ჩაშენებულად ასრულებს მხოლოდ მისიის, queue-ისა და runtime გარემოს ლოკალურ თვითშემოწმებას; გარე ინფორმაციის connector-ები ჯერ არ არის ჩართული. Linux `systemd`-ის ინსტალაციის ინსტრუქცია და უსაფრთხოების პარამეტრები აღწერილია [SERVICE_DEPLOYMENT.md](docs/SERVICE_DEPLOYMENT.md); unit ფაილი: `deploy/systemd/noema.service`.

## ტექნიკური სამუშაოების მართვა

NOEMA-ს შიდა სამუშაოების მართვის პირველი ბირთვი ინახავს დავალებებს მომხმარებლის ლოკალურ `~/.noema/noema-jobs.sqlite3` ბაზაში (ან `NOEMA_JOBS_DB` გარემოს ცვლადით მითითებულ მისამართზე). მას აქვს idempotency key, worker lease და ვადის გასვლის შემდეგ აღდგენა, შეზღუდული retry, შედეგის hash და SHA-256-ით დაკავშირებული audit events. Queue არ ასრულებს თვითნებურ კოდს; სამუშაოს შესრულება მომავალ ეტაპზე მხოლოდ წინასწარ რეგისტრირებულ handler-ებს გადაეცემა. CLI: `python -m noema_core.jobs_cli --help`.

Off-host backup manifest metadata-ს შემოწმება: `python scripts/validate_noema_backup_manifest.py /path/to/manifest.json` (მხოლოდ schema/format validation; არა signature, encryption ან provider verification). 

დავალებების რიგისა და worker execution-ის დეტალები აღწერილია [ავტონომიური მართვის არქიტექტურაში](docs/AUTONOMY_ARCHITECTURE.md).

ლოკალური backup/restore smoke drill: `python -m noema_core.jobs_cli --db ~/.noema/noema-jobs.sqlite3 restore-drill`. ეს ამოწმებს მხოლოდ იმავე ჰოსტზე snapshot/restore გზას და არ ამტკიცებს off-host disaster-recovery მზადყოფნას.

## ძირითადი მისია და ავტონომია

NOEMA-ის დამფუძნებელი მიზანი, ინოვაციების ციკლი, კანონიერად ხელმისაწვდომი ინფორმაციის გამოყენების პრინციპები და ავტონომიური მოქმედებების საზღვრები აღწერილია [ძირითადი მისიის წესდებაში](docs/CORE_MISSION.md). მისიის კონფიგურაცია და მისი შემოწმებადი პოლიტიკა განთავსებულია `noema_core/` პაკეტში. უცნობი წყაროები და მოქმედებები უსაფრთხოების მიზნით იბლოკება; საჯარო წვდომა ავტომატურად არ ანიჭებს ხელახალი გამოყენების უფლებას.

## პროექტის მდგომარეობა

იხილე [მიმდინარე სტატუსი და დადასტურებული შემოწმებები](docs/PROJECT_STATUS.md).

## კვლევის სტანდარტები

- [კვლევითი და სარედაქციო სტანდარტი](docs/RESEARCH_STANDARD.md)
- [NOEMA-002 ბრმა კოდირების პროტოკოლი](research/protocols/NOEMA-002-blind-coding-protocol.md)

## კვლევის სტატუსები

- `draft` — სამუშაო ვერსია.
- `review` — წყაროებისა და არგუმენტების გადამოწმება.
- `preliminary` — საჯარო წინასწარი შედეგი; არა დამოუკიდებლად რეცენზირებული.
- `published` — სრული გამოქვეყნების საკონტროლო სიის გავლილი მასალა.

## გამოქვეყნების უსაფრთხო წესი

GitHub Pages-ის არტეფაქტში შედის `index.html`, `assets/`, `data/research.json`, `data/research.schema.json` და სტატუსის მიხედვით ნებადართული კვლევითი გვერდები. `research/drafts/` არასოდეს კოპირდება საჯარო არტეფაქტში. `research/preprints/` ქვეყნდება მხოლოდ მკაფიო `preliminary` სტატუსითა და რეცენზიის/შეზღუდვების გაფრთხილებით; `research/published/` განკუთვნილია მხოლოდ სრული სარედაქციო საკონტროლო სიის გავლილი კვლევებისთვის.

## ლოკალური გაშვება

გაუშვი `python -m pip install -r requirements-site.txt`, შემდეგ `python scripts/build_site.py --output _site` და `python -m http.server 8000 --directory _site`. ბრაუზერში გახსენი `http://localhost:8000`.

## გამოქვეყნება

პროექტი მომზადებულია GitHub Pages-ზე განსათავსებლად. ერთჯერადი პარამეტრი და პირველი გაშვების ნაბიჯები აღწერილია [DEPLOYMENT.md](docs/DEPLOYMENT.md). რეალური deployment მხოლოდ წარმატებული Actions გაშვების შემდეგ ჩაითვლება დასრულებულად.

## მონაცემთა ბაზა და საჯარო კატალოგი

საიტის მიმდინარე საჯარო მონაცემთა წყარო არის Git-ით ვერსიაკონტროლირებადი `data/research.json`, რომელსაც ამოწმებს `data/research.schema.json` და Python ვალიდატორი. Pages build ქმნის მკაფიო სტატუსის მქონე სტატიებსა და JSON კატალოგს. ეს მიდგომა სწრაფი, გამჭვირვალე და მარტივად აღსადგენია, თუმცა არ არის ტრანზაქციული/ცოცხალი მონაცემთა ბაზა. დინამიკური მომხმარებლის ანგარიშების, კომენტარების, ძიების და audit log-ისთვის საჭიროა NOEMA-ს ცალკე Supabase პროექტი; სხვა პროექტის ბაზა არ უნდა იქნეს გამოყენებული.

## NOEMA-005 native OpenMP experiment

A reproducible C/OpenMP benchmark for compensated reduction, exact synthetic references, wall/process-CPU timing and provenance is available in [`scripts/noema005_openmp_benchmark.c`](scripts/noema005_openmp_benchmark.c). The hosted 20-case result summary, full raw timing report and strict validator are `data/noema-005/native-openmp-ci-summary-2026-11-26.json`, `data/noema-005/native-openmp-raw-report-2026-11-26.json`, `scripts/validate_noema005_openmp_report.py` and `tests/test_validate_noema005_openmp_report.py`. The earlier local report is retained but invalidated because it contains only 10 of 20 expected cases. Methodology and limitations are documented in [`research/drafts/NOEMA-2026-005-openmp-native-addendum.md`](research/drafts/NOEMA-2026-005-openmp-native-addendum.md).


## NOEMA-005 — two-run real-thread comparison (2026-11-26)

Two raw workflow reports from run `45867519546` are preserved as gzip+base64 files under `data/noema-005/raw/`. `scripts/reproduce_noema005_threaded_reruns.py --check` verifies raw report hashes and recomputes the aggregate comparison against run `45850716742`. The free-threaded Neumaier-state median crossed 1.0 only in the second run (0.9519× → 1.0181×); this is run-to-run sensitivity, not a robust speedup claim. The study remains preliminary.

- [AquaSignal — NFA 2026 drinking-water facility control event](research/drafts/NOEMA-2026-006-nfa-2026-drinking-water-facility-control-event-2026-11-27.md) — Zugdidi-ში 2026-08-12-ის ოფიციალური ინსპექტირების metadata; ლაბორატორიული შედეგები/ნიმუშების მნიშვნელი არ გამოქვეყნებულა და ბიზნესის იდენტიფიკატორები გამოტოვებულია.
- [AquaSignal — NFA 2025 სასმელი წყლის მონიტორინგის დარღვევების ფაილის წვდომის კვალი](research/drafts/NOEMA-2026-006-nfa-2025-monitoring-violations-access-lead-2026-11-27.md) — ოფიციალური XLSX ბმული დაფიქსირებულია metadata-only რეჟიმში; ფაილის შიგთავსი, წყლის ცალკე მნიშვნელი და reuse პირობები ჯერ დაუდასტურებელია.
- [AquaSignal — NFA 2026 drinking-water sampling plan](research/drafts/NOEMA-2026-006-nfa-2026-drinking-water-sampling-plan-2026-11-27.md) — 750 დაგეგმილი სინჯი (550 საბაზო + დაახლოებით 200 დამატებითი დაფასოებული წყლისთვის); ეს არ არის ფაქტობრივი აღებული/გამოკვლეული ნიმუშების რაოდენობა ან შედეგი.
- AquaSignal historical groundwater baseline: ENI SEIS/EEA C11, NEA data for 2016–2017 — 34/45 sites, twice-yearly sampling, 33/34 averages above 10 mg NO3/L and all below 50 mg NO3/L; western sites below 1 mg NO3/L. Historical aggregated context only, not current 2026 results.
- Georgia Decree №58/2014: nitrate 50 mg/L as NO3- and nitrite 0.2 mg/L as NO2-; WHO 2026 nitrite guidance 3 mg/L is not a Georgian compliance threshold.
- [AquaSignal — Georgian drinking-water operational controls](research/drafts/NOEMA-2026-006-georgian-drinking-water-operational-controls-2026-11-28.md) — Decree №58/2014 sampling points, population/source-based minimum frequencies, supplier duties, emergency/repeat-sampling triggers and accredited-lab requirement; legal transition review pending; no sample results.
- [AquaSignal — NEA 2021–2025 groundwater monitoring report and nitrate-methodology access lead](research/drafts/NOEMA-2026-006-nea-2021-2025-groundwater-report-access-lead-2026-11-28.md) — official announcement 2026-11-26; public RAR link recorded metadata-only; archive not retrieved/hashed/inspected; 2027-09-01 statutory milestone recorded separately; no sample-level results or thresholds asserted. WHO 2026 comparator (50 mg/L nitrate ion, 3 mg/L nitrite ion, combined ratio <=1) is recorded separately as drinking-water guidance, not Georgian law or an automatic raw-groundwater threshold.
- [AquaSignal — Decree №447 Annex transcription audit](research/drafts/NOEMA-2026-006-decree447-annex-transcription-audit-2026-11-28.md) — primary Matsne main text is separated from Legali.ge's secondary Annex 2 transcription; groundwater frequency and nitrate/low-flow method rows remain unverified until the official DOCX is retrieved and hashed.


## NOEMA Run 40 — new work in review (2026-11-28)

- [AquaSignal PR #223](https://github.com/maisuradzee/bibmom/pull/223): Georgia Decree №447/2026 monitoring framework and explicit NO3/NO3-N unit conversion; exact-head CI passed, Draft pending independent water-chemistry/legal review.
- [INFRA-001 PR #224](https://github.com/maisuradzee/bibmom/pull/224): local SQLite high-water compare-and-advance reference model; exact-head CI passed, Draft pending independent security review.
- [NOEMA-007 PR #225](https://github.com/maisuradzee/bibmom/pull/225): Georgia Decree №440/2026 preliminary flood-risk framework and future statutory milestones; exact-head CI passed, Draft pending independent disaster-risk/legal review.
- Research PRs #223–225 remain Draft and unmerged. The separate status/portfolio PR #226 merged as Main SHA `639ad4485dbf7fc73e523245844cd4bdc663849b`; Main Quality CI and Pages deployment succeeded. See [PROJECT_STATUS.md](docs/PROJECT_STATUS.md) for exact run IDs. No research implementation from #223–225 is on Main.


## AquaSignal — current WHO drinking-water guidance (17 June 2026)

The WHO's fourth edition incorporating the third addendum is the current international comparator. Its chemical fact sheet retains nitrate at 50 mg/L as nitrate ion, nitrite at 3 mg/L as nitrite ion, the combined nitrate/nitrite ratio requirement (sum of concentration-to-guideline ratios no greater than 1), and the conversion factor 1 mg/L as nitrate ion = 0.226 mg/L as nitrate-nitrogen. These WHO values are not Georgian legal limits; Government Decree №58/2014's nitrite requirement is recorded separately. A combined ratio requires paired measurements from the same sample and matrix; no such calculation is made without paired data.

- [WHO 2026 Guidelines](https://www.who.int/publications/i/item/9789240121225)
- [WHO 2026 chemical fact sheets PDF](https://cdn.who.int/media/docs/default-source/wash-documents/water-safety-and-quality/dwq-guidelines-4/gdwq_4ed_with_third-addenda_chemical-fact-sheets.pdf?sfvrsn=77d972e1_5)


## AquaSignal — Georgia water-monitoring framework and nitrate unit crosswalk (2026-11-28)

- Government Decree №447/2026 establishes a risk-based environmental surface-water and groundwater monitoring framework; its annex DOCX remains uninspected, and this is not potable-water compliance evidence.
- The EEA C11 source reports different nitrate bases: rivers/lakes in mg NO3-N/L and groundwater in mg NO3/L. `noema_core/water_chemistry.py` preserves the matrix and original basis while applying the WHO-published rounded 0.226 conversion factor; it does not classify water or apply thresholds.
- [WHO 2026 scope audit](research/drafts/NOEMA-2026-006-who-2026-guidance-scope-audit-2026-11-28.md) separates the consolidated-edition publication date (17 June 2026) from the nitrate/nitrite fact sheet's stated assessment date (2016). The 2026 summary does not identify a new nitrate/nitrite reassessment.
- A combined WHO nitrate/nitrite ratio is not calculated without paired same-sample, same-time, same-matrix measurements and compatible ion reporting bases. WHO guidance remains distinct from Georgian Decree №58/2014.

- [AquaSignal — NEA 2021–2025 groundwater report procurement access lead](research/drafts/NOEMA-2026-006-nea-procurement-access-lead-2026-11-27.md) — official 26.11.2026 report-prepared announcement plus contract T-100801; final PDF/CD, acceptance status, archive checksum and reuse terms remain unverified.


## NOEMA-007 — Georgia multi-hazard basin-plan chronology (2025–2026)

The National Environmental Agency's notices describe distinct stages: four plans discussed as prepared in October 2025; presentation of risk-assessment validation process/results for seven basins in April 2026; and consultation on preparing plans for seven named basins in November 2026. These records do not establish formal approval, publication or implementation of all seven plans. The chronology and its evidence boundaries are recorded in [the Run 44 research note](research/drafts/NOEMA-2026-007-georgia-basin-program-chronology-2026-11-28.md) and [structured source record](data/noema-007/georgia-seven-basin-chronology-2026-11-28.json).


**Run 44 implementation:** [PR #247](https://github.com/maisuradzee/bibmom/pull/247) merged as `218021f38ed8bf3732b449fcdfea2cbbb821e96a`. Main Quality CI and GitHub Pages deployment succeeded on this exact commit.


## NOEMA Run 52 — derived-metric verification and groundwater readiness (2026-11-28)

- [PR #273](https://github.com/maisuradzee/bibmom/pull/273) strengthened the NOEMA-005 Run 51 verifier: speedup and effective input-scan GiB/s are recomputed from pinned raw timing samples rather than trusted from raw summary fields. Corrupted derived values and malformed/nonpositive timing samples are rejected.
- [PR #275](https://github.com/maisuradzee/bibmom/pull/275) adds NOEMA-2026-011 and a synthetic-only AquaSignal groundwater quantitative-readiness gate based on Decree №447 Article 7(1)-(2). The gate never assigns a good/poor status.
- Legali.ge Annex 2 rows are secondary transcription only. The official Matsne DOCX remains not retrieved and unhashed; no Annex-derived schedule is encoded in production.
- The four-stream portfolio remains unchanged. No new NOEMA-005 physical-device run, authorized Georgian warning-event dataset, groundwater water-balance record, or production disaster-recovery drill was obtained in this cycle.


## NOEMA Run 54 — nitrate evidence provenance and high-water write-failure atomicity (2026-11-28)

- [PR #283](https://github.com/maisuradzee/bibmom/pull/283) adds preliminary study **NOEMA-2026-013** on the 2026 New Zealand nitrate/preterm-birth cohort and separates WHO guidance, Georgia Decree №58/2014, the Danish 6 mg/L expert recommendation, peer-reviewed observational evidence and advocacy signals.
- The new benchmark guard compares only matching drinking-water matrices and nitrate bases; it rejects NO3-N/NO3- mismatch and never returns compliance or potability decisions.
- [PR #282](https://github.com/maisuradzee/bibmom/pull/282) adds a synthetic high-water write-abort test: SQLite rollback preserves the prior generation and exact retry succeeds. This is local transaction evidence only, not remote anti-rollback or power-loss proof.
- The Danish report's corrected 2026-01-07 version explicitly fixes NO3-/NO3-N unit confusion and says only one study was suitable for benchmark-dose modelling. The New Zealand cohort is observational and was not independently reproduced by NOEMA.
- NOEMA-005 and NOEMA-007 had no new physical-device or authorised operational dataset respectively; their existing checks were exercised by PR CI.
- Four active streams remain; no fifth stream added. Catalogue: 9 Preliminary / 0 Published.
- Final Main: `cb5f3a507ea96b345c1fce98981149d356b9dabc`. PR #283 exact-head CI passed **856 tests, 1 skipped**. Post-merge Main CI and Pages deployment are not yet independently verified; Pages is not described as updated.
- The 2027 state water-monitoring plan submission-to-Minister deadline is **2026-12-01**. It is not yet due on 2026-11-28; submission and approval remain unverified, and no breach is inferred.

See [Run 54 audit](docs/run-audits/2026-11-28-run-54.md) and [PROJECT_STATUS.md](docs/PROJECT_STATUS.md).

## NOEMA Run 53 — nitrate-zone evidence crosswalk and frozen ARM64 re-audit (2026-11-28)

- [PR #277](https://github.com/maisuradzee/bibmom/pull/277) adds preliminary study **NOEMA-2026-012**. It separates NEAP-4 2024 groundwater-nitrate activity 5.1.8 (reported 100% complete) from the 2026 statutory task in Law No.1766-Vმს-XIმპ, Article 37(2)(b.e), due 2027-09-01. The available sources do not establish that the old programme deliverable and current statutory task are identical; no contradiction or non-compliance is inferred.
- The NEA's 2026-11-26 announcement confirms that the 2021-2025 groundwater report and nitrate field methodology were prepared. Official procurement contract T-100801 (signed 2026-10-09) specifies an interactive-TOC PDF, printed copies and an acceptance act; the 20-calendar-day delivery date was 2026-10-29, but delivery/acceptance evidence was not verified. The RAR bytes remain unretrieved and unhashed.
- AquaSignal's metadata-only evidence gate never determines legal compliance. The new record remains **Preliminary**.
- [PR #278](https://github.com/maisuradzee/bibmom/pull/278) records a second, independently implemented check of the same four hosted ARM64 artifacts already reproduced in Run 45. It confirms no drift (192 cases / 576 runs) but adds no new benchmark data; all median speedups remain below 1.0.
- [PR #279](https://github.com/maisuradzee/bibmom/pull/279) marks Run 53 as a repeat frozen-artifact audit in the portfolio.
- NOEMA-007 received no new authorized Georgian warning-event/after-action dataset; INFRA-001 remains same-host only, with no external high-water authority or clean-host restore.
- Final Main: `c0a6c5a6d46dcaf1ffa22687309f6317256e4fa6`. Main Quality CI passed **839 tests, 1 skipped**; Pages build and deployment succeeded. The catalogue contains 8 Preliminary and 0 Published studies.



## Post-PR400 verification — 2026-11-29

After the Run81 status synchronization PR #400 merged, the verified Main snapshot was `02df8dc6a6f0bbcbcdf8f606b3dbed5254b10158`. Main Quality CI [#46234628448](https://github.com/maisuradzee/bibmom/actions/runs/46234628448) and GitHub Pages build/deploy [#46234628476](https://github.com/maisuradzee/bibmom/actions/runs/46234628476) both succeeded. The current open-PR count at that verification point was 39 (the earlier Run81 audit snapshot recorded 40 while PR #400 was still open). Main remains unprotected according to the branch API, repository rulesets remain empty, PR #358 is still Draft on an old base, and Issue #362 remains open. This verification did not change protection settings or close/rebase stale PRs.


### NOEMA-005 Run101 addendum — hosted ARM64 cross-run reproducibility

Three frozen Run52/Run58/Run89 summaries aggregate to 2,304 measured runs. Neumaier state merging matched the exact reference in 576/576; all overall run-level median speedups remained below 1.0. Free-threaded CPU-time accumulation was observed, but no robust wall-time gain is established. This is a frozen-summary analysis, not a new benchmark run.

[NOEMA-2026-067](research/preprints/NOEMA-2026-067-noema005-arm64-cross-run-reproducibility-2026-11-30.md) · [reproducer](scripts/reproduce_noema005_arm64_cross_run.py)

