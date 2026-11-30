## Run137 — portfolio identity correction (2026-11-30)

Main base at start of this branch: `414ab87685b555fbeca167a6666126ed66469451` (post PR #595).

The active research portfolio remains five streams. To prevent cross-registry ambiguity, AquaSignal's portfolio ID changed from `NOEMA-2026-006` to `NOEMA-2026-094` because catalogue ID 006 is already the separate WRP 2025 study. The global HCF WASH portfolio ID changed from `NOEMA-2026-009` to `NOEMA-2026-095` because catalogue ID 009 is already the Georgia nitrate-risk study. The existing Georgia HCF WASH note remains child study `NOEMA-2026-079`.

Dedicated Preliminary records/notes 094 and 095 were added; catalogue count is 83 Preliminary, 0 Published. No new stream was created and no result was promoted to Published.

AquaSignal: Decree No.447 annual-plan deadline is 2026-12-01; 2027 plan submission, approval and publication are not verified as of 2026-11-30. Decree No.424's new-well registry excludes legacy wells and household wells on homestead plots. NEA's 2021–2025 report/methodology RAR was not retrieved.

Global WASH: JMP 2026 Table 1 p.4 supports 54 countries representing 40% of the global population for environmental-cleaning source data. UNICEF reports two SDG regions with regional estimates; Table 1's regional rows show country-level data in seven of eight regions. These are different coverage measures; 40% is source-data representation, distinct from 40% basic-sanitation service coverage. Georgia 2025 Annex 3 figures are in child study 079. The official country XLSX remains unretrieved.

This correction is proposed in PR #596 (open, not merged); the initial Quality CI failed because historical tests still asserted old IDs; those assertions are now updated, but the latest head has no new workflow run yet. The reopened Quality CI run 46507900731 was cancelled by GitHub and the rerun endpoint refused it as non-retryable; a fresh run on the latest head is still required. Do not merge until exact-head CI passes. Historical Run136 IDs remain unchanged in the historical audit.

Historical Run135 baseline: PR #588 merged at Main `7cb7ef330222c7f03fc9eb6deacda2bde3f2f147`; exact-head Quality CI `46491196521` passed before Run136's PR #589/#591 merges.

## Run136 — final status (2026-11-30)

- **NOEMA-005:** [PR #591](https://github.com/maisuradzee/bibmom/pull/591) merged at Main `bbf33623a5dab53a80dffd35ece30b2145cddd46` from exact head `fffc4c21260fc4f2a4b7714b3bac9d449450bb32`. Quality CI, native x86_64/AArch64 benchmark and WRP reproduction all succeeded on that exact head. Hosted native result: exact superaccumulator 40/40 and Neumaier state 40/40 per architecture; pairwise/naive 0/40; long double 20/40 x86_64 and 40/40 AArch64. Four-worker exact speedup 2.291×/3.057× versus matching serial exact, but absolute runtime remained slower than serial Neumaier. Two synthetic layouts, five repetitions and four reported CPUs do not justify general performance claims; eight workers were oversubscribed. No independent physical-host replication or independent review is claimed. Keep Preliminary.
- **NOEMA-009:** [PR #589](https://github.com/maisuradzee/bibmom/pull/589) merged at `143f7f9c5e03485b5173dc0bb93752ac42564886`. Official UNICEF Data page coverage metadata is frozen by service. The unsupported environmental-cleaning `54/40%` source-coverage notation was withdrawn: 54 countries and 2 SDG regions are reported, but no represented-population percentage. The 40% value is basic sanitation facility-service coverage. XLSX remains unretrieved; no workbook-derived result or Georgia row is claimed. Keep Preliminary.
- **AquaSignal / NOEMA-2026-006:** active, Preliminary. The 2026-12-01 annual monitoring-plan submission milestone is tracked separately from ministerial approval, public release, implementation and data access. Current submission status remains unverified; no non-submission inference is made. The NEA groundwater RAR remains uninspected.
- **NOEMA-007:** active, Preliminary. The next gate is an official machine-readable UNDRR Appendix C country mapping with verified ISO3 keys, reference period and country-set fingerprint. Georgia's absence from a 35-country WMO sample does not prove a national roadmap is absent.
- **INFRA-001:** active, engineering. Owner/admin action is still required to read current Main protection/rulesets, enable PR-only protection and require exact Quality CI. PR #429/#358/#558 remain held pending reconciliation and independent restore/methodology review; no destructive or force-push action was attempted.
- **Portfolio:** five active streams; catalogue 81 Preliminary / 0 Published. No new stream and no Published study.
- **Deployment:** exact-head PR CI succeeded before merge, but a post-merge Pages deployment was not verified. Pages is not declared current without a successful deploy job.

### QULUP — separate engineering status

- **Baseline:** user-designated K1 HTML SHA-256 `6a32833892c25cc785e8d290dda751903b451a68cb80da3444beeebeb1d9d419`; not copied into the public repository.
- **Frontend:** static K1 audit 12/12 inline JS syntax checks, 416 unique IDs, 72/72 label targets, 8/8 images with alt attributes. PR #8 adds a partner-task submission CTA through the existing business-campaign submission flow; its 8 unit tests passed, but it remains Draft and undeployed.
- **Supabase:** only QULUP CoolANProject (`qnqncedovahezxfnlueh`) was read. ACTIVE_HEALTHY; 56/56 public tables RLS-enabled; 13 migrations; 0 Edge Functions. No writes or migrations.
- **Telemetry:** 2,498 Edge API events in the measured 24-hour window: 2,444 HTTP 200, 2 HTTP 201, 7 HTTP 204, 42 HTTP 304, 3 HTTP 409 and 0 HTTP 5xx. All 409s were POSTs to `qulup_business_campaign_events`; cause remains unproven.
- **P2:** K1 review UI allows moderator, while server review RPC requires superadmin/admin_users membership; moderator_users currently has zero rows. Advisor findings: 35 authenticated SECURITY DEFINER warnings, 54 multiple-permissive-policy warnings, 58 unused indexes, 3 RLS/no-policy INFO and leaked-password protection WARN. Review individually; no bulk change.
- **P1:** K1 not deployed/integrated; production uptime, Netlify deployment SHA and production smoke-test remain unknown. External site probe failed DNS resolution in this runtime.
- **Open work:** QULUP PR #7 (audit) and PR #8 (K1 task CTA) remain Draft; authenticated staging/browser acceptance and authorized Netlify deployment evidence are still required.

## Run134 — final status (2026-11-30)

- NOEMA-005: added a structurally separate bit-field decoder for the exact 2^-1074 integer lattice. Run134 passed 16,376 selected singleton cases across all 2,047 finite exponent fields; 500 seeded Fraction-reference arrays / 4,375 values; 2,000 sequential partition/merge simulations; 24 cancellation permutations; four ties-to-even fixtures; and the subnormal-to-normal boundary. Zero bitwise/state mismatches. This is a managed CPython 3.13.5 x86-64 correctness cross-check, not actual CPU-thread execution, a C/OpenMP kernel, MPFR verification, performance measurement or bare-metal replication. Research ID NOEMA-2026-134 remains in research/drafts, not the catalogue.
- INFRA-001: current Main is 0b88c62730f2be7c8aca7119368fd82f36e1c916. Branch metadata reports protected=false; repository rulesets endpoint is empty; classic protection details returned HTTP 403 to this integration. PR #429 is 14 ahead / 1,559 behind (diverged, mergeable=false); #358 is 6 / 1,780 (diverged, mergeable=true but stale); #558 is 31 / 357 (diverged, mergeable=false). Issue #362 remains open. No rebase, merge, restore or protection change.
- QULUP: latest user-designated K1 HTML was statically audited (416 unique IDs; 12/12 inline scripts pass Node syntax check). It is not present in current QULUP Main. Visual card structure is shared for partner/admin tasks and regular/business challenges, but partner-task CTA remains an external link rather than the standard submission flow. Moderator client/server guards differ; active-campaign expiry filtering is a preventative gap (0 active expired rows at the live snapshot). See [QULUP PR #7](https://github.com/maisuradzee/qulani-/pull/7). CoolANProject was read-only; no production writes or deployment.
- AquaSignal: 1 December 2026 annual plan deadline is still upcoming at this 30 November snapshot; submission, approval and implementation remain unverified. NEA RAR bytes remain unavailable.
- NOEMA-007: Run132's official WMO 35-country reconciliation remains 35/35; Georgia's absence from the sample is not evidence of roadmap absence.
- NOEMA-009: UNICEF/WHO JMP HCF workbook metadata/licence remain recorded; workbook bytes, SHA-256, sheet/row inventory and Georgia row remain unverified.
- Portfolio: five active streams; catalogue 81 Preliminary / 0 Published. No new stream and no Published study.
- Current Main Quality CI (run 46478124156), Pages deployment (46478124098) and WRP reproduction (46478124088) succeeded at pre-Run134 Main SHA. PR #587 exact pre-status-sync head e590b401b909972db4b036abe5836d6ec1e463c5 passed Quality CI (46489430284), native x86-64/ARM64 replication (46489430592) and WRP reproduction (46489430581). Native tests validated 50 cases per architecture, MPFR 4.2.1 and actual OpenMP static/cyclic teams 1/2/4/8. The raw timing/RSS artifacts were not extracted; the native workflow tested the existing C/OpenMP accumulator, not the new Python bit decoder. A post-merge Pages deploy is still required before Main can be called current.
- Run audit: docs/run-audits/2026-11-30-run-134.md. Research PR: https://github.com/maisuradzee/bibmom/pull/587.

---



## Run133 — final status (2026-11-30)

- NOEMA-009 now records the official UNICEF Data JMP healthcare-facility country workbook (2000–2025, XLSX, 2026-08-18) and its dataset-specific CC BY 3.0 IGO notice. The workbook payload was not retrieved; no SHA-256, sheet inventory, Georgia row or workbook-derived reproduction is claimed. Official 2025 global HCF WASH report-page estimates are preserved with separate service denominators.
- AquaSignal: NEA's 2026-11-26 groundwater-report announcement and RAR link remain verified at page level; the RAR payload remains inaccessible to this runtime. The 2027 plan submission deadline is still upcoming on 2026-11-30; submission, approval, publication and implementation remain unverified.
- NOEMA-007: Run132's 35/35 WMO roadmap country-list reconciliation remains unchanged; Georgia's absence from that sample is not evidence of roadmap absence.
- NOEMA-005: Run130 hosted x86-64/ARM64 correctness remains the latest result; physical-host and alternate-runtime replication remain outstanding.
- INFRA-001: current Main reports protected=false and zero repository rulesets; owner/admin action remains required.
- QULUP Run12 read-only audit and copy-only V90 parity verification are documented separately in [QULUP PR #5](https://github.com/maisuradzee/qulani-/pull/5). No QULUP production deployment or Supabase write occurred.

Five research streams remain active; catalogue remains 81 Preliminary / 0 Published. No new stream or Published study was added.


---

## Run132 — final status (2026-11-30)

### NOEMA-007 — official WMO country-list reconciliation

The official WMO 2026-10-29 EW4All roadmap article's Footnote 2 was re-read. The frozen source snapshot's 35 named countries match the official list exactly after Unicode NFKC, case-folding and separator normalization: 35/35 matched, zero missing, zero extra. Georgia is not among these 35; that is a sample boundary, not evidence that Georgia lacks a roadmap.

The source metadata now records the locator, method and verification date. The closed Draft 2020-12 schema and Decimal reproducer validate the reconciliation record. The 20/35 clear-budget share (57.1429%), 15 roadmaps outside that subset and USD 69m mean across the 20 clear-budget roadmaps remain unchanged. The 15 are not zero-budget cases; the mean is not a representative cost benchmark or a Georgian estimate. Underlying country roadmap documents and row-level budget data were not retrieved.

PR #584 merged from exact head `241dd331616960fae1e78e08392478e20c8f81b1` at Main SHA `c1f0fa349e197a4294860c6a0b56fc319586dad0`. Quality CI passed.

### AquaSignal / NOEMA-006 — Georgian water monitoring requirements

The official Georgian Decree No.447/2026 was re-opened and checked against the existing frozen requirements record. The 1 December 2026 annual State Water Resources Monitoring Plan submission deadline is still upcoming at the 30 November snapshot. The existing record already captures observational, operational and investigative monitoring; risk-based frequency; monthly/quarterly operational monitoring; incident/unknown-cause investigative monitoring; plan-review triggers; microbiological monitoring; and the 2028 biota/sediment transition.

No submission receipt, ministerial approval, public plan copy, implementation evidence or raw monitoring data was verified. The 2021–2025 groundwater report RAR remains listed by NEA but its payload, SHA-256, internal file inventory and reuse terms remain unavailable.

### NOEMA-005 — numerical accuracy and parallel reduction

Run130's hosted x86-64/ARM64 exact-accumulator adversarial corpus remains the latest result. Physical x86-64/ARM64 replication, alternate compiler/runtime and broader mantissa sampling remain outstanding. No general speedup, DRAM bandwidth or bare-metal claim is made.

### INFRA-001 — live governance read-back

Pinned to post-Run132 Main SHA `c1f0fa349e197a4294860c6a0b56fc319586dad0`, branch metadata reports `protected=false`; the repository rulesets collection is empty; the classic protection endpoint returns HTTP 403 for this integration. The 403 is not evidence of protection.

Current comparisons: PR #429 14 ahead / 1,549 behind, #358 6 / 1,770, and #558 31 / 347. All are diverged and mergeable=false. No rebase, force-push, restore or protection change was performed. Owner/admin action remains required for PR-only Main protection and required checks.

### NOEMA private file intake — PR #583

A source review found that the API unit used `/var/lib/noema/intake` while the existing worker unit relied on a home-directory default. Because the file store has its own metadata database, the worker could not find the API's uploaded file record/object under that deployment configuration.

PR #583 now explicitly sets `--intake-dir /var/lib/noema/intake` in the worker unit and adds a regression test requiring both systemd units to share the same database and intake directory. Exact head `7d059b9e3c56486b56afa6fd0b818d8c46cbf847` passed Quality CI and native replication. PR #583 remains Draft/open, 27 ahead / 26 behind Main; no merge or deployment occurred. The first-release bearer token is single-owner and must not be distributed to untrusted users.

### Portfolio

- AquaSignal / NOEMA-006: active; official plan milestone evidence and NEA archive payload still blocked.
- NOEMA-005: active; hosted correctness passed, physical-host/alternate-runtime replication outstanding.
- NOEMA-007: active; WMO list reconciliation is exact, but underlying roadmaps and operational warning-to-action data remain unavailable.
- INFRA-001: active; Main protection and independent restore review remain owner-blocked.
- NOEMA-009: active; JMP/GLAAS and compatible Georgian wastewater series remain data-blocked.

Five streams remain active. Catalogue: 81 Preliminary / 0 Published. No study is promoted to Published without independent review.

### CI, deployment and safety

PR #584 exact-head Quality CI passed. Main Quality CI passed after merge; Pages deployment succeeded at Main SHA `c1f0fa349e197a4294860c6a0b56fc319586dad0`. No new Supabase project was created, no other project's database was used, and no private backup, signing key, credentials, respondent-level data, household identifier, personal water record or restricted report payload was added.

Run audit: `docs/run-audits/2026-11-30-run-132.md`.

---

## Run131 — final status (2026-11-30)

### NOEMA-007 — global roadmap financing and sample boundary

WMO's 2026-10-29 official analysis lists 35 government-validated national EW4All roadmaps across five geographical regions, representing approximately 960 million people (including 339 million children aged 0–14 and 128 million youth aged 18–24). Twenty roadmaps provided clear budget allocations, with approximately USD 1.38 billion identified; 16 hazard types were prioritized. The published list of 35 countries does not include Georgia. This is a boundary of the analysed set, not evidence that Georgia lacks a national roadmap.

Run131 extended the existing WMO roadmap source snapshot with the full named country list and a closed Draft 2020-12 schema. A Decimal reproducer now verifies the 35-country denominator, Georgia's non-inclusion, the 20/35 clear-budget share (57.1429%), the 15 roadmaps outside that subset, and the USD 69 million arithmetic mean across the 20 clear-budget roadmaps. The 15 outside the subset are not treated as zero-budget cases. The mean is not a representative cost benchmark or a Georgian estimate. The WMO 35-roadmap aggregates are not joined to the separate 136-country MHEWS pillar counts or WRP survey denominators.

NOEMA-2026-042 was updated to version 1.1 and remains Preliminary. The underlying roadmap documents and country-level extraction table were not retrieved or independently re-analysed. The UNDRR Appendix C country mapping PDF is linked from the official report page, but its bytes were not obtained; no country-level ISO3 join was attempted.

### INFRA-001 — live governance read-back

Pinned to post-Run130 Main SHA 663c5ed2a5ebc02a40bdfe70f9a6073d6f286d22, GitHub branch metadata reports `protected=false`; the repository rulesets collection returns an empty list; the classic branch-protection endpoint returns HTTP 403 for this integration. These are separate observations: the 403 is not evidence of protection. The exact Main comparisons were PR #429 14 ahead / 1,523 behind, #358 6 ahead / 1,744 behind, and #558 31 ahead / 321 behind. PR mergeability was null/unknown at read time, not true. All remain held pending owner/admin protection, exact-current-Main reconciliation and independent review. No rebase, force-push, restore or protection change was performed.

### Run130 PR #581 — CI regression repair

The first Run130 Quality CI attempt exposed six legacy tests that read mutable current portfolio fields as if they were immutable historical snapshots. Tests were corrected to verify historical Run101/111/113/114/129 audit evidence separately from Run130's current portfolio state. Two remaining assertion mismatches were corrected without changing historical evidence. PR #581 exact head eb12038 passed Quality CI run 46466280056 (1,990 tests, one optional skip), native x86-64/ARM64 run 46466280026 and WRP run 46466227173, then merged at Main SHA 663c5ed. Main Quality CI run 46466591513 passed 1,990 tests with one optional skip; Pages build/deploy run 46466591298 succeeded.

### Portfolio

- AquaSignal / NOEMA-006: official NEA groundwater-report RAR link remains verified, but archive payload, SHA-256 and reuse terms are not retrieved.
- NOEMA-005: Run130's hosted x86-64/ARM64 exact-accumulator corpus remains the latest result; physical-host and alternate-compiler replication are outstanding.
- NOEMA-007: Run131 WMO roadmap sample/financing boundary added; Georgian warning-to-action operational data remain unavailable.
- INFRA-001: owner/admin action remains required for Main protection and independent restore review.
- NOEMA-009: JMP/GLAAS and compatible Georgian wastewater series remain unavailable.

Five streams remain active. Catalogue: 81 Preliminary / 0 Published. No research is promoted to Published without independent review.

### Safety and next steps

No private backup, signing key, credentials, respondent-level records, personal water data, station coordinates or restricted report payload was added. No new Supabase project was created and no other project's database was used.

Next: retrieve UNDRR Appendix C country rows through an authorised route; obtain approved Georgian roadmap/costed-action and warning-to-action evidence; re-read INFRA-001 comparisons against final Main and obtain owner/admin protection; repeat NOEMA-005 on independently administered physical x86-64/ARM64 hosts and an alternate compiler/runtime.

## Run130 — final status (2026-11-30)

Research-integrated Main before this status-sync PR: 6fdd35f78dfc14ea040d916d9b47e5ab204679f8.  
Merged PR #579 AquaSignal: exact head 05e7359ad244bca9a482f46f8d9f99869bacb5ae, merge 5ca70e6b39417aec4deece29211ac49be7f317c5.  
Merged PR #580 NOEMA-005: exact head 2e4e408470f50c7d849261133cb7079b22e0738b, merge 6fdd35f78dfc14ea040d916d9b47e5ab204679f8.  
Portfolio/catalogue: 5 active streams; 81 Preliminary / 0 Published. NOEMA-2026-092 remains Preliminary pending independent review.

### AquaSignal / NOEMA-2026-006

NEA's official 2026-11-26 announcement states that its 2021–2025 groundwater monitoring report and nitrate-risk field methodology were prepared and links to the report/methodology archive. The announcement describes groundwater quantity/quality, automatic monitoring, historical-data digitisation and network development. The RAR link is verified, but the payload did not arrive through the available reader path; no archive bytes, SHA-256, internal file inventory, sample measurements or reuse terms are claimed.

Run130 added a closed five-milestone evidence contract for: (1) NEA submission to the Minister, (2) ministerial approval, (3) public release, (4) operational implementation and (5) monitoring-data access. Decree No. 447, Article 3(2)(a), sets the annual submission deadline at no later than 1 December; Articles 3(2)(b)-(c) address standardised storage and lawful access; Article 4(1) requires representative, risk-based, standardised planning. At the 2026-11-30 snapshot the deadline remained upcoming. All milestones are unverified; no non-submission or non-compliance inference is made.

### NOEMA-005 / NOEMA-2026-092

Run130's deterministic corpus uses four selected sign/mantissa patterns for each of 2,047 finite binary64 exponent fields, producing 8,188 stratified values in 32 bounded groups, plus 23 explicit tie/overflow/subnormal/cancellation arrays. Total: 55 arrays. Each native architecture ran 440 partition executions across requested 1/2/4/8 workers, static/cyclic schedules and forward/reverse/balanced merge checks. The C/OpenMP 40-limb accumulator's exact state and final binary64 bits matched the Python Fraction reference; zero mismatches on hosted x86-64 and ARM64.

Quality CI run 46460798577 passed 1,980 tests with one optional skip. Native replication run 46460798603 passed x86-64 job 141996155712 and ARM64 job 141996156342. MPFR 4.2.1 and integer/Decimal cross-checks passed on both native runners. The existing differential test in the same workflow observed 1/2/4/8 OpenMP teams under both schedules on both runners.

Evidence status: REPRODUCED RESULT for this deterministic hosted corpus. Four patterns do not exhaust all 2^52 mantissas; 23 boundary arrays do not prove every rounding case. No formal proof, bare-metal replication, alternate compiler/runtime, speedup, RSS or DRAM-bandwidth claim is made. Independent external numerical-method review remains outstanding.

### NOEMA-007

No new permissioned Georgian warning receipt/comprehension/protective-action denominators were obtained. The warning-to-action effectiveness gap remains unmeasured. Keep authority-to-public mass-warning distinct from user-initiated emergency contact through 112.

### INFRA-001

Current exact Main comparisons (Main before this status-sync PR, 6fdd35f78dfc14ea040d916d9b47e5ab204679f8): PR #429 is 14 ahead / 1,487 behind; PR #358 is 6 ahead / 1,708 behind; PR #558 is 31 ahead / 285 behind. All three are diverged and mergeable=false. Submitted reviews: #429 zero, #358 zero, #558 one COMMENTED (not approval).

Run130 could not re-read current branch-protection/ruleset settings with the available connector. Run129's protected=false / zero-ruleset snapshot is historical and must not be represented as current. No rebase, force-push, restore or merge was attempted. Owner/admin action remains required.

### NOEMA-009

No new pinned JMP/GLAAS input export or compatible Georgian wastewater time series was obtained. The Georgia WASH FIT protocol remains design-only pending an authorised sampling frame, health-authority/ethics determination and data-use terms; no facility field data or causal clinical effect is claimed.

### PR, CI and deployment

- PR #579: Quality CI run 46460006561 passed 1,974 tests with one optional skip; native replication run 46460006484 passed x86-64 and ARM64 jobs.
- PR #580: Quality CI run 46460798577 passed 1,980 tests with one optional skip; native replication run 46460798603 passed x86-64 and ARM64 jobs, including the new adversarial corpus on both.
- PR #578 was closed unmerged after its first native attempt failed because the native workflow did not install jsonschema. The correction was split into a stdlib-only native corpus test and a Quality-CI-only schema test in PR #580.
- Quality CI site build and publication-boundary checks passed. A final Main Pages deploy job was not independently verified; do not claim Pages updated.

### Safety and next priorities

No direct Main commit was made. No private backup, credentials, personal water data, raw station coordinates or restricted report payload was added. No new Supabase project was created and no other project's database was used.

Next: after 2026-12-01, verify AquaSignal submission, approval, publication, implementation and data access separately; obtain the NEA RAR through an authorised transfer route; repeat NOEMA-005 on independently administered physical x86-64/ARM64 hosts and an alternate compiler/runtime; keep PR #429/#358/#558 held until exact-current-Main reconciliation, owner-level protection read-back and independent review; obtain authorised warning-to-action and WASH/JMP datasets for NOEMA-007/009.

## Run129 — final status (2026-11-30)

Research-integrated Main before this status-sync PR: 046d2b8a90246a26ddb7accf7d6b61cc400395ef.  
Merged PRs: PR #575 AquaSignal at fef8393f17c2e62c2580281ffadb75d0843b2d07; PR #576 NOEMA-005 at 046d2b8a90246a26ddb7accf7d6b61cc400395ef.  
Portfolio/catalogue: 5 active streams; 80 Preliminary / 0 Published. NOEMA-2026-091 is Preliminary, not Published.

### AquaSignal / NOEMA-006

NEA's 2026-11-26 official announcement states that its 2021–2025 groundwater report covers quantity/quality characteristics, automatic monitoring, historical-data processing/digitisation and network development, and that a nitrate-pollution/risk field methodology was prepared. The official page links a RAR archive. Link-follow retrieval timed out at the reader layer; no origin HTTP status, payload bytes, SHA-256, internal file inventory, sample measurements or reuse terms are claimed. The 2027 monitoring-plan deadline is 2026-12-01 and remains upcoming at this snapshot.

### NOEMA-005 / NOEMA-2026-091

The differential corpus includes 10 edge fixtures, one deterministic pattern for each of 2,047 finite exponent fields, eight stratified groups, 128 seeded mixed-exponent arrays and 146 arrays total. Each hosted architecture ran 1,168 partition executions across requested 1/2/4/8 workers and static/cyclic schedules. Exact C/Python accumulator states and final binary64 bits matched on hosted x86-64 and ARM64; no mismatches. This does not exhaust all mantissas or establish physical-host, application-level or performance generality.

### INFRA-001

Main branch metadata: protected=false, protection.enabled=false, required-check enforcement off, zero repository rulesets; detailed classic protection endpoint returned 403. Current held PR comparisons: #429 14 ahead / 1,460 behind; #358 6 ahead / 1,681 behind (Draft); #558 31 ahead / 258 behind. All diverged and mergeable=false. PR #558 has one COMMENTED review, not approval. No rebase, force-push, restore or merge was attempted. Owner/admin action is required.

### Other active streams

- NOEMA-007: no new permissioned warning receipt/comprehension/protective-action denominators; warning-to-action effectiveness remains unmeasured.
- NOEMA-009: no new pinned JMP/GLAAS or compatible Georgian wastewater series; WASH FIT remains design-only pending authority, sampling frame and ethics/data-use decisions.

### CI and deployment

- PR #576 exact head 08bc6ec73fa6b6490942e83482ef79eacc6e8e5: Quality CI run 46449437543 passed 1,957 tests with one optional skip; native x86-64/ARM64 run 46449437540 passed; WRP run 46449437588 passed.
- Final Main Quality CI run 46449681633 passed 1,957 tests with one optional skip.
- Final Main WRP reproduction run 46449681638 passed.
- GitHub Pages run 46449681579: build and deploy jobs succeeded for Main 046d2b8a90246a26ddb7accf7d6b61cc400395ef; site generated 80 Preliminary pages and 0 Published pages.

### Safety and next priorities

No direct Main commit was made. No private backup, credentials, personal water data or restricted report payload was added. No new Supabase project was created and no other project's database was used.

Next: retrieve the NEA archive through an authorised route; after 1 December verify the 2027 plan milestones separately; expand NOEMA-005 mantissa/tie coverage and alternate compiler/physical-host replication; obtain privacy-preserving NOEMA-007 aggregates and pinned NOEMA-009 inputs; have an owner/admin enable Main protection and commission independent restore/anti-rollback review.

---

## Run128 — final status (2026-11-30)

**Research-integrated Main before this status-sync PR:** 26819396fa1fba17f08a6f804241c21d86db88eb.
**Merged PRs:** #573 INFRA-001 at bec19d9a84e294e225c9f83529b1426d2ff5ee88; #572 NOEMA-005 at 26819396fa1fba17f08a6f804241c21d86db88eb (exact validated head f45ce95f7ac64c725e473858198aa3fcdae72a2a).
**Portfolio/catalogue:** 5 active streams; 79 Preliminary / 0 Published. NOEMA-2026-090 is a draft and remains outside data/research.json.

### NOEMA-005 — instrumentation perturbation calibration

Run128 compared instrumented and unmodified C/OpenMP Neumaier binaries on one containerized x86-64 environment. The 96 MiB input repeats [2^53, 1, -2^53] 4,194,304 times (12,582,912 binary64 values; exact sum 4,194,304). Four cells were tested: requested workers 2/4 × requested OMP_WAIT_POLICY ACTIVE/PASSIVE; 12 randomized paired measurements per cell (48 pairs total). All 48 pairs were numerically correct and actual OpenMP team sizes matched requests.

| Requested policy | Threads | Wall ratio median (range) | Process-CPU ratio median (range) |
|---|---:|---:|---:|
| ACTIVE | 2 | 1.276 (0.718–2.188) | 1.428 (0.825–2.198) |
| ACTIVE | 4 | 1.010 (0.779–7.427) | 1.201 (0.896–11.938) |
| PASSIVE | 2 | 1.178 (0.894–2.019) | 1.146 (0.908–1.551) |
| PASSIVE | 4 | 1.074 (0.469–1.820) | 1.079 (0.710–1.727) |

Back-to-back worker clock-pair calibration medians were approximately 110–170 ns (p95 approximately 121–240 ns). No calibration value was subtracted. The worker interval includes work-sharing/runtime setup, loop work and two clock reads; process/wall windows include instrumentation. OMP_WAIT_POLICY is a hint, not proof of effective runtime state. This is an inconclusive one-container perturbation probe, not physical-host replication or a basis for timing correction, general speedup or DRAM bandwidth.

### INFRA-001 — Main governance and held restore branches

At Main 26819396fa1fba17f08a6f804241c21d86db88eb, branch metadata reports protected=false, protection.enabled=false, required-check enforcement off and zero repository rulesets. The detailed classic protection endpoint returned HTTP 403. Current PR comparisons: #429 14 ahead / 1,428 behind; #358 6 ahead / 1,649 behind (Draft); #558 31 ahead / 226 behind. All are diverged and mergeable=false. PR #558 has one COMMENTED review, not approval. All remain held; no rebase, force-push, restore or merge was attempted.

### AquaSignal / NOEMA-006

The 2027 monitoring-plan deadline under Decree 447 is 2026-12-01. It remains upcoming at the 2026-11-30 snapshot. Submission, approval, public release, implementation and data access remain separate unverified milestones. The corrected Annex DOCX is listed but its payload was not retrieved; no SHA-256 or annex-specific frequency claim is made. The NEA 2021–2025 RAR archive remains metadata-only.

### NOEMA-007

No new permissioned Georgian warning-event, exposure, receipt, comprehension, feasible-action or verified protective-action denominators were obtained. The 112 citizen-initiated emergency-contact service is not mass-warning delivery. No operational effectiveness or causal result is claimed.

### NOEMA-009

No new pinned JMP/GLAAS country-year export, compatible Georgian wastewater series, or Bakuriani–Didi Mitarbi EIA report/portal timestamp was obtained. NOEMA-2026-089 remains a design-only WASH FIT feasibility protocol; no facility sampling frame, field data, clinical outcome or causal effect is claimed.

### CI and deployment

- PR #572 exact head f45ce95f7ac64c725e473858198aa3fcdae72a2a: Quality CI passed 1,948 tests, one optional skip; native x86-64/ARM64 and WRP reproduction passed; site build and publication boundary passed.
- Final Main Quality CI: run 46443803257 passed 1,948 tests, one optional skip.
- Final Main WRP reproduction: run 46443803371 passed.
- GitHub Pages deployment: run 46443803259 succeeded for Main SHA 26819396fa1fba17f08a6f804241c21d86db88eb.

### Limitations and next priorities

1. Obtain NEA's 2027 plan submission receipt and independently verify approval, publication, implementation and access after the 1 December deadline.
2. Retrieve Decree 447 Annex and NEA RAR through an authorised route; verify bytes, SHA-256 and reuse terms before extracting sampling frequencies.
3. Repeat NOEMA-005 instrumented/off randomized pairs on independently administered physical x86-64 and ARM64 hosts; record effective affinity/quota and runtime-specific wait behavior. Do not apply a correction factor.
4. Obtain permissioned aggregate warning receipt/comprehension/action data for NOEMA-007; retain privacy and denominator controls.
5. Obtain pinned JMP/GLAAS inputs, Georgian wastewater series and authorised facility sampling-frame/ethics determination for NOEMA-009.
6. Enable Main PR-only protection and required Quality CI with owner-level access; obtain independent review and clean-host restore/anti-rollback evidence before touching PR #429/#358.

## Run127 — final status (2026-11-30)

**Research merge:** PR #570 merged via GitHub merge operation at `e6e7ad25f74daa86d1e22f842f1e80d177ca32c4`, from exact validated PR head `f14ce5a0ad85497c016b371dc713d9b07c763341`. Catalogue: 79 Preliminary / 0 Published. Portfolio: 5 active streams.

**NOEMA-009:** NOEMA-2026-089 adds a design-only repeated-measures WASH FIT second-edition feasibility protocol for Georgian health-care facilities. It separates the WASH FIT intervention from its implementation strategy, preserves the five primary domains separately, distinguishes feasibility measures/service outputs/organisational outcomes/clinical impacts, and records co-interventions. No fixed facility count, effectiveness power, causal comparator, HAI/mortality outcome or patient data are claimed. Field work requires a verified facility sampling frame, written health-authority authorisation, facility permissions, data-use terms and an ethics/regulatory determination.

**NOEMA-005:** A non-approval methodological COMMENT was submitted on exact PR #558 head `a294c8189e83bd95177dbf9cd8db74a73ea051c1` (review ID `6113268301`). Worker CPU intervals include work-share/runtime and end-clock overhead; process/wall intervals include instrumentation perturbation. An instrumentation-off control or clock-overhead calibration is required before comparing with uninstrumented runs. PR #558 is 31 ahead / 164 behind current Main, diverged and unmergeable.

**INFRA-001:** PR #429 is 14 ahead / 1,366 behind; PR #358 is 6 ahead / 1,587 behind. Both diverged and mergeable=false; no rebase, force-push, restore or merge. Run126's branch-protection read-back (protected=false, required checks off, zero rulesets) is historical for SHA `51a15957...`; it was not re-certified on the Run127 merge SHA.

**AquaSignal / NOEMA-006:** The 2027 monitoring-plan submission deadline is 2026-12-01. At the 2026-11-30 snapshot it had not passed; submission, ministerial approval, publication, implementation and data access remain separate unverified milestones. Decree 447 Annex DOCX is listed but its payload was not retrieved; no hash or annex-content claim is made. The JMP healthcare-facility XLSX endpoint is listed, but the workbook bytes, SHA-256, source inventory and reuse terms remain unavailable.

**NOEMA-007:** The distinction between citizen-initiated 112 emergency contact and authority-to-public mass warning remains in force. Permissioned aggregate warning receipt/action denominators and accessibility outcomes are still unavailable.

**NOEMA-009 global WASH inputs:** The JMP/GLAAS country-year exports, model-vintage/uncertainty metadata and compatible Georgian wastewater series remain blocked. NOEMA-2026-089 advances the measurement/protocol layer only; no facility field data were collected.

**CI on PR #570 exact head `f14ce5a0ad85497c016b371dc713d9b07c763341`:**
- Quality CI: passed; main unit-test suite ran 1,936 tests, one optional skip.
- Native x86-64/ARM64 replication: passed.
- WRP cross-format reproduction: passed.
- JSON Schema/invariant and frozen protocol tests: passed.
- Public-site build and publication-boundary checks: passed.
- Merge: succeeded at `e6e7ad25f74daa86d1e22f842f1e80d177ca32c4`.
- Pages deploy for the merge SHA: not verified; do not claim the portal is updated for this SHA.

**Citation correction:** the PR merge audit found that the NOEMA-2026-089 preprint bibliography still named Avery et al. for DOI `10.1186/s40814-023-01384-1`, although the protocol JSON and catalogue correctly identify Hemming, Taljaard, Gkini and Bishop. A separate documentation/test correction branch fixes this metadata and adds a regression assertion; no research conclusion changes.

- [PR #570 — merged NOEMA-009 protocol](https://github.com/maisuradzee/bibmom/pull/570)
- [PR #571 — citation correction and Run127 status finalization](https://github.com/maisuradzee/bibmom/pull/571)
- [PR #558 — NOEMA-005 worker CPU diagnostics](https://github.com/maisuradzee/bibmom/pull/558)
- [PR #429 — signed backup restore](https://github.com/maisuradzee/bibmom/pull/429)
- [PR #358 — restore verification composition](https://github.com/maisuradzee/bibmom/pull/358)
- [Run127 full audit](docs/run-audits/2026-11-30-run-127.md)

## Run126 — 2026-11-30

**Main at read-back:** `51a15957b1a5bf8b2821945bfd913c2173d09014` (PR #568 merged).  
**Portfolio:** 5 active streams; 78 Preliminary / 0 Published.  
**NOEMA-005:** Run125's four-size sweep contains 300 measurements. The frozen audit reproduces 36/60 serial process/thread CPU-ratio exceedances and 8/300 process-CPU/wall ratios above 4.05. A separate 10-pair GCC 14.2/libgomp container probe measured ACTIVE median process-CPU/wall 3.689× versus PASSIVE 1.000×. The hosted Run125 did not record its effective OMP_WAIT_POLICY, so this is a plausible mechanism, not a proven cause. Exact protocol revision 2 and three source snapshots are now SHA-256 verified; OpenMP 6.1 §4.3.3 is pinned as the current primary source. Preliminary only; no physical-host replication.
**INFRA-001:** Main reports `protected=false`, required-check enforcement off and zero rulesets. PR #429 is 14 ahead / 1,318 behind; PR #358 is 6 ahead / 1,539 behind (Draft); both diverged, mergeable=false and have zero submitted reviews. PR #558 is 30 ahead / 116 behind and also diverged. No rebase, merge or restore was attempted for these held branches.
**CI on PR #568 exact head `7eae3778cdf6174e95cd5e741a12a59887710aa4`:** Quality CI passed 1,914 tests with one optional skip; native x86-64 and ARM64 replication passed; WRP reproduction, schema checks, frozen-result reproduction, site build and publication-boundary checks passed. Main Quality CI and Pages deployment were still running at the Run126 read-back. Post-read-back confirmation: Quality CI 46428553208, WRP reproduction 46428553131 and Pages deployment 46428553136 all succeeded on the same Main SHA 51a15957b1a5bf8b2821945bfd913c2173d09014; Pages is deployed for that SHA.

- [PR #568 — NOEMA-005 Run125](https://github.com/maisuradzee/bibmom/pull/568)
- [Run126 governance snapshot](data/infra001/run126-main-governance-readback-2026-11-30.json)
- [Run126 full audit](docs/run-audits/2026-11-30-run-126.md)

## Run122 — 2026-11-30

**Main at run start:** `ad2484d28d1081623148245b67142863b5035537` (PR #560 merged).  
**NOEMA-005 result:** exact-head Run122 counterbalanced four-size sweep; 300 measured runs on one Azure-hosted x86-64 runner.  
**Portfolio:** 5 active streams; 77 Preliminary / 0 Published.

- Four-worker median speedup: long-double 4.258–4.290×; Neumaier-state 2.250–2.401× on this runner only. Eight workers did not consistently outperform four against a visible four-CPU cgroup upper bound.
- Worker-local CPU clocks were available for every case. The visible cgroup mount may hide outer ancestors; L3 ratios do not prove cache residency; effective input throughput is not DRAM bandwidth.
- Frozen Run122 result, manifest, schema and reproducer are proposed in PR #563. Physical-host x86-64/ARM64 replication remains outstanding.
- INFRA-001: PR #429 is 14 ahead / 1,236 behind and PR #358 is 6 ahead / 1,457 behind; both diverged, unmergeable and have no submitted reviews. Issue #362 has the exact current read-back. Live branch-protection settings were not available through the connected metadata endpoint.
- AquaSignal, NOEMA-007 and NOEMA-009 remain data/permission blocked; no new non-submission, operational-warning, causal or environmental-compliance claim is made.

Full audit: `docs/run-audits/2026-11-30-run-122.md`.

## Run119 — 2026-11-30

**Research-integrated Main before status synchronization:** `a07ac6befb9388ffabc0cf2f0de5a2c568809f41`.  
**Status-sync PR:** #556 (Run119 portfolio, catalogue, CI and status synchronization), based on Main `a07ac6befb9388ffabc0cf2f0de5a2c568809f41`.  
**Merged research PRs:** #553 (NOEMA-005 CPU/wall audit), #554 (AquaSignal WiseGeorgia catalogue), #555 (INFRA-001 live governance read-back).  
**Portfolio:** 5 active streams; catalogue 76 Preliminary / 0 Published.

### Research and engineering

- **NOEMA-005 / NOEMA-2026-085:** re-analysed the frozen Run118 MEMORY-004 artifact. All 300 paired process-CPU/wall samples were recomputed. 19 ratios exceeded the reported 4-CPU count + 0.05 diagnostic margin, all in the 24 MiB group; 5/60 serial samples exceeded it. The report lacks effective cpuset, cgroup quota ancestry and worker-local CPU clocks. This is a measurement/provenance warning, not proof of a host/code defect. No portable speedup or DRAM-bandwidth claim.
- **AquaSignal / NOEMA-2026-084:** official WiseGeorgia quality table shows historical aggregate coverage (river 2004–2018, 32 sites; groundwater nitrate 2016–2017, 34 sites) under an ALL RIGHTS RESERVED notice. C10/C11 methodology says aggregate series retain a fixed station set after gap-filling (linear interpolation/extrapolation up to three years; exclude series with more than three consecutive missing years); this plausibly explains 32 vs 48, but the station crosswalk is absent. C11 nitrate basis remains unresolved. No raw rows or spreadsheet bytes copied; reuse permission unverified. The 2027 plan deadline is 1 December 2026 and has not elapsed at this snapshot.
- **INFRA-001 / NOEMA-2026-086:** Main at SHA `6f67885d333bb9d778746e695d77357d01e00f08` reports `protected=false`, required checks off, 0 rulesets; classic protection endpoint 403. PR #429 is 14 ahead / 1,154 behind; PR #358 is 6 ahead / 1,375 behind. Both are diverged, unmergeable and have 0 reviews. Neither was rebased or merged; restore is not certified.
- **INFRA-001 catalogue integrity:** the full JSON Schema check exposed three legacy `note` source fields where the contract requires `publication_note`. The text was preserved while normalizing all three fields; `scripts/validate_research.py` now applies Draft 2020-12 validation to the complete catalogue, including additional-property and format checks.
- **NOEMA-007 and NOEMA-009:** reviewed; no new permissioned warning/action denominators, JMP/GLAAS exports or compatible Georgian wastewater series. No new operational or causal result.

### Verification

- PR #554 exact head `fd7b9f83f3394483155b1a9b9bd07e2d0e239131`: Quality CI run 46389600749 passed; merge `a80a50d84a4412fe21549a02f4faf2737bb91f5a`.
- PR #553 exact head `e483235d9837482b6ba503b81816714553f3a381`: Quality CI run 46389990435 passed; merge `6f67885d333bb9d778746e695d77357d01e00f08`.
- PR #555 exact head `239187bbbc741410f95c1424f9ec5db45dda6397`: Quality CI run 46390587599 passed; merge `a07ac6befb9388ffabc0cf2f0de5a2c568809f41`.
- Main push Quality CI run 46390275733 passed and Pages deployment run 46390275676 passed for Main `6f67885d333bb9d778746e695d77357d01e00f08`. A separate deploy for later Main/status-sync commits must be checked before claiming Pages updated.

No private backup, signing key, raw restricted WIS data, exact site coordinates, personal data or secrets were added. No new Supabase project or other project's database was used.

Full audit: `docs/run-audits/2026-11-30-run-119.md`.

## Run117 — 2026-11-30

**Research-integrated Main:** `41889eca27f49aa01b53f13a8b7016a389592472`.  
**Final Run117 status-sync Main:** `bca080ae8b620bfee83537b09bfa2dd3a722bb0e` (PR #546).  
**Merged research PRs:** #542 (NOEMA-005 native counterbalanced C runner), #545 (AquaSignal Decree 447 annex-access boundary).  
**Superseded PR:** #544 closed without merge; its original branch was preserved.  
**Portfolio:** 5 active streams; catalogue 72 Preliminary, 0 Published.

### Research and engineering

- **NOEMA-005:** PR #542 integrated a deterministic 15-case × 5-round native C/OpenMP schedule (75 measured case-runs per working-set invocation) with a reverse-order warm-up and frozen schedule digest. Hosted x86-64 and ARM64 smoke jobs passed. The 64-triplet correctness fixture reproduced 0/5 serial-naive, 5/5 serial-long-double, 5/5 serial-Neumaier, 0/20 OpenMP-naive, 20/20 OpenMP-long-double and 20/20 OpenMP-Neumaier results. This is a correctness/order smoke test, not a performance result or physical-host replication; the full four-size sweep still uses legacy fixed order.
- **AquaSignal / NOEMA-2026-082:** the official Matsne page lists corrected `447-დან.docx (46049b)`, but the reader rejected the download as `application/msword` and the container downloader failed. The displayed size is listing metadata only; no DOCX bytes, SHA-256, extracted annex text or reuse terms were obtained. Annex-specific frequencies remain blocked. The 2027 plan submission deadline is 1 December 2026; on the 30 November snapshot it has not yet elapsed.
- **INFRA-001:** PR #429 remains open/unmerged, 14 ahead / 1,055 behind after final status sync (pre-status-sync snapshot: 1,037 behind), diverged and `mergeable=false`; no independent review was submitted. Issue #362 and PR #429 were updated. No rebase, restore certification or branch-protection change was performed.
- **NOEMA-007 and NOEMA-009:** reviewed; no new permissioned Georgian warning/action denominators, JMP/GLAAS input exports or compatible Georgian wastewater series were obtained. No new operational or causal result is claimed.

### Verification

- PR #542 exact head `aaf4dc6dac0b8e36c4f4f6e9e9363b47fe4215db`: Quality CI, counterbalanced memory-bandwidth workflow (including x86-64/ARM64 smoke), native replication and WRP cross-format reproduction all passed. Merge: `d4e9c574213c1286b2de1c2cfd8ae9e99ec8113f`.
- PR #545 exact head `61ce20495b0013b37c69641dffb99f0fcae4fc59`: Quality CI, native replication and WRP cross-format reproduction all passed; public-site build and publication-boundary checks passed inside Quality CI. Merge: `41889eca27f49aa01b53f13a8b7016a389592472`.
- No successful Pages deployment job was returned for the final Main commit; Pages are not asserted to be updated.

No private backups, signing keys, patient-level/household data, exact private-property coordinates, restricted laboratory records or unlicensed raw monitoring data were added. No new Supabase project or other project's database was used.

[Full Run117 audit](docs/run-audits/2026-11-30-run-117.md)

## Run116 — 2026-11-30

**Research-integrated Main:** `e8d71d73a3f6277460085822e250e74f8306fb41`.  
**Merged research PRs:** #535 (NOEMA-009 WASH FIT evidence), #538 (NOEMA-005 counterbalanced-order prototype), #539 (AquaSignal Decree 447 readiness baseline).  
**Portfolio:** 5 active streams; catalogue 72 Preliminary, 0 Published.

### New research and engineering

- **NOEMA-2026-080:** 2025 WASH FIT systematic review — 31 studies/20 countries; 23 quantitative service outputs, 9 longitudinal output changes, 6 quantitative outcomes, no direct impact measurements and no rigorous control groups. Added a privacy-safe aggregate logic-model schema; no causal or Georgia-specific effect is claimed.
- **NOEMA-2026-081:** source audit found fixed benchmark case order; added a deterministic 15-case, 5-round counterbalanced schedule prototype (75 measurements per working set). Not yet integrated into the native C runner; no new timing result.
- **NOEMA-2026-082:** Decree 447 requires NEA to submit the 2027 state water monitoring plan by 1 December 2026. On the 30 November snapshot the deadline is not yet due; submission, approval, publication and implementation remain unverified.

### Portfolio and governance

- AquaSignal: after 1 December, verify the 2027 plan milestones separately.
- NOEMA-005: integrate the scheduler into native C and run independent physical x86-64/ARM64 replications.
- NOEMA-007: 112 aggregate service and warning-to-action denominators remain blocked by data access.
- NOEMA-009: JMP/GLAAS and Georgian wastewater data remain needed; WASH FIT review does not establish health impact.
- INFRA-001: Main protection remains disabled, rulesets empty; PR #429 is open and mergeable=false. Issue #362 updated with current read-back. PR #87 closed as superseded; uninspected ZIP not imported.

### Verification

- PR #535: 1,751 tests passed, 1 skipped; Quality/native/WRP all passed.
- PR #538: 1,759 tests passed, 1 skipped; Quality/native/WRP all passed.
- PR #539: 1,766 tests passed, 1 skipped; Quality/native/WRP all passed.
- Main after PR #539: Quality 1,766 passed, 1 skipped; WRP passed; Pages build and deploy succeeded (run 46370803560).

No private data, private backups, signing keys, patient-level data or restricted raw records were added. No new Supabase project or other project's database was used.


## Run110 — 2026-11-30

**Main inspected at run start:** 59ebef26075a1d31fbdd9feb5c4da8e8568ce3d3. **Research-integrated Main after PR #502:** e0ca76dec894113f426b6f99ef95f1e70dc9d605. **Post-status-sync Main snapshot after PR #503:** d70c7ee5d2f88b37ff6e16b195a70124ffd1570e.

### NOEMA-007 — accessible emergency-contact channel scope

- Added NOEMA-2026-077 from the official 112 communication-channel page and 2024 annual report.
- The cited SMS/video service for deaf and hard-of-hearing people is free, nationwide, 24/7 and requires prior registration.
- The 112 Georgia app's 2024 report lists silent alarm, chat, voice and video functions; GPS coordinate sharing is conditional on activation. The report records 13,907 downloads during 2024 and more than 88,500 cumulative downloads.
- These facts describe emergency contact and app reach, not mass-warning distribution, warning receipt, comprehension or protective action.
- Added a closed evidence snapshot, schema, fail-closed channel-scope validator, frozen output, reproduction script and tests. No live service telemetry, personal data or production integration was accessed.

### NOEMA-005 — physical-host benchmark preregistration

- Added NOEMA-2026-078 with a pinned native C source and a preregistered, unexecuted bare-metal benchmark protocol.
- Five algorithms already exist in the native matrix; Kahan, Gill-Møller, binned and FastAccSum are literature comparators only.
- The protocol defines 160 correctness and 240 performance configurations per host, two independently administered physical hosts per architecture (x86-64/ARM64), five warm-ups and twenty measured repetitions. Minimum 32,000 measured configuration-runs.
- Exact Fraction/MPFR oracles, actual OpenMP team sizes, physical-core caps, disabled fast-math/FMA contraction and per-host runtime/memory reporting are required.
- No physical-host experiment was executed; hosted runners and VMs are not bare-metal evidence.

### AquaSignal — data-access checkpoint

- The 2027 monitoring-plan deadline is 2026-12-01; it had not elapsed at the 2026-11-30 snapshot. Submission, approval, publication and implementation remain separate verification steps.
- The NEA 2021–2025 groundwater report archive remains a retrieval blocker. No binary payload, SHA-256, data values or reuse terms were verified in this run.
- Existing NEA122–124 access and Decree 424 privacy gates remain fail-closed; no raw samples, owner identifiers or private-well coordinates were accessed or committed.

### INFRA-001 — governance read-back

- Main reports protected=false; repository rulesets count is zero. The detailed classic protection endpoint returned HTTP 403, so the exact required-check configuration could not be enumerated.
- PR #429 remains open and diverged, 14 ahead / 675 behind current Main, 8 changed files; current mergeable state is unknown. Keep it unmerged.
- PR #501 and #502 were merged through the GitHub PR merge endpoint with exact expected head SHAs. PR #499's earlier closed/merged=false state despite its head appearing as a second parent of Main commit 59ebef is recorded as a prior provenance anomaly.
- No protection setting, private backup, signing key, production database or restore target was accessed or changed.

### Portfolio and publication

- Five active streams: AquaSignal / 006, NOEMA-005, NOEMA-007, INFRA-001 and NOEMA-009.
- Catalogue: 68 Preliminary / 0 Published. No new stream added; no Published promotion.
- PR #501 exact head 7da0aca: Quality 1,613 passed / 1 optional skip; WRP and native x86-64/ARM64 passed.
- PR #502 exact head fa6491: Quality 1,621 passed / 1 optional skip; WRP and native x86-64/ARM64 passed. PR #503 exact head 895fca: Quality 1,626 passed / 1 optional skip; WRP and native x86-64/ARM64 passed; merged as d70c7ee.
- Post-status-sync Main snapshot d70c7ee: Quality 1,626 passed / 1 optional skip; WRP passed; Pages build and deploy both passed.

Full audit: docs/run-audits/2026-11-30-run-110.md.

## Run109 — 2026-11-30

**Inspected Main at run start:** `bd0d6d056bff4689b324bad852d610b00124f183`. Run109 work began on separate research branches. NOEMA-005 PR #497 was merged after exact-head validation at Main commit `db0e33961e1b76b3650fb0ecbdeb6cbdbc704715`; PR #499 is being reconciled onto that Main without discarding either Git history.

### AquaSignal — statutory authority and data-access crosswalk

- Water Resources Management Law Article 32(3): NEA conducts state water monitoring and supplies quantitative/qualitative observation data to interested parties on request; it also disseminates hydrological forecasts/warnings and water-body pollution information.
- The same law Article 31(3): NFA carries out state control of drinking-water quality and provides consumers with quality-status information. The cited clause does not establish open raw-sample microdata.
- Government Decree No.447 Article 3(2)(c): monitoring-data access remains subject to environmental-information access, data-protection and confidentiality laws.
- Added `water-data-authority-crosswalk-2026-11-30.json`, closed schema, `aquasignal_authority_scope.py` and tests. NEA and NFA request purposes are separate; a statutory role match never authorizes data release.
- 2027 plan deadline: 2026-12-01. At the 2026-11-30 snapshot it had not elapsed; no public receipt/approved plan was located in checked pages. Submission/approval/publication remain unverified; no non-submission finding is made.
- No agency request, raw sample, owner record or private-well coordinate was accessed or published.

### NOEMA-005 — real OpenMP differential follow-up

- Replaced the serial shard simulator with actual OpenMP parallel accumulation under `schedule(static)` and `schedule(static, 1)`.
- 74 vectors × requested teams 1/2/4/8 × 2 schedules = 592 cases per architecture. Each thread updates a private 2,560-bit exact accumulator; post-region serial/forward/reverse/balanced merges are compared with Python Fraction exact units and binary64 bits.
- x86-64 and ARM64 native jobs passed at code head `7abb9cd869f2fefefc3cb3217f735d75aaed54aa`; both runners observed actual team sizes 1/2/4/8 for both schedules. Quality CI and WRP reproduction also passed at that exact head. PR #497 was merged at Main commit `db0e33961e1b76b3650fb0ecbdeb6cbdbc704715`.
- This is correctness evidence, not a new timing result, bare-metal replication or representative scientific workload.

### INFRA-001 — governance read-back

- Main SHA remains `bd0d6d056bff4689b324bad852d610b00124f183`; `protected=false`, required status checks enforcement is off and repository rulesets are empty.
- PR #429 remains open, 14 commits ahead / 541 behind, mergeable=false, 8 files changed and no reviews observed. No rebase, merge, production restore or branch-protection mutation was attempted.

### Portfolio and publication

- Five active streams remain: AquaSignal, NOEMA-005, NOEMA-007, INFRA-001 and NOEMA-009.
- New work remains Preliminary. No study is marked Published.
- PR #497 is merged. PR #499 is being reconciled with a two-parent commit based on the new Main, preserving the AquaSignal branch history; exact-head CI remains pending before its merge.

## Run108 — 2026-11-30

**Inspected Main at run start:** bd0d6d056bff4689b324bad852d610b00124f183. This is a branch/PR update only; no direct-Main write or merge is claimed.

### AquaSignal — existing Decree 424 study, privacy boundary extension

- Primary source: Government Decree No.424, adopted 2026-08-31 and effective 2026-09-01. Article 2 covers fresh-drinking-water boreholes deeper than 20 m, including successful, insufficient-quality/quantity and dry outcomes; Article 2(2) lists mineral/thermal/medicinal waters and pre-effective-date boreholes as exclusions.
- Article 6(1)(a): driller submission within 15 working days after drilling completion. Article 5(1)(a): NEA notification within 10 working days after receipt that the information was placed in the hydrogeological database.
- NEA's 2026-09-01 notice states that household wells on citizens' homestead plots are excluded before and after the effective date. Article 2 does not separately name this category; the relationship remains a legal-clarification blocker.
- Added field-level disclosure classification to the existing NOEMA-2026-008 record. Direct identifiers, contacts, exact address/cadastral/UTM coordinates and controlled technical/sample data are not public. Aggregate candidates require independent disclosure review; no numeric threshold is invented.
- No registry payload, real well record, owner/driller value, exact coordinate or laboratory result was accessed or added. Registration is not potability evidence. NEA's 2021 seven Alazani automatic stations, 2025 72 groundwater water-points and 2026 Tianeti training are separate source-reported evidence; no station continuity or public telemetry is inferred.

### AquaSignal GIS access gate hardening

- A URL plus caller-supplied metadata flags cannot authorize ingestion.
- A trusted authorization-verifier callback is required; absent, rejecting or raising verifiers fail closed.
- Public HTTPS reference hygiene rejects user-info, control characters and credential-like query/fragment parameter names.
- The verifier remains an external trust boundary; no verifier is configured for NEA122–124, which remain metadata-only.

### NOEMA-005 / PR #497 read-back

- Run106 reports two hosted runs per architecture from the same GitHub-hosted provider, not independent physical hosts.
- On the frozen two-layout fixture, exact superaccumulator and Neumaier methods matched 200/200 runs each across both runs; long double matched 150/200; naive and pairwise matched 0/200.
- x86-64 speedup variability was high; 8 requested workers exceeded the reported four CPUs. Whole-process RSS is not per-method memory.
- No representative scientific workload, bare-metal replication or external peer review is claimed.

### Portfolio and publication

- Five active streams remain: AquaSignal, NOEMA-005, NOEMA-007, INFRA-001 and NOEMA-009.
- No study was promoted to Published.
- Main branch protection is still reported false by the available repository metadata; PR #429 remains owner-blocked and unmerged.
- This PR branch is not merged. CI and Pages for the new head are pending until the final commit is checked.

## Run105 — 2026-11-30

**Main before status-sync PR #496:** `fe14700adc022dcec0cedbc31ab5585c1ab1a978`.  
**Merged PRs:** #491 (INFRA-001), #492 (revert of one accidental direct-main file addition), #494 (NOEMA-007 meteo.gov.ge evidence), #495 (NOEMA-005 native accumulator range proof). PRs #490 and #493 were superseded and closed.  
**Portfolio:** five active streams; 64 Preliminary / 0 Published.  
**Exact-Main Quality CI:** [46323628781](https://github.com/maisuradzee/bibmom/actions/runs/46323628781) — 1,553 tests passed, 1 optional MPFR skip.  
**Frozen reproduction:** WRP cross-format run [46323629006](https://github.com/maisuradzee/bibmom/actions/runs/46323629006) succeeded.  
**Pages:** exact-Main build and deploy [46323628751](https://github.com/maisuradzee/bibmom/actions/runs/46323628751) both succeeded. Portal deployment is verified for this SHA.

### NOEMA-007 — Georgia meteo.gov.ge app evidence (NOEMA-2026-134)

- NEA's 2026-11-16 COP31 announcement identifies the Agency-developed meteo.gov.ge app and its forecast/hydrological/early-warning purpose.
- Google Play lists 1K+ downloads and developer-declared location/device-or-other-ID categories with data not encrypted. Apple lists version 1.1.1, English/Georgian, four ratings and developer-declared data not collected; accessibility features are not indicated.
- NEA's privacy notice says current location is used only with permission and describes IP, request time and technical logs; it does not specify encryption details, explicit device-ID handling or a numeric retention period. The platform disclosures differ in scope and require Agency clarification; they do not establish a violation or incident.
- UNDP's undated SartMet/SmartAlert wording is not equated with meteo.gov.ge; product identity remains unresolved.
- WMO/UNDRR 2026 reports 64/136 countries with all four MHEWS pillars (47.0588% by arithmetic). This is country-level reporting, not population coverage or Georgia-specific app effectiveness.
- No app binary, user data, network trace, accessibility audit, notification delivery/receipt, comprehension or protective-action data were collected. Study remains Preliminary.

### NOEMA-005 — native accumulator range proof (NOEMA-2026-074)

- Source inspection confirms an existing C/OpenMP exact accumulator with 40 limbs × 64 bits, signed two's-complement state, finite-input rejection, checked merge/overflow and ties-to-even conversion.
- Current driver cap: repeat-count ≤10^12 and exactly three values per repeat, hence N<2^42. Largest finite binary64 on the 2^-1074 lattice is <2^2098, so even an all-same-sign maximum input sum is <2^2140. The signed positive limit is 2^2559: at least 419 bits of headroom. Current ±2^53/1 fixture is <2^95, leaving 2,464 bits.
- This is a deterministic static integer proof. No C compilation, physical CPU benchmark, runtime/RSS measurement or independent x86-64/ARM64 replication was performed.
- The Run104 Python arbitrary-precision accumulator is a separate implementation; bitwise Python/C differential testing remains the next step.

### INFRA-001 — current Main and PR #429

- Direct `GET /branches/main` metadata: `protected=false`, `protection.enabled=false`, required status-check enforcement `off`; repository rulesets collection is empty.
- Detailed classic protection endpoint returned HTTP 403 to this integration; the direct branch metadata and empty rulesets read-backs are preserved separately. No settings were changed.
- Against exact Main `fe14700adc022dcec0cedbc31ab5585c1ab1a978`, PR #429 is 14 ahead / 478 behind, diverged, 8 changed files, `mergeable=false`, zero submitted review objects. Keep open and unmerged.
- No rebase, merge, production restore, private backup access or clean-host restore certification occurred.

### AquaSignal — NOEMA-2026-006

- Decree №447/2026 requires the annual State Water Resources Monitoring Plan to be submitted by 1 December. At the 2026-11-30 snapshot, the 2027 plan deadline is upcoming.
- Submission, ministerial approval, public release, implementation and data access remain separate unverified milestones. Missing public evidence is not treated as proof of non-submission.
- The NEA 2026-11-26 announcement says the 2021–2025 groundwater report and nitrate-risk field methodology were prepared, but RAR bytes, SHA-256 and reuse terms were not obtained. Decree annexes were not retrievable in a usable format.

### NOEMA-009 — Global WASH / Georgia sanitation

- No new JMP country-year input export, model-vintage/revision metadata, uncertainty fields or compatible Georgian wastewater/fecal-sludge series was obtained. Run103's sanitation estimate comparison remains a modelled estimate comparison, not a causal infrastructure or health-effect result.

### Run104 corrections and governance incident

- Run104's statement that no post-merge Pages deployment was verified was incomplete. Run105 verified deployment run [46318440857](https://github.com/maisuradzee/bibmom/actions/runs/46318440857) on exact Run104 Main `d7a2481360b80396d78974fc8728a41d9b05225c`, and later verified Run105 Main `fe147...` on run #46323628751.
- Run104's “no C/OpenMP kernel” wording was imprecise: the repository already had a separate native C/OpenMP exact accumulator. The Python prototype had not been ported/differentially compared.
- One NOEMA-073 preprint was accidentally added directly to Main in commit `7fd822dfd968ca61784f116e5389b74187ee074d` because an update call omitted its branch argument. The file was immediately reverted through PR #492 and reintroduced through PR #494. The history remains auditable; no secrets, personal data or private datasets were involved.

### Evidence classes

- **FACT:** NEA official announcement and privacy notice; platform developer disclosures; WMO/UNDRR global MHEWS report; exact GitHub branch/PR/workflow metadata; pinned C source constants.
- **REPRODUCED RESULT:** 64/136 arithmetic; NOEMA-005 integer range inequalities; exact PR-head CI, WRP and Pages workflow results.
- **INFERENCE:** app availability is not warning-to-action effectiveness; privacy metadata requires clarification; the current C benchmark's accepted input count has large accumulator headroom.
- **HYPOTHESIS:** privacy-preserving event/channel delivery diagnostics and Python/C differential testing can improve warning evaluation and numerical assurance.
- **UNTESTED IDEA:** an opt-in, aggregate warning receipt/comprehension/action-feasibility pilot; a bitwise Python/C differential harness on serial/OpenMP merge trees.

### Next priorities

1. On/after 2026-12-01, obtain official evidence of the 2027 plan submission; separately verify ministerial approval, publication, implementation and data access.
2. Obtain NEA groundwater RAR bytes, Annexes 1/2 and reuse terms; compute SHA-256 before parsing.
3. Request Agency clarification of meteo.gov.ge versus SartMet/SmartAlert, Android/iOS privacy declarations, encryption, processors and retention; conduct an independent Georgian/English accessibility audit and authorised synthetic notification test.
4. Add deterministic Python/C differential tests for binary64 bit patterns, subnormals, cancellation, ties-to-even and overflow; then benchmark on physical x86-64 and ARM64.
5. Obtain approved 11-basin plans and privacy-approved warning-to-action outcome aggregates.
6. Repository owner: enable PR-only Main protection and required Quality CI; independently review PR #429 and complete clean-host restore/anti-rollback verification.
7. Obtain pinned JMP model inputs, revisions and uncertainty fields plus compatible Georgian wastewater/fecal-sludge denominators.

Full audit: `docs/run-audits/2026-11-30-run-105.md`.

## Run104 archive — 2026-11-30

**Main before status-sync PR #489:** `c4506de40cb33c8096549c49902b06bc9b1e2338`.  
**Merged PRs:** #486 (AquaSignal / NOEMA-2026-071), #487 (NOEMA-005 / NOEMA-2026-072), #488 (INFRA-001 Run104 PR429 audit).  
**Portfolio:** five active streams; 62 Preliminary / 0 Published.  
**Exact-head Quality CI:** #486 — 1,518 passed, 1 optional MPFR skip; #487 — 1,525 passed, 1 skip; #488 — 1,530 passed, 1 skip. All three WRP 2025 cross-format runs passed. Site build and publication-boundary checks passed.  
**Pages:** no post-merge deployment job was verified; the public portal is not claimed updated.

### AquaSignal — NOEMA-2026-006 / NOEMA-2026-071
- Government Decree №447/2026, Article 3(2)(a), requires NEA to submit the annual State Water Resources Monitoring Plan to the Minister for approval no later than 1 December. The 2027 plan deadline is 2026-12-01.
- As of 2026-11-30, submission, ministerial approval, public release, implementation and data access are all separate **unverified** milestones. No plan receipt or plan copy was retrieved; this is not evidence of non-submission.
- Articles 3(2)(b)-(c) address standardised data storage and access subject to applicable law; Article 4 requires representative, risk-based planning and standardised methods/indices for temporal comparability.
- The NEA 2026-11-26 announcement says the 2021–2025 groundwater report and nitrate-risk field methodology were prepared. The RAR bytes, SHA-256 and reuse terms remain unavailable.
- Decree Annex DOCX retrieval failed at the available reader; annex-specific parameter lists and sampling frequencies are not encoded.
- The new evidence-state validator requires official-host metadata, dates, SHA-256 and a human review note for verified evidence. It does not authenticate source content or determine legal compliance.

### NOEMA-005 — NOEMA-2026-005 / NOEMA-2026-072
- Added a Python fixed-point integer accumulator that maps finite binary64 values to integer multiples of 2^-1074, accumulates in arbitrary precision and converts once at the end.
- Reproduced 24/24 cancellation permutations with result 2.0 and 500/500 deterministic finite-float comparisons against an exact Fraction reference.
- The prototype explicitly rejects non-finite and non-float inputs, surfaces overflow, and canonicalises exact zero to +0.0.
- No C/OpenMP parallel kernel, MPFR independent oracle, runtime/RSS benchmark, hardware counters or bare-metal experiment was performed. This is a correctness prototype, not a performance claim.

### INFRA-001 — NOEMA-INFRA-001
- Exact Main before status sync: `c4506de40cb33c8096549c49902b06bc9b1e2338`.
- PR #429 head `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`; merge base `50aac5e905fcf09b13c433acd82824d56c5d9231`; 14 ahead / 453 behind; diverged; 8 changed files; `mergeable=false`; zero submitted review objects.
- Run102 `protected=false`/zero-rulesets is last-known and stale. No owner-authorized live protection read-back is available in this run.
- PR #429 remains open and unmerged. No rebase, merge, protection mutation, production restore or clean-host restore certification occurred.

### NOEMA-007 — Georgia warning-to-action research
- No new approved 11-basin plans, station commissioning/uptime/telemetry or warning receipt/comprehension/protective-action/outcome dataset was obtained. Operational effectiveness is not promoted.

### NOEMA-009 — Global WASH and Georgia sanitation
- Run104 did not obtain a new JMP input export, revision history, uncertainty series or compatible subnational service denominator. The Run103 sanitation trend remains an estimate comparison, not a causal infrastructure or health-effect result.

### Evidence classes
- **FACT:** Decree №447 Article 3(2)(a) deadline; official NEA 2026-11-26 report-prepared announcement; exact Git ancestry and PR metadata.
- **REPRODUCED RESULT:** synthetic plan-evidence state tests; 24 cancellation permutations; 500/500 exact Fraction comparisons; PR exact-head CI and frozen-result reproduction.
- **INFERENCE:** separate milestone evidence states reduce the risk of treating a missing public copy as proof of non-submission or treating submission as proof of implementation.
- **HYPOTHESIS:** a versioned plan/data catalogue could improve transparency and later cross-year comparability.
- **UNTESTED IDEA:** implement a bounded-bin C/OpenMP accumulator and connect the plan evidence ledger to public monitoring-point/parameter/method/frequency exports.

### Next priorities
1. On/after 2026-12-01, locate the official 2027 plan submission receipt or plan copy; separately verify ministerial approval, publication, implementation and data access.
2. Obtain Decree 447 Annexes 1/2 in a retrievable format and inspect their actual parameters/frequencies before encoding them.
3. Obtain NEA groundwater RAR bytes, calculate SHA-256 and confirm reuse terms before parsing.
4. Implement a C/OpenMP bounded-bin accumulator and compare against the Python prototype and MPFR, then measure runtime/RSS/hardware counters on physical x86-64 and ARM64 hosts.
5. Obtain approved 11-basin plans and privacy-approved warning-to-action outcome aggregates.
6. Obtain an owner-authorized Main protection/ruleset read-back, independent PR #429 security review and clean-host restore drill.

Full audit: `docs/run-audits/2026-11-30-run-104.md`.

## Run103 archive — 2026-11-30

### Run103 details — 2026-11-30

**Main before status-sync PR #485:** `b7733454a6bf963263e530b233206d780749c877`.
**Merged research PRs:** #483 (NOEMA-2026-070) and #484 (INFRA-001 Run103 PR429 audit).
**Portfolio:** five active streams; 60 Preliminary / 0 Published.
**Quality CI on exact PR #484 head:** 1,501 tests passed, 1 skipped (optional MPFR); frozen-result reproductions, schema checks, site build and publication-boundary checks passed. AquaSignal WRP 2025 cross-format reproduction passed.
**Pages:** post-merge deployment was not verified through the available workflow reader; the portal is not claimed updated.

### NOEMA-2026-009 — Global WASH / NOEMA-2026-070
- WHO/UNICEF JMP 2025 safely managed sanitation estimates: 2015 rural/urban/total 40/6/21%; 2024 50/71/63%. Source-rounded change +10/+65/+42 pp.
- Urban-minus-rural estimate difference changes from -34 pp to +21 pp (+55 pp). This is a modelled estimate-order reversal, not causal proof of infrastructure or health impact.
- WHO metadata describes household survey/census and administrative treatment inputs, regression/extrapolation and adjusted/predicted statistics.
- Corrected printed source locators in NOEMA-2026-069: Annex 3 p.120 basic/population, p.121 safely managed water; Annex 4 p.138 basic sanitation, p.139 safely managed sanitation.

### AquaSignal — NOEMA-2026-006
- Retried the official NEA 2021–2025 groundwater RAR archive. The web reader rejected the archive content type and the container failed to resolve the FTP host. No bytes, SHA-256, contents or reuse licence were obtained.
- Decree No.447/2026 deadline for the 2027 water-monitoring plan is 2026-12-01; it remains upcoming on this snapshot. No non-submission or breach finding is made.

### NOEMA-005 — NOEMA-2026-005
- No new physical CPU benchmark. Exact PR #484 Quality CI reproduced existing frozen artifacts; this is regression/reproduction, not a new benchmark or bare-metal speedup.

### NOEMA-007 — NOEMA-2026-007
- No new approved 11-basin plans, station commissioning/uptime/telemetry or warning-to-action outcome data. Operational readiness is not promoted.

### INFRA-001 — NOEMA-INFRA-001
- Current Main after PR #484: `b7733454a6bf963263e530b233206d780749c877`.
- PR #429: 14 ahead / 406 behind, diverged, 8 changed files, `mergeable=false`, 0 submitted review objects.
- Current owner-authorized protection read-back unavailable. Run102 `protected=false`/empty-rulesets is last-known only. PR #429 remains open and unmerged; no restore drill or production restore certification.

### Evidence and next priorities
- FACT: published JMP estimates and WHO methodology; exact Git comparison and PR metadata.
- REPRODUCED RESULT: deterministic percentage-point arithmetic and 1,501-test repository CI/frozen-result suite.
- INFERENCE: sanitation estimate-order reversal; mechanism not identified.
- HYPOTHESIS: urban treatment/reporting inputs may explain part of the change; underlying series required.
- UNTESTED IDEA: country-year input-provenance bridge and causal decomposition.
- Next: verify NEA plan after 1 December; obtain groundwater RAR bytes and reuse terms; acquire JMP input/revision/uncertainty data; obtain 11-basin and warning-to-action data; continue NOEMA-005 on independent physical hosts; obtain owner-authorized Main protection and independent restore review.

Full audit: `docs/run-audits/2026-11-30-run-103.md`.

## Run102 archive — 2026-11-30

**Main at status-sync start:** e8ba867d7c6309d87c547cb92730b0f23af286f3.
**Merged research PRs:** #478 (AquaSignal denominator crosswalk), #480 (NOEMA-005 provenance hardening), #481 (Georgia JMP service ladder). PR #479 was superseded and closed; no merge.
**Portfolio:** five active streams; 59 Preliminary / 0 Published.

### AquaSignal — NOEMA-2026-068
- 2024 government summary: 72 assessed points; 66 wells; 8 springs; 394 laboratory samples; 42 nitrate-risk field-study points.
- 2025 MEPA Annual Report: 72 existing network stations plus two new automatic stations; 681 groundwater samples from 74 water points; nitrate primary data from 50 points.
- Arithmetic equality does not establish entity identity. No cross-year growth rate, unique-site delta or positive nitrate-detection count is inferred.
- The government summary itself says Georgia was not a Party to the Protocol; UNECE's MOP7 status note records signature without ratification. This is a government submission, not formal Party compliance reporting.
- NEA's 2026-11-26 notice says the 2021–2025 groundwater report and nitrate methodology were prepared, but the linked RAR bytes were not retrieved. No archive hash or internal contents are claimed.
- Decree No.447/2026 sets 2026-12-01 as the deadline for NEA to submit the annual monitoring plan for approval. As of 2026-11-30 the deadline is upcoming; no non-submission or breach finding is made.

### NOEMA-005 — NOEMA-2026-067 v1.1
- Independently re-read Run52/Run58/Run89 frozen summaries: 2,304 measured runs; Neumaier state 576/576 exact; scalar Neumaier 504/576; worker-local fsum 504/576; naive scalar 0/576.
- Neumaier-state process-CPU/wall >1.05: 211/288 free-threaded samples and 0/288 GIL-enabled samples. This is CPU-time accumulation, not useful wall-time speedup.
- Source Git blob SHA-1: Run52 0212eaaed8cd98bb5fb06073730a3304efb4b5fd; Run58 34e7ed5ed8bf5e0f3aaa310a7ed81ba69bb224a7; Run89 df53cc94bea423196453b04ae0c3f783599209eb.
- No new benchmark execution, physical-host experiment or bare-metal replication occurred in Run102.

### NOEMA-009 — NOEMA-2026-069
- WHO/UNICEF JMP 2025, Georgia 2024: safely managed drinking water 41% rural / 89% urban / 71% total; at-least-basic 94% / >99% / 97%.
- Free-from-contamination is the minimum of the three published drinking-water components for rural, urban and total estimates. This is a binding modelled component, not a contaminant-specific diagnosis.
- At-least-basic minus safely-managed drinking-water gaps: 53 percentage points rural, >10 urban and 26 total. Safely managed sanitation: 50% / 71% / 63%. These are rounded national service estimates, not local utility performance, contamination prevalence or health outcomes.

### Current portfolio
| Stream | Status | Next evidence required |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Data blocked | NEA RAR bytes, SHA-256/reuse terms, versioned station–point–sample crosswalk; verify 2027 plan submission after 1 December |
| NOEMA-2026-005 | Active | Independent physical ARM64 and x86-64; binned/superaccumulator; affinity, NUMA, RSS and hardware counters |
| NOEMA-2026-007 | Data blocked | Approved 11-basin plans and privacy-approved warning issue/receipt/comprehension/protective-action/outcome aggregates |
| NOEMA-INFRA-001 | Owner blocked | Owner-authorized Main protection read-back, independent PR #429 review and clean-host restore |
| NOEMA-2026-009 | Active | Pinned JMP export/uncertainty and compatible subnational water-quality/utility denominators; preserve GLAAS work |

### INFRA-001 — current read-back
- Main SHA: e8ba867d7c6309d87c547cb92730b0f23af286f3; branch metadata protected=false.
- Rulesets collection empty; detailed classic protection endpoint returned HTTP 403 to the connected integration.
- PR #429 head 0b2116c3c6109b398ac5ee450e8ae32dd79c5039; merge base 50aac5e905fcf09b13c433acd82824d56c5d9231; 14 ahead / 371 behind; diverged; mergeable=false; zero submitted reviews.
- No protection setting changed; PR #429 not rebased or merged; no restore certification.

### Validation and next priorities
- PR #478 Quality CI #46308370056 and WRP #46308370053 passed. PR #480 Quality CI #46308511847 and WRP #46308511940 passed. PR #481 Quality CI #46308990399 and WRP #46308990423 passed.
- Status-sync PR #482 must pass exact-head Quality CI, frozen reproduction, schema validation, site build and publication-boundary checks before merge. Pages is current only after successful post-merge deployment.
- No private data, raw sample rows, well-owner identifiers, exact vulnerable coordinates, secrets or private backups were added. No new Supabase project or other project's database was used.
- Next: verify the 2027 plan after 1 December; obtain the NEA archive and data dictionary; obtain a pinned JMP export; secure approved basin warning outcomes; provision independent physical CPU hosts; have the owner enable and verify Main protection.

## Run101 — 2026-11-30

**AquaSignal / NOEMA-2026-006**
- UN Treaty Collection read-back: Georgia signed the Protocol on Water and Health on 1999-06-17; no ratification/accession is recorded as of 2026-10-19.
- The 2025 “6th cycle” summary explicitly says Georgia was not a Party and had not set Protocol targets. It is treated as a non-Party self-report, not formal Party compliance.
- The 72 vs 66+8 groundwater count difference remains unresolved; 42 nitrate fieldwork points are not positive detections.
- Decree 424 and NEA's household-well notice are cross-referenced; mechanically drilled domestic boreholes deeper than 20 m remain a clarification item.
- The 2027 annual water-monitoring plan submission deadline is 2026-12-01. The 2026-11-30 public-page check did not locate a plan or receipt; no non-submission or breach finding is made.

**INFRA-001**
- Main SHA at audit: `b045dc3e4832bfb57df80a4371a86c774afaf61b`.
- Main `protected=false`; required status checks are off; repository rulesets collection is empty.
- PR #429 is 14 commits ahead / 303 behind, diverged, `mergeable=false`, with zero submitted reviews. It remains open and unmerged.

**NOEMA-005**
- No new physical CPU benchmark was run in this cycle. A separate frozen-summary cross-run analysis (Run52/58/89; 2,304 measurements) reproduced Neumaier-state exactness at 576/576, while all overall run-level median speedups remained below 1.0. No robust wall-time gain is claimed. See NOEMA-2026-067.

## INFRA-001 post-merge live read-back — 2026-11-30

After Run101 research PRs #472, #473 and #475 were merged, the live Main SHA is `b2bbd487deb4b2dc2c5547986733a12a5fb4314b`.

- Main `protected=false`; required status checks remain `off` with empty contexts/checks.
- Repository rulesets endpoint remains empty.
- PR #429 remains open, `mergeable=false`, diverged, 14 commits ahead / 336 behind, merge base `50aac5e905fcf09b13c433acd82824d56c5d9231`.
- PR #429 still has 0 submitted reviews.
- No protection change, rebase, merge, restore drill or clean-host recovery certification was performed.

The 303-behind value in the original Run101 snapshot was accurate at that earlier point; the current post-merge read-back is 336 behind. See [post-merge INFRA-001 audit](run-audits/2026-11-30-run-101-infra001-postmerge.md).

Full audit: [docs/run-audits/2026-11-30-run-101.md](run-audits/2026-11-30-run-101.md).

## Portfolio alignment audit — 2026-11-30

A consistency review found that the NOEMA-2026-009 portfolio title describes global WASH inequality, while its prior next-step text focused almost entirely on the local Bakuriani–Didi Mitarbi EIA. This was corrected: NOEMA-2026-009 now prioritizes WHO/UNICEF JMP and GLAAS global WASH denominators and monitoring-to-action gaps; the local Bakuriani EIA remains the separate NOEMA-2026-065 case-study record. Their populations, denominators, geography and evidence grades must not be merged.

# NOEMA Run100 — Current research and engineering status (2026-11-29)

**Research Main before status sync:** `d5dd6d57f2e91d52d35d11b190996890c3ea9d8d`.  
**PR #470 exact head:** `691034ea956123da4d1f538bc7e066b537f92c01` — merged as `589618f5af0427cc6c866fe8034dc6655b1d9a1f`.  
**PR #467:** AquaSignal C11 cross-source reconciliation, merged.  
**PR #469 exact head:** `9bfe9c8c5d974e685f16fc60f6397c808e1c8cea` — merged as `d5dd6d57f2e91d52d35d11b190996890c3ea9d8d`.  
**PR #468:** superseded and closed without merge.  
**Portfolio:** five active streams; 56 Preliminary / 0 Published.

## Current portfolio

| Stream | Status | Run100 update / next evidence |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Data blocked | Separate ENI/EEA C11 presentation confirms matrix-specific units for its own NEA-provided dataset, but WiseGeorgia page-version lineage remains unresolved. Obtain NEA data dictionary, regional denominators and source-version confirmation; continue groundwater-report access path. |
| NOEMA-2026-005 | Active | No new physical benchmark in Run100. CI re-executed frozen artifacts; bare-metal x86-64/physical ARM64, binned/superaccumulator and controlled hardware-counter experiments remain outstanding. |
| NOEMA-2026-007 | Data blocked | Approved 11-basin plans and privacy-approved warning issue/receipt/comprehension/protective-action/outcome aggregates remain outstanding. |
| NOEMA-INFRA-001 | Owner blocked | Final Run100 read-back against Main `589618f5af0427cc6c866fe8034dc6655b1d9a1f`: protected=false; PR #429 remains diverged, 14 ahead / 297 behind, mergeable=false, with zero submitted reviews. Issue #362 comment 7261232581 records this exact comparison. Owner/admin ruleset configuration, independent review and clean-host restore drill required. |
| NOEMA-2026-009 | Active | Bakuriani/Didi Mitarbi EIA report, 2023 scoping report, 2024 deficiency letter, chainages, permits and local seasonal flow/COD/NH4-N/temperature series remain outstanding. |

## Run100 work

### AquaSignal — C11 cross-source reconciliation
- The ENI SEIS II East / EEA C11 page states nitrate units as mg NO3-N/L for rivers/lakes and mg NO3/L for groundwater. It identifies NEA as data provider and describes groundwater 2016–2017, 45 listed sites, 34 with data and twice-yearly sampling.
- This is a separate official presentation based on NEA-provided data; identical version lineage with WiseGeorgia is not established. The WiseGeorgia conflict remains unresolved.
- The EEA narrative's “all but one above 10 mg NO3/L” and western-sites-below-1 statements have no regional denominators in the page text. This is an ambiguity, not a proven contradiction.
- PR #467 updates NOEMA-2026-029 to v1.1, the snapshot/schema, three regression tests, catalogue source metadata and AquaSignal next-step.

### INFRA-001 — governance read-back
- Main at `e6588407afdd0158e07325d85677628a648ca46c` reported `protected=false`, protection disabled, required checks off and no rulesets.
- PR #429 comparison against that exact Main: 14 ahead / 275 behind, diverged, mergeable=false, zero submitted reviews.
- The detailed classic branch-protection endpoint returned HTTP 403 to the integration. No settings were changed.
- PR #469 preserves the dated audit; Issue #362 contains the live owner-action comment.

### NOEMA-005
- No new CPU benchmark was executed. Frozen results were re-executed by Quality CI; this does not constitute bare-metal or independent-device replication.

## CI / deployment
- PR #467 exact-head Quality CI and AquaSignal WRP reproduction: success.
- Main after PR #467: Quality CI, WRP reproduction and Pages deployment: success.
- PR #469 exact-head Quality CI: success.
- Final status-sync PR and post-merge Main checks are tracked by their exact head SHA and Actions run IDs in the PR history. Pages is considered current only after the deploy job succeeds.

## Evidence boundary and safety
- No raw samples, exact monitoring coordinates, private well data, credentials, secrets or private backup were added.
- No new Supabase project was created; no unrelated database was used.
- No Published status was assigned. The catalogue remains 56 Preliminary / 0 Published.

Full report: [Run100 audit](run-audits/2026-11-29-run-100.md).

---

# NOEMA Run99 — Current research and engineering status (2026-11-29)

**Starting Main:** `8ccc8b66203861f1af8497e9191a76499abd9056`  
**PR #464 exact head:** `e741023d7f3ff4c5c0b8be9ed5cd65f1b075f0f5` — merged Main `5a2c1c156eb82e604ba8d98dc85ba867064dcec5`.  
**PR #463 exact head:** `d9a7603968c59cb4c98274527bc5ea9ab93de47d` — merged Main `0ecb834b9f9e47c57729e1d3b8e187a7c90ce6e7`.  
**PR #465 exact head:** `64ad2bdcfeb9dc07ca92a2822a8023f6bdb3b949` — final Main `2578c01a7faf308b163583ad41fb297616cfb491`.  
**Portfolio:** five active streams; 56 Preliminary / 0 Published.

## Current portfolio

| Stream | Status | Run99 update / next evidence |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Data blocked | NEA 2021–2025 groundwater RAR bytes, SHA-256, data dictionary and reuse terms remain outstanding. The 1 December 2026 annual-plan date is upcoming in this snapshot. |
| NOEMA-2026-005 | Active | PR #464 hardened the Run97 exact Fraction oracle input domain; frozen reproduction passed. Physical x86-64/ARM64, binned/superaccumulator and representative workload experiments remain outstanding. |
| NOEMA-2026-007 | Data blocked | Approved 11-basin plans and privacy-approved warning issue/receipt/comprehension/protective-action/outcome aggregates remain outstanding. |
| NOEMA-INFRA-001 | Owner blocked | Main remains unprotected; PR #429 was 14 ahead / 237 behind on the research Main before status sync; after PR #465 it is 14 ahead / 266 behind and unmergeable, with zero submitted reviews. Owner/admin action and independent restore review required. |
| NOEMA-2026-009 | Active | PR #463 adds historic design/construction/EIA scope reconciliation and seasonal-load context. Next: obtain versioned EIA/scoping/deficiency documents, chainages, permits and local influent time series. |

## Run99 work

### NOEMA-009 — Bakuriani and Didi Mitarbi wastewater EIA

- Inspected the UWSCG/ADB technical assignment. It describes a historical 21 km Bakuriani sewer network, a 1970s nonfunctional treatment plant, poor-condition collectors and no centralized Didi Mitarbi sewerage. The issue date is not visible; these are not verified 2026 asset conditions.
- UWSCG and the Ministry of Infrastructure's 22 July 2026 notices report 43% first-zone progress, 19.3 km water-supply and 17.3 km sewerage network arranged, and a budget above GEL 50.6 million. These are progress statements, not accepted as-built or commissioning records. Exact scope equivalence to the active 2026 EIA is not established.
- EIEC records a 2023 scoping hearing and written-comment deadline; the report body and continuity with the 2026 EIA are not verified.
- Pilz et al. (2024) report 4–5x short-term COD/N peaks below 12°C in a Montafon, Austria winter-tourism WWTP. This supports questions about seasonal peak loads and cold-weather nitrification but is not local evidence.
- NEA's current notice schedules a hearing on 29 December 2026 at 14:00 and accepts written comments through 20 January 2027 inclusive.
- The record remains Preliminary. No pollution, permit defect, approval, commissioning or health-impact conclusion is made.

### NOEMA-005 — Run97 oracle contract

- PR #464 added an explicit positive-integer, divisible-by-four guard to the Fraction oracle for the four-value cancellation fixture.
- Invalid lengths, booleans and malformed raw summaries are rejected; valid lengths remain accepted.
- Frozen Run97 reproduction passed. No new benchmark run or performance result is claimed.

### INFRA-001 — governance read-back

Main branch metadata reports `protected=false`; repository rulesets are empty. PR #429 is open, 14 commits ahead / 266 behind final Main, diverged and `mergeable=false`, with zero submitted independent reviews. The detailed branch-protection endpoint remains HTTP 403 to the integration. No protection settings were changed. Issue #362 has the Run99 owner-action snapshot.

## CI / deployment

- PR #464 exact-head Quality CI [#46297188049](https://github.com/maisuradzee/bibmom/actions/runs/46297188049): success, 1,426 tests, one optional MPFR skip; Run97 frozen reproduction and new oracle tests passed.
- PR #463 exact-head Quality CI [#46297543788](https://github.com/maisuradzee/bibmom/actions/runs/46297543788): success, 1,431 tests, one optional MPFR skip; WRP reproduction [#46297543790](https://github.com/maisuradzee/bibmom/actions/runs/46297543790): success.
- Main after PR #464 Quality CI [#46297369809](https://github.com/maisuradzee/bibmom/actions/runs/46297369809): success; Pages deployment [#46297369777](https://github.com/maisuradzee/bibmom/actions/runs/46297369777): success.
- Main after PR #463 Quality CI [#46297629339](https://github.com/maisuradzee/bibmom/actions/runs/46297629339): success, 1,431 tests, one optional MPFR skip; WRP [#46297629387](https://github.com/maisuradzee/bibmom/actions/runs/46297629387): success; Pages [#46297629342](https://github.com/maisuradzee/bibmom/actions/runs/46297629342): success.

Full audit: [docs/run-audits/2026-11-29-run-99.md](run-audits/2026-11-29-run-99.md).

---

# NOEMA Run98 — Current research and engineering status (2026-11-29)

**Starting Main:** b2c0a1a725badd7abfc9729c060879b4a8e99ef2  
**PR #459 merged Main:** 17f593757df547de397f10c68bf9741dbe41393e  
**PR #460 merged Main:** e41257fb75869fe30273071e03c81d538b9e8cb1  
**Portfolio:** five active streams; 56 Preliminary / 0 Published.

## Current portfolio

| Stream | Status | Run98 update / next evidence |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Data blocked | Obtain the NEA 2021–2025 groundwater RAR bytes and SHA-256; recheck the 2027 monitoring plan after the 1 December submission date. |
| NOEMA-2026-005 | Active | Run97 Kahan-state merge comparison and corrected frozen summary. Next: controlled bare-metal x86-64 and physical ARM64, binned/superaccumulator, representative workloads and independent numerical review. |
| NOEMA-2026-007 | Data blocked | Obtain warning issue/receipt/comprehension/protective-action and outcome denominators for the 11-basin MHEWS programme. |
| NOEMA-INFRA-001 | Owner blocked | PR #429 is 14 ahead / 223 behind, diverged and mergeable=false; owner must re-read and enable Main protection, then independent security review and clean-host restore. |
| NOEMA-2026-009 | Active | Added NOEMA-2026-065 for the Bakuriani/Didi Mitarbi wastewater EIA process and public-review dates; fourth-round SDG 6.5.2 report and basin-area denominator remain outstanding. |

## Run98 evidence and engineering

### NOEMA-005 — Run97 provenance correction

PR #459's exact head `df46e2f54e6436826a0bff8d8fc9c2d8b89cb0df` passed Quality CI run #4039 and WRP cross-format reproduction run #147, then merged at `17f593757df547de397f10c68bf9741dbe41393e`.

Run98 discovered that the original frozen timing medians did not match the preserved raw samples. The raw gzip SHA-256 `7af71dc7120ab5bd7f36cfed96e6a9def8789836316e25729d85f9d208b6edfb` and uncompressed SHA-256 `9cca82b33960b5c27f1c81e75585ff94c8bc28a6daab1bc3c68bd03493d53072` were unchanged. All 420 raw measurements were re-aggregated; the rebuilt summary SHA-256 is `760bc4c7fbeed4fffb91b059d32da343d6e6a62807ce23157910b9567d12e893`. The summary, manifest and preprint were corrected. This was an integrity correction, not a new experiment.

### NOEMA-009 — NOEMA-2026-065

The official portal records separate procedure events on 2023-07-11, 2023-10-25, 2024-09-30 and 2026-11-19. Its related-documents table lists letter no. 21/5320 (2023-07-07), scoping conclusion no. 584/ს (2023-10-24) and deficiency letter no. 2939 (2024-09-30); the 2939 body was not extracted and its same-date relationship to the terminated EIA is not proof of causation. The NEA notice schedules a public hearing for 2026-12-29 at 14:00 and accepts written comments through 2027-01-20 inclusive.

The active EIA report and the linked 2023/2024 document bodies were not extracted. Design flow, treatment technology, receiving water, discharge limits, sludge route, current pollution, approval and local health effects remain unverified. The same-date deficiency letter is a retrieval lead, not a causal finding. A nine-domain review matrix and metadata-only EIA-to-operations evidence ladder were added. The peer-reviewed Italian tourist-area WWTP study is context for asking about seasonal load assumptions only; it is not a local measurement.

### INFRA-001 governance read-back

Current Main after PR #460: `e41257fb75869fe30273071e03c81d538b9e8cb1`. PR #429 head `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`, merge base `50aac5e905fcf09b13c433acd82824d56c5d9231`, 14 ahead / 223 behind, diverged, mergeable=false. No rebase or merge was performed. The latest recorded branch-protection read-back predates this Main update and reported protected=false / zero rulesets; the owner must re-read live settings. Detailed protection endpoint access remains HTTP 403 for the integration.

## CI / deployment

- PR #459 exact-head Quality CI and WRP reproduction succeeded; merged only after confirming mergeable=true.
- PR #460 exact head `d1f4778d9e266ead2e44667a26a40128267e9ab1` passed Quality CI #4053 (1,424 tests, one MPFR skip) and WRP cross-format reproduction #161, then merged as `e41257fb75869fe30273071e03c81d538b9e8cb1`.
- Post-merge Main Quality CI and GitHub Pages deployment are not independently verified; Pages is not claimed updated.

Full audit: [docs/run-audits/2026-11-29-run-98.md](run-audits/2026-11-29-run-98.md).

---

# NOEMA Run96 — Native OpenMP reproduction and governance read-back (2026-11-29)

**Starting Main:** 8a428fd4b80f57f8946b8bcebe276fa1d9ae5a2a  
**PR #455 merge:** 616b9c472e5b2122933a33459c41aa3c08494410  
**PR #456 merge:** ca0fe7e07a46729079491d9b4164d4bc6027a368  
**Portfolio:** five active streams; 53 Preliminary / 0 Published.

## Run96 results

- **NOEMA-005 / NOEMA-2026-062:** 256 MiB native OpenMP reduction, two cancellation layouts, five methods, 1/2/4 actual threads, 30 configurations and 600 measurements. Neumaier compensation state matched the exact Fraction reference in 120/120 runs; naive 0/120, Kahan 20/120, long double 80/120, pairwise 0/120.
- **Performance:** one managed KVM container only. Neumaier 4-thread/1-thread median ratios 2.879x and 3.3408x. Timed region includes OpenMP team creation/join; no DRAM-bandwidth or general performance claim.
- **INFRA-001:** Main protected=false; 0 rulesets. PR #429 14 ahead / 176 behind, diverged, zero submitted reviews. Owner action and independent security review required.
- **AquaSignal:** RAR not retrieved/hashed; annual-plan deadline is 1 December and had not elapsed at this snapshot.
- **NOEMA-007 and NOEMA-009:** reviewed; no new field/API data or new result claimed.

Full audit: [docs/run-audits/2026-11-29-run-96.md](run-audits/2026-11-29-run-96.md).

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
- **Portfolio:** 5 active streams; 46 Preliminary / 0 Published. No sixth stream added.
- **NOEMA-009 / NOEMA-2026-055:** the official SDG6 Georgia page displays 6.1.1=71% (2024), 6.2.1a=63% (2024), 6.3.1 domestic wastewater=50% (2024), 6.3.2 ambient-water bodies=92% (2023), 6.5.2 transboundary basin area with operational cooperation=0% (2023). It also reports generated domestic wastewater flow mix: 68% sewers, 4.1% septic tanks, 28% other sanitation facilities (flow shares; 100.1% from rounding; not treatment rates). These are different units, scopes, denominators and periods. No arithmetic gap, composite score, causal inference or subnational ranking is made. Raw source bytes, revision ID, exact denominators and uncertainty intervals were not retrieved.
- **AquaSignal / NEA archive:** official 2026-11-26 announcement links a 2021–2025 groundwater RAR. The web reader rejected application/octet-stream and a container download failed; no bytes/hash/content/data dictionary/reuse terms are claimed. This is not proof of general server unavailability.
- **AquaSignal / annual plan:** Decree 447's 2026-12-01 submission deadline is still upcoming as of 2026-11-29. Submission and ministerial approval remain unverified; no non-submission inference.
- **NOEMA-005:** no new physical CPU experiment; existing frozen hosted/KVM evidence only. Bare-metal x86-64, physical ARM64, NUMA and DRAM counters remain outstanding.
- **NOEMA-007:** no new authorised Georgian warning/after-action dataset or MHEWS Appendix C join; field pilot remains blocked.
- **INFRA-001:** current Main branch API says `protected=false`; rulesets endpoint returns `[]`. Detailed protection endpoint returns 403 to this integration. PR #429 is 14 ahead / 46 behind Main, `mergeable=false`, with no submitted independent review. Issue #362 and PR #429 comments were updated. No merge, rebase or production restore occurred.
- **PR #432** merged as `eade81870f959bc89746a02c7f28d8a2c3ac27fb`; exact-head Quality CI #46261670801 passed 1,315 tests with 1 MPFR skip; WRP reproduction #46261670751 passed.
- **PR #433** merged as `801d0c636768f66fad0fa06a4a2604091b5bad6d`; the first test run caught one wording/assertion mismatch, corrected before merge. Final exact-head Quality CI #46262077002 passed 1,323 tests with 1 MPFR skip; WRP reproduction #46262076917 passed.
- **Final Main:** Quality CI #46262140173 passed 1,323 tests with 1 MPFR skip; WRP reproduction #46262140190 passed; Pages build/deploy #46262140159 succeeded.
- **Safety:** no private well-passport data, personal identifiers, exact coordinates, household microdata, raw private samples, credentials, private keys or backup bytes were added. No new Supabase project or other project's database was used.

[Run90 full audit](run-audits/2026-11-29-run-90.md)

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
- **NOEMA-009 component detail:** World 2023 SDG 6.3.2 reports rivers 49.7%, open water bodies 52.2%, groundwater 79.9%; the reporting set covers 80% of population, 88% of economy and 81% of land. These are not household drinking-water outcomes. The JMP OpenAPI document declares no auth scheme; actual authentication behavior was not verified.
- **AquaSignal:** no new NEA RAR or NFA water-only sample payload was retrieved. The 2027 monitoring plan's submission, approval and publication states remain separate follow-up checks after the recorded 2026-12-01 deadline.
- **NOEMA-005:** no new physical CPU benchmark. Existing frozen native/OpenMP results remain single-host or hosted evidence; bare-metal x86-64, physical ARM64, NUMA and DRAM counters remain outstanding.
- **NOEMA-007:** no new Georgian field data or MHEWS Appendix C country-row join. Privacy-reviewed warning-to-action pilot remains a data/partner blocker.
- **INFRA-001:** Main is at 50aac5e905fcf09b13c433acd82824d56c5d9231. PR #429's latest head is 0b2116c3c6109b398ac5ee450e8ae32dd79c5039. Exact-head Quality CI #46256441242 passed 1,313 tests (1 skipped) and WRP reproduction #46256441300 passed. Run89 code review found signed manifest fields queue_job_count, audit_event_count and audit_last_hash were not checked against the staged SQLite database; the branch now verifies all three plus supported database_schema_version before destination creation, with re-signed mismatch tests. The earlier status-history regression was fixed by restoring prior Run85/Run86/Run88 evidence. PR #429 remains open and has no independent external security review. The prototype still does not decrypt ciphertext or prove provider retention, freshness/anti-rollback, key revocation or clean-host recovery.
- **Governance:** Issue #362 remains open. The last direct Main protection observation was Run88 (protected=false, zero repository rulesets); the connected integration did not re-read protection in Run89. Do not carry Run88's 39-open-PR count forward as current.
- **Current Main artifact-cleanup workflow:** manual-only dispatch, explicit confirmation, fixed six run IDs, job-scoped actions:write; the cleanup itself was not executed. Full-SHA pinning and independent security review remain outstanding.
- **Publication boundary:** no raw household/respondent microdata, private utility records, private water samples, exact vulnerable-site coordinates, credentials or private backups added. No Supabase project or other project's database used.

## 1. NOEMA-2026-009 — new official portal evidence

Added three source metadata records and three indicator records to the closed evidence snapshot:
- global 6.3.2 portal value: 56% (2023);
- reporting countries/areas: 123 in the portal's rolling last-five-years window;
- Georgia 6.3.2 row: overall 92 / groundwater 92, with other component cells blank and denominator undisclosed.

Added comparability decisions separating the portal snapshot from the UN report's approximate/fixed-window values and separating ambient-water quality from safely managed drinking-water service. The study remains Preliminary.

## 2. INFRA-001 — PR #429 validation finding

The exact-head Quality CI on the original PR head failed 2 of 1,312 unit tests because the Run89 portfolio status replacement dropped historical evidence phrases required by Run85/Run86 regression tests. The failure was not in the signed-restore unit tests. The portfolio text was amended to retain the prior Run88 “not re-read” observation and the historical 39-open-PR snapshot while explicitly stating that the current count must be re-read. The updated head awaits a fresh exact-head CI result.

## 3. Portfolio review

| Stream | Status | Next step |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active; primary archive/sample data still blocked | Retrieve authorized NEA RAR/NFA water-only payloads and reconcile sample denominators |
| NOEMA-2026-005 | Active; frozen KVM/native results only | Bare-metal x86-64, physical ARM64, NUMA and hardware counters |
| NOEMA-2026-007 | Active; no Georgian field pilot | Retrieve MHEWS Appendix C and design privacy-reviewed warning-event pilot |
| NOEMA-2026-009 | Active; new SDG 6.3.2 portal snapshot added | Retrieve JMP/SDG6 country-year API payloads and denominators; obtain GLAAS raw dataset/codebook and reuse terms |
| NOEMA-INFRA-001 | Active / owner-blocked | Independent PR #429 security review, decryption/provider/high-water design, clean-host restore, and owner-enabled PR-only Main ruleset |

## 4. Validation state

- Current Main Quality status on 50aac5e905fcf09b13c433acd82824d56c5d9231: no combined status entries returned by the connected status endpoint; no new Main CI success is claimed.
- PR #429 original Quality CI: [#46255199638](https://github.com/maisuradzee/bibmom/actions/runs/46255199638) — 1,312 tests run, 1,309 passed, 2 failed, 1 skipped.
- PR #429 WRP reproduction: [#46255199651](https://github.com/maisuradzee/bibmom/actions/runs/46255199651) — success.
- Updated PR #429 head: 74934bfcd548485bf0eb32d59877a1254975ceca; a new run has not yet been confirmed.
- Run89 WASH branch requires exact-head Quality CI, Schema validation, frozen reproductions, site build and publication-boundary checks before merge.

## 5. Evidence and safety boundaries

The Georgia 92% value is a direct portal row, not a NOEMA-derived estimate. It does not establish drinking-water potability or national household exposure. No denominator or sample count is published in the rendered table. The live portal's 56% and 123 values are not silently substituted for the UN report's “around half” and 124 count.

No new Supabase project or other project's database was created or used. No raw restricted data was added to the public branch.


## NOEMA Run88 — 2026-11-29

**Feature Main after research PRs #415 and #417:** `ee21637c1f79563592ee905498610f017ebffc44`  
**Final Main after status-sync PR #418:** `b77e1bbc596b4b75c27e464733486d9f5033db6e`  
**Portfolio:** 5 active streams; 43 Preliminary / 0 Published.

- **NOEMA-005 / PR #415:** Run87 native C/OpenMP experiment on a 256 MiB synthetic cancellation sequence, 4 algorithms, 1/2/4 workers and 5 measured repetitions/cell. Neumaier serial/tree state returned the exact sum in 30/30 runs; naive and Kahan partial sums in 0/30. KVM quota was 4 CPU-equivalents; this is not physical-host replication, DRAM bandwidth measurement or a general speedup result.
- **Global WASH / NOEMA-2026-009 / PR #417:** added a fifth independent active stream and Preliminary study NOEMA-2026-049. WHO, WHO/UNICEF JMP, UN SDG 6 and two peer-reviewed studies are stored with explicit periods, populations, units and non-comparability decisions. No Georgia-specific, causal or composite country-safety claim is made.
- **AquaSignal:** official NEA 2021–2025 groundwater report announcement/access lead remains metadata-only; RAR bytes, SHA-256 and data dictionary are not retrieved. The NFA water-only sample denominator is also outstanding.
- **NOEMA-007:** remains active; no new Georgian field data or MHEWS Appendix C country-row join in Run88.
- **INFRA-001:** final read after PR #418 shows Main `protected=false`, 0 repository rulesets. PR #358 is Draft/open and 6 commits ahead / 200 behind Main; 39 open PRs remain, all Draft. Issue #362 final comment 7254427159 records the owner action. No settings changed.
- **Exact-head validation:** PR #415 Quality CI [46251242429](https://github.com/maisuradzee/bibmom/actions/runs/46251242429) passed 1,273 tests (1 MPFR skip). PR #417 Quality CI [46251786356](https://github.com/maisuradzee/bibmom/actions/runs/46251786356) passed 1,281 tests (1 MPFR skip); WRP reproduction [46251786359](https://github.com/maisuradzee/bibmom/actions/runs/46251786359) succeeded. Status-sync PR #418 Quality CI [46252138965](https://github.com/maisuradzee/bibmom/actions/runs/46252138965) passed 1,281 tests (1 MPFR skip); final Main Quality CI [46252198642](https://github.com/maisuradzee/bibmom/actions/runs/46252198642), WRP reproduction [46252198657](https://github.com/maisuradzee/bibmom/actions/runs/46252198657) and Pages deployment [46252198626](https://github.com/maisuradzee/bibmom/actions/runs/46252198626) succeeded.
- **Post-merge verification:** Main Quality CI [46251863448](https://github.com/maisuradzee/bibmom/actions/runs/46251863448) passed 1,281 tests (1 MPFR skip); WRP reproduction [46251863447](https://github.com/maisuradzee/bibmom/actions/runs/46251863447) succeeded; GitHub Pages build and deploy [46251863423](https://github.com/maisuradzee/bibmom/actions/runs/46251863423) succeeded.
- **Publication boundary:** both Run88 research records remain Preliminary. No raw microdata, personal data, exact vulnerable-site coordinates, private utility records, secrets or private backups were added. No new Supabase project or other project's database was used.

Full audit: [Run88](run-audits/2026-11-29-run-88.md).

## NOEMA Run86 — 2026-11-29

## NOEMA Run86 — 2026-11-29

**Starting Main:** `132e697f3f39ef83427a1386766715ae2ca0064c`  
**Feature Main after PRs #410/#411:** `0f0ee5fc2c94f28487e473f8386019913265b11a`  
**Final Main after PR #413:** `35b52584a35eeb146b26f032446b8e017fcf8a5e`  
**Portfolio:** 4 active streams; Run86 catalogue/portfolio sync is in PR #413 (41 Preliminary / 0 Published after merge).

- **AquaSignal / Preliminary NOEMA-2026-046:** NEA's 2024 Annual Report is now an accessible primary source. It reports 72 groundwater points, 394 laboratory samples (142/137/100/15 by analysis category), eight regional totals, 42 nitrate-risk field-study points and two automatic stations added. The 42 points are not confirmed positives; two stations are not the total network. NEA's surface-water 237 points/2,168 samples and 12 monthly Black Sea stations remain separate. Cross-publication match with the UNECE/WHO self-report is not independent measurement verification. The 72 vs 66 wells + 8 springs and surface-water 237 vs 331-point/137-water-body differences remain unreconciled. The 2021–2025 RAR is announced but not retrieved, hashed or inspected; NFA's 2025 XLSX remains not retrieved.
- **NOEMA-007 / Preliminary NOEMA-2026-047:** a synthetic-only accessible warning-to-action contract now keeps human receipt, comprehension and action feasibility denominators separate by channel/language/format. UNDRR's 2023 disability survey (6,342 responses / 132 countries) reports 11% national-plan awareness, 14% subnational, 8% local plans addressing disability needs and 86% no community-level DRR participation. These are global signals, not Georgia-specific estimates. The prototype contains no observed Georgian data, no causal effect and no person-level disability/mobility/migration data.
- **NOEMA-005:** existing frozen summation/OpenMP checks re-ran successfully in PR #410/#411 Quality CI. No new physical CPU experiment was performed; bare-metal x86-64, physical ARM64, NUMA and hardware-counter runs remain outstanding.
- **INFRA-001:** current Main branch object reports `protected=false`; rulesets collection is empty; classic protection detail returns 403 to the integration. PR #358 remains Draft/diverged (Main 151 commits ahead of merge base; PR 6 commits ahead). Open PR count at the final Run86 governance read after PR #413 was 39. Issue #362 comments 7253755405 and 7253818235 record owner actions. No settings were changed.
- **PR #410:** exact head `438acdd753ec1bb33efd501a55986cb8e70190b3`, merged as `0d83c7c9b47d92a86a5bb2b45ce8e22136d2e192`; Quality CI [46247154034](https://github.com/maisuradzee/bibmom/actions/runs/46247154034) passed 1,244 tests (1 MPFR skip); post-merge Main CI [46247384837](https://github.com/maisuradzee/bibmom/actions/runs/46247384837) and Pages deploy [46247384767](https://github.com/maisuradzee/bibmom/actions/runs/46247384767) succeeded.
- **PR #411:** exact head `ef7bc42dfccf1cb0525cd92e7db4d49a95f22945`, merged as `0f0ee5fc2c94f28487e473f8386019913265b11a`; Quality CI [46247427922](https://github.com/maisuradzee/bibmom/actions/runs/46247427922) passed 1,255 tests (1 MPFR skip); post-merge Main CI [46247510198](https://github.com/maisuradzee/bibmom/actions/runs/46247510198) and Pages deploy [46247510239](https://github.com/maisuradzee/bibmom/actions/runs/46247510239) succeeded.
- **Catalogue/portfolio sync:** PR #412 was closed unmerged after its branch-specific runner stalled; PR #413 carried the same tree on a separate branch and merged as `35b52584a35eeb146b26f032446b8e017fcf8a5e`. Exact-head Quality CI [46248475786](https://github.com/maisuradzee/bibmom/actions/runs/46248475786) passed 1,263 tests (1 MPFR skip); WRP cross-format reproduction [46248475753](https://github.com/maisuradzee/bibmom/actions/runs/46248475753) succeeded. Post-merge Main Quality CI [46248547625](https://github.com/maisuradzee/bibmom/actions/runs/46248547625) and Pages deployment [46248547619](https://github.com/maisuradzee/bibmom/actions/runs/46248547619) succeeded. Site build generated 41 Preliminary pages and 0 Published pages.
- **Publication boundary:** both new studies remain Preliminary; Published = 0. No raw samples, respondent microdata, exact coordinates, secrets or private backups were added. No Supabase project or other project's database was used.

Full audit: [Run86](run-audits/2026-11-29-run-86.md).

## NOEMA Run85 — WRP 2025 cross-format reproduction and codebook hardening (2026-11-29)

**Starting Main:** `d7362076f2b53e1caf19c30b64ee9157fc1f5f84`  
**Main after PR #406:** `70be78de875a5330224eb82d1bfbc1630ea9f616`; status-sync PR #407 then merged as final Main `024ceaa6c85a9e88a8d4be70d3dbe2d51b19a99a`
**Post-PR #408 Main:** `d5ab79246084692a1cfeaa32e112d521618ccb19`. Latest compare: Main 142 commits ahead of PR #358; PR #358 6 commits ahead of Main. Open PRs: 39. Issue #362 comment: 7253455620. Branch protection was not re-read.  
**Portfolio:** four active streams; 39 Preliminary / 0 Published.

- **AquaSignal:** PR #406 merged. The pinned WRP 2025 CSV and existing Parquet results match at six decimals (12.957198%) and both reproduce the publisher's 13% separately-rounded WP22443 code-1 + code-3 result. Georgia is n=1,000, 2.771469% exact / 3% rounded. This is self-reported harm, not laboratory contamination, compliance or potability. The CSV carries CC BY-SA 4.0 attribution; only aggregate country rows are committed.
- **NOEMA-007:** the pinned CSV workflow regenerates the existing warning/action aggregate and compares it exactly with the frozen snapshot. This is same-survey reproduction, not a new sample or MHEWS country-level association. Appendix C country rows remain a blocker.
- **Research integrity:** the WRP script now validates response codes against the pinned 2025 data dictionary, keeps DK/refused in the action denominator as unknown, and assigns the water output to existing study NOEMA-2026-006. New tests cover invalid codes, denominator treatment and study-ID consistency.
- **Historical evidence preserved:** a failed first quality run exposed that the shortened portfolio detail had dropped earlier NFA evidence. The full historical detail was restored, retaining 750 planned, 694 combined food/drinking-water, 129 food-only and the explicit “not laboratory” distinction. The 694 and 129 values are not water-only denominators.
- **NOEMA-005:** exact-head Quality CI reproduced existing frozen summation/OpenMP artifacts; no new physical CPU experiment. Bare-metal x86-64 and physical ARM64 remain outstanding.
- **INFRA-001:** PR #358 remains Draft; reciprocal GitHub comparisons show Main has 135 commits not present in PR #358, while PR #358 has 6 commits not present in Main (merge base `4c220f42`). There are 39 open PRs after status-sync PR #407 merged. Branch protection was not re-read in Run85; the last direct Run83 observation was protected=false and rulesets 0. No protection settings changed. Issue #362 received audit comment 7253361760.
- **Exact-head validation:** PR #406 head `a0a1f2e0bcd5586f8d6958158719cd59741f78a2` passed Quality CI (1,230 tests run; 1,229 passed, 1 MPFR skip), pinned CSV cross-format reproduction, independent Parquet reproduction, schema/publication-boundary checks and site build. PR #406 merged as `70be78de875a5330224eb82d1bfbc1630ea9f616`.
- **Post-merge status:** a post-merge Main Quality CI run and Pages deploy job were not independently surfaced in this run. Pages is not marked updated.

Full audit: [Run85](run-audits/2026-11-29-run-85.md).

## NOEMA Run82–83 — 2026-11-29

- **Feature Main after Run83:** `c902b52fbbb777c3d1cbefe2632e9f4b0b933e9b`.
- **Run82 / NOEMA-005:** PR [#402](https://github.com/maisuradzee/bibmom/pull/402) merged. Native C/OpenMP 256 MiB cancellation scan: 60 measured rows across 12 cells; full-state Neumaier serial/tree were exact in 30/30 runs, while naive and Kahan partial sums were exact in 0/30. Four workers ran under a four-CPU-equivalent KVM quota. Effective scan throughput is bytes/wall-time, not DRAM bandwidth. An unsupported last-level-cache comparison was removed because cache size was not recorded.
- **Run83 / NOEMA-007:** PR [#403](https://github.com/maisuradzee/bibmom/pull/403) merged. Added a fail-closed metadata bridge between UNDRR/WMO MHEWS 2026 country-capability counts and LRF WRP 2026 respondent-level warning-action aggregates. The current pair is blocked; no cross-source correlation or causal claim is made. Added Preliminary [NOEMA-2026-044](research/preprints/NOEMA-2026-044-mhews-wrp-cross-level-evidence-bridge-2026-11-29.md).
- **Portfolio:** four active streams; 38 Preliminary records; 0 Published.
- **AquaSignal:** no authorized NEA RAR or NFA XLSX payload was retrieved. The recorded 2027 monitoring-plan submission deadline is 2026-12-01 and had not passed on this review date.
- **Governance:** Main remains `protected=false`, repository rulesets count 0, 39 open PRs; PR #358 remains Draft on stale base SHA `4c220f4208aa43a8075523476a9bc9d185cd2b51`. Issue #362 received a Run83 post-merge re-check.
- **Validation:** PR #402 and #403 exact-head Quality CI passed. Final Main Quality CI [#46237434786](https://github.com/maisuradzee/bibmom/actions/runs/46237434786) and Pages deploy [#46237434808](https://github.com/maisuradzee/bibmom/actions/runs/46237434808) succeeded. Site build generated 38 Preliminary HTML pages and 0 Published pages.
- Full audit: [Run83](docs/run-audits/2026-11-29-run-83.md).

## Run81 — 2026-11-29

Feature Main before status synchronization: `ffb730500056353c71c9f82f11a38f3db1df54c4`.

- NOEMA-005 native OpenMP Run81: 48 cells, 48 warm-ups, 192 measured rows, all 192 exact. Four-vs-one median speedup 3.412× (16 matched comparisons); dynamic/static median ratio 1.073 (dynamic faster 3/8); pairwise-tree/serial median ratio 1.002. One KVM guest only; no bare-metal, ARM64 or DRAM counters.
- NOEMA-007: LRF repository lists the full systematic-review report and briefing (111 studies, 54 countries), but file bytes/study-level tables were not retrieved. Kotani et al. FAR/MER values are prefecture-level and assigned to municipalities under three assumptions; no causal or municipality-specific claim is made.
- AquaSignal: no new authorised NEA RAR or NFA XLSX payload; the 2027 plan deadline recorded in the project is 2026-12-01 and had not passed on 2026-11-29.
- INFRA-001: Main `protected=false`, rulesets 0, 40 open PRs, PR #358 still Draft on an old base; Issue #362 remains open. No protection setting changed.
- Portfolio: 4 active streams, 36 Preliminary, 0 Published.
- Research PRs #397–#399 and their exact-head Quality CI passed. Main Quality CI #46234374564 and Pages deploy #46234374587 succeeded.
- Full audit: [Run81](run-audits/2026-11-29-run-81.md).

## NOEMA Run79 — NFA workbook provenance and FP068 beneficiary-target crosswalk

## Run80 — 2026-11-29

Feature Main before this portfolio synchronization: `312a21de3453cf194ca43e2b2cc27159f1f16ca5`.

- Two streams received substantive work: NOEMA-005 native OpenMP Run80 and NOEMA-007 transactional aggregate-release ledger.
- Run80 Neumaier full-state result: 40/40 exact measured cases; Kahan partials 15/40; naive partials 10/40. Single managed KVM guest; no physical-host replication.
- NOEMA-007 ledger: six synthetic tests passed, including eight concurrent submissions yielding one commit and seven blocks. Not DP, not production, independent privacy review pending.
- AquaSignal: 1 December 2026 plan deadline had not passed; no submission/non-submission claim is made. NEA RAR and NFA XLSX payloads remain unverified.
- INFRA-001: Main `protected=false`, rulesets count 0, Issue #362 open, PR #358 Draft and stale.
- Catalogue after this synchronization: 34 Preliminary, 0 Published. Four portfolio streams remain active; INFRA-001 is blocked on owner/security actions.
- Main after PR #395 passed Quality CI (1,197 passed, 1 MPFR skip) and Pages build/deploy. This status update is in PR #396 and requires its own exact-head checks.

See [Run80 audit](run-audits/2026-11-29-run-80.md).


**Date:** 2026-11-29  
**Starting Main:** 2c0b5cdd21d898f845773bad072498e763ff8ef0  
**Main after feature PRs #391–#392:** 085ade96aea08f99ae0371689e1c63d0a9019f3c  
**Portfolio:** 4 active streams; 32 catalogue entries; 32 Preliminary / 0 Published.

- **AquaSignal:** NFA 2025 violations page and XLSX link resolved, but no workbook bytes were obtained. Browser reader returned HTTP 400 for the XLSX content type; the container failed local DNS before connection. No SHA, worksheet inventory or drinking-water denominator; do not infer NFA server outage. PR #392 merged after exact-head CI.
- **NOEMA-007:** UNDP's up-to-1.7M direct-benefit aim and GCF's 3.7M anticipated-resilience metric are different, non-comparable targets. GCF page body returned 403; metadata only. LORTA baseline n=2,103 (1,065 treatment / 1,038 control) and July 2027 endline remain evaluation design/timeline facts, not impact results. PR #391 merged after exact-head CI.
- **NOEMA-005:** frozen Run75 artifact reproduced. Runtime audit: KVM x86-64, five visible CPUs, four CPU-equivalent quota, 4 GiB memory, one NUMA node, GCC 14.2.0. No new timing run, bare-metal or ARM64 replication.
- **INFRA-001:** rulesets API returned empty array; classic branch-protection detail returned 403 to the integration. PR #358 remains Draft on old base; Issue #362 updated for owner action. No independent security review or clean-host restore proof.
- **Exact-head CI:** PR #391 [46224108650](https://github.com/maisuradzee/bibmom/actions/runs/46224108650) passed 1,189 tests / 1 skipped; PR #392 [46224225888](https://github.com/maisuradzee/bibmom/actions/runs/46224225888) passed 1,190 / 1 skipped. Both reproduced frozen Run75 and passed their applicable schema/publication-boundary/site-build checks.
- **Main after PR #391:** Quality CI [46224197416](https://github.com/maisuradzee/bibmom/actions/runs/46224197416) and Pages [46224197441](https://github.com/maisuradzee/bibmom/actions/runs/46224197441) succeeded for SHA 9bbd3d793743c7b6e3a86ae0c1e8f80307cac3db.
- **Main after PR #392:** Quality CI [46224289504](https://github.com/maisuradzee/bibmom/actions/runs/46224289504) and Pages [46224289534](https://github.com/maisuradzee/bibmom/actions/runs/46224289534) succeeded for SHA 085ade96aea08f99ae0371689e1c63d0a9019f3c.

Full record: [Run79 audit](run-audits/2026-11-29-run-79.md).
---
## NOEMA Run 78 — current portfolio and evidence gates

**Date:** 2026-11-29  
**Latest verified research Main before this status-sync PR:** 5a6f987bb4723bf1de75ec94dda0b3d3895716fe  
**Portfolio:** 4 active streams; 32 Preliminary / 0 Published.

- **AquaSignal / NOEMA-2026-006:** NFA's official 2026 programme specifies 550 base drinking-water samples plus approximately 200 additional packaged-water samples (750 planned). No actual execution counts were retrieved; the new ledger blocks use of 750 as an analyte/matrix denominator. Decree №447/2026 Article 3(2)(a) sets the 2027 state water-monitoring plan submission-to-Minister deadline at 1 December. As of 29 November it is upcoming; no submission receipt was verified in the sources checked, and no breach is inferred.
- **NOEMA-007 / NOEMA-2026-037:** NEA reports 28 monitored landslide bodies and 22 server-integrated systems; UNDP reports 11 landslide-prone locations and 150 mixed observation stations. Units, definitions and periods differ, so no trend is inferred. UNDP says MHDRIS is deployed at EMS but a public data-sharing protocol still needs agreement. The evidence crosswalk distinguishes monitoring, integration, dissemination capability, warning issuance, delivery, receipt, protective action and impact.
- **NOEMA-005:** frozen Run75 KVM/OpenMP reproduction passed in PR #386/#387 exact-head CI and Main after PR #386. No new physical-host run; bare-metal x86-64 and physical ARM64 remain open. MPFR development library remains unavailable in CI (one skipped test).
- **INFRA-001:** rulesets endpoint returned an empty array; classic branch-protection detail returned 403 to the integration. The 403 does not prove the classic protection state. Issue #362 remains open. PR #358 remains Draft and based on old Main SHA 4c220f4208aa43a8075523476a9bc9d185cd2b51; no independent security review; not merged.
- **Evidence classification:** synthetic unit tests in NOEMA-2026-024/037/038 are explicitly labelled software validation, not REPRODUCED RESULT; no real-world reproduction is claimed without frozen input/output hashes and environment metadata.
- **Exact-head validation:** PR #386 [CI 46220444930](https://github.com/maisuradzee/bibmom/actions/runs/46220444930) passed 1,173 tests / 1 skipped; PR #387 [CI 46220684669](https://github.com/maisuradzee/bibmom/actions/runs/46220684669) passed 1,188 tests / 1 skipped. Both reproduced frozen Run75 results and passed catalogue/schema/publication-boundary checks.
- **Main/Pages:** after PR #386, Main Quality CI [46220526823](https://github.com/maisuradzee/bibmom/actions/runs/46220526823) and Pages [46220526803](https://github.com/maisuradzee/bibmom/actions/runs/46220526803) succeeded for SHA 11143974713c9c5f683f86683dc242d2bd6e69f0. After PR #387, Main Quality CI [46220769900](https://github.com/maisuradzee/bibmom/actions/runs/46220769900) passed 1,188 tests / 1 skipped and GitHub Pages [46220769915](https://github.com/maisuradzee/bibmom/actions/runs/46220769915) deployed successfully for SHA `5a6f987bb4723bf1de75ec94dda0b3d3895716fe`.

Full record: [Run78 audit](run-audits/2026-11-29-run-78.md).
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

## NOEMA — Run 63: censored chemical results and survey-estimand boundaries

**Date:** 2026-11-28  
**Starting Main:** 5e2fe7fae779cb3746af92875dc4078b2a5b324f  
**Final Main after research merges:** 376114c1de6bac25ddfda66365f59e1ea86a5543  
**Active streams reviewed:** 4  
**Catalogue:** 16 Preliminary / 0 Published  
**New independent streams:** 0

- **AquaSignal / NOEMA-2026-019:** added a closed schema and fail-closed chemical measurement model. It preserves quantified, estimated, less-than, greater-than and rejected qualifiers, reporting-limit type/value and QA/QC. Censored results are not replaced by zero; basic series comparison fails closed on incompatible matrix/analyte/unit/method/version/laboratory/reporting-limit metadata. The v1 schema stores one limit only, so interval-estimated results requiring both detection and quantitation thresholds remain on hold pending a multi-limit schema. Microbial enumeration is excluded. Synthetic tests only; no Georgian sample-level data.
- **NOEMA-007 / NOEMA-2026-020:** derived event-level survey ratios are labelled unweighted observed-sample fractions; population-estimate permission remains false without weights, strata/PSU, nonresponse adjustment and design variance. Endpoint delivery remains endpoint telemetry, not people reached. The WRP 2025 warning-channel base (24,249) and warned ability-to-act base (16,996) are distinct; 995 impacted adults were not asked the channel items. Synthetic tests only.
- **PR #331** merged as 632f419e7a532831a119f9b1fddf8bde7b763b92; exact-head CI [46164896794](https://github.com/maisuradzee/bibmom/actions/runs/46164896794) passed 964 tests; site build: 15 Preliminary / 0 Published.
- **PR #333** merged as 376114c1de6bac25ddfda66365f59e1ea86a5543; exact-head CI [46165169735](https://github.com/maisuradzee/bibmom/actions/runs/46165169735) passed 969 tests; site build: 16 Preliminary / 0 Published.
- **PR #332** was closed as superseded by #333 after its stale-base branch failed research-index validation. Its branch/history were retained.
- The NEA announcement dated 2026-11-26 links the official 2021–2025 groundwater RAR and field methodology. The direct link was re-opened; the web reader rejected the binary application/octet-stream payload and the alternate container download failed. No bytes, SHA-256 or internal archive contents are verified.
- The consolidated Water Resources Management Law, Article 37(2)(b)(e), sets a separate **2027-09-01** ministerial milestone to identify groundwater nitrate-polluted/at-risk areas and define nitrate-vulnerable zones. No designation or breach is inferred; the approved methodology and official zone evidence remain outstanding.
- Government Decree №447/2026, Article 3(2)(a), requires the NEA to submit the annual State Water Resources Monitoring Plan to the Minister by 1 December. As of 2026-11-28 this deadline is still upcoming. Submission, approval, public release and execution are separate evidence states; no breach is inferred. Article 4 requires representative/risk-based monitoring and standardized methods supporting time comparability; Articles 5–6 define monitoring programmes and modes.
- **NOEMA-005:** no new bare-metal x86-64/ARM64 experiment. **INFRA-001:** no new production external trust anchor or clean-host restore; independent security review remains required.
- PR site build and publication-boundary checks passed. **Main post-merge push CI and GitHub Pages deployment are not independently verified in this run.**

No private coordinates, household identities, sample-level health data, credentials, signing keys or private backup payloads were added. No Supabase project was created and no other project's database was used.

See [Run 63 audit](docs/run-audits/2026-11-28-run-63.md).

## NOEMA — Run 62: small-supply evidence routing and MHEWS provenance validation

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


## NOEMA — Run 61: source-scope reinspection and INFRA preflight hardening

**Date:** 2026-11-28  
**Starting Main:** `c83e530d4330c21166bc230e8eb645dcf0e1fe51`  
**Active streams reviewed:** 4  
**Catalogue:** 12 Preliminary / 0 Published  
**New streams:** 0

### Work completed

- **AquaSignal:** independently reopened the official NEA 2025 annual-report PDF. Confirmed groundwater 124 = 74 routine + 50 field-instrumental points; 74 laboratory points; 681 analysis-group counts; nitrate field points 30 springs + 19 boreholes + 1 household well; surface-water 238 points / 2,571 samples / 73 parameter-coverage points. The 73 count belongs to surface water (p. 13), not groundwater. The nitrate column is `საყოფაცხოვრებო ჭა` (household well), not `საკონტროლო ჭა` (control well). Arithmetic checks reconcile all regional rows and columns. No sample-level concentrations, laboratory confirmation or vulnerable-zone designation are reported by these tables.
- **AquaSignal / NOEMA-2026-016:** rechecked NFA's official 2023 release and the Public Defender's 2025 report. NFA's 624 and rounded 12% are for combined food and drinking-water samples (>5,000), not water-only. The 520/850 drinking-water figures are planned allocations, not completed samples. No water-only prevalence is calculated.
- **INFRA-001:** created current-Main Draft PR [#323](https://github.com/maisuradzee/bibmom/pull/323), adding legacy encrypted RSA PEM-header detection and fail-closed handling of tracked symlinks to the Run 60 CI contract/scanner. Exact-head Quality CI [46156943630](https://github.com/maisuradzee/bibmom/actions/runs/46156943630) passed 942 tests with one MPFR-dependent skip. Scanner: 501 tracked UTF-8 text files scanned, 3 binary/non-UTF-8 skipped, zero configured findings. PR remains Draft pending independent security review.
- **NOEMA-005:** no new physical CPU experiment. Existing frozen CPU-thread reports and simulations passed CI.
- **NOEMA-007:** no new privacy-approved Georgian warning-event/after-action data; no new operational-effectiveness claim.

### Four-stream portfolio review

| Stream | Status | Next step |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active / Preliminary | Obtain official NEA RAR bytes and authorized sample dictionary; after 2026-12-01 separately verify 2027 plan submission, approval and publication |
| NOEMA-005 | Active / Preliminary | Bare-metal x86-64/ARM64, alternative reductions, native RSS and DRAM counters |
| NOEMA-007 | Active / Preliminary | Privacy-approved Georgian warning-event/after-action data with stage-specific denominators |
| INFRA-001 | Active / Engineering | Independent security review, external trust anchor, encrypted off-host backup and clean-host restore |

No fifth stream was added. No research was promoted to Published.

### CI and deployment

- PR #316 exact-head Quality CI [46155369320](https://github.com/maisuradzee/bibmom/actions/runs/46155369320): SUCCESS.
- Starting Main Quality CI [46155436556](https://github.com/maisuradzee/bibmom/actions/runs/46155436556): SUCCESS on `c83e530d4330c21166bc230e8eb645dcf0e1fe51`. Post-PR #318 Main Quality CI [46156342498](https://github.com/maisuradzee/bibmom/actions/runs/46156342498) and Pages deployment [46156342512](https://github.com/maisuradzee/bibmom/actions/runs/46156342512) succeeded on `34df60f181da4558c02d7c96d767dff1138bb61b`. Post-PR #322 Main is `0938ea8e81280486cf8d891741f3bb274a5a500e`; Main Quality CI [46156865205](https://github.com/maisuradzee/bibmom/actions/runs/46156865205) and Pages deployment [46156865191](https://github.com/maisuradzee/bibmom/actions/runs/46156865191) succeeded. PR #324 merged the final status sync as `933a5d8afb734b77529ebcf7b0b7c0a3dbf1a341`; Main Quality CI [46157174875](https://github.com/maisuradzee/bibmom/actions/runs/46157174875) and Pages deployment [46157174866](https://github.com/maisuradzee/bibmom/actions/runs/46157174866) succeeded. PR #325 merged the final link correction as `c59baec4f682a81e9cc7b66b15ea977eff7aec00`; Main Quality CI [46157372034](https://github.com/maisuradzee/bibmom/actions/runs/46157372034) and Pages deployment [46157372087](https://github.com/maisuradzee/bibmom/actions/runs/46157372087) succeeded. The earlier PR #320 deployment initially returned HTTP 502, then succeeded after a deploy-job retry.
- Starting Main Pages deployment [46155436538](https://github.com/maisuradzee/bibmom/actions/runs/46155436538): SUCCESS on `c83e530d4330c21166bc230e8eb645dcf0e1fe51`.
- PR #323 exact-head Quality CI [46156943630](https://github.com/maisuradzee/bibmom/actions/runs/46156943630): SUCCESS; remains Draft.

### Limitations and safety

The NEA PDF was inspected through the public document reader, but raw bytes were not available for SHA-256. The separate 2021–2025 groundwater RAR remains uninspected. No household coordinates, private-well data, sample-level personal/health records, credentials, private keys or backup payloads were added. No Supabase project or other project's database was created or used.

### Next priorities

1. After 2026-12-01, separately verify the 2027 monitoring plan's submission, ministerial approval and public release.
2. Obtain the NEA RAR and NFA XLSX through authorized routes; hash raw bytes before extraction.
3. Complete independent security review of PR #323 before merge; keep it Draft until review is complete.
4. Obtain bare-metal x86-64/ARM64 NOEMA-005 measurements and privacy-approved Georgian warning-event data for NOEMA-007.

[Run 61 full audit](docs/run-audits/2026-11-28-run-61.md)

---

## NOEMA — Run 58: AquaSignal aggregate audit and INFRA CI/secret-scan hardening

**Date:** 2026-11-28  
**Starting Main:** `f1924abccb8d184a86758c5c54560f56f5912588`  
**Active streams reviewed:** 4  
**Catalogue:** 11 Preliminary / 0 Published  
**New streams:** 0

### Work completed

#### AquaSignal — NEA 2025 groundwater coverage

Draft PR [#306](https://github.com/maisuradzee/bibmom/pull/306) refreshes stale PR #144 onto current Main. It adds a public aggregate snapshot, closed JSON Schema, regional-table validator and mutation tests. The NEA 2025 annual report describes 124 combined groundwater points (74 routine hydrogeological monitoring + 50 field-instrumental study points), 2 new automatic stations, 74 laboratory-sampling points and 681 analysis-group counts, 73 surface-water parameter-coverage points, and a separate 50-point nitrate field table (30 springs, 19 boreholes, 1 household well). The source term “საყოფაცხოვრებო ჭა” is recorded as **household well**.

The eight laboratory regional rows and five nitrate regional rows are checked independently. The 124/74/50 groundwater and 238/2571/73 surface-water frames remain separate because unique-site overlap is not reported. The nitrate table is field-instrumental coverage only; it contains no sample-level nitrate concentrations, laboratory confirmation or final vulnerable-zone designation. The PDF was inspected through the browser reader; raw bytes were not obtained and SHA-256 is **NOT_COMPUTED**. The separate 2021–2025 groundwater RAR announced on 2026-11-26 remains uninspected.

PR #306 exact-head CI [46144520244](https://github.com/maisuradzee/bibmom/actions/runs/46144520244) passed **911 tests / 1 skipped**; draft validation, research index, frozen reproductions, site build and publication-boundary checks succeeded. Site build reported 0 Published / 11 Preliminary. PR remains Draft pending independent hydrogeological, laboratory and statistical review; not merged.

#### INFRA-001 — CI command and public credential preflight

Draft PR [#307](https://github.com/maisuradzee/bibmom/pull/307) is a clean-current-Main replacement for stale PR #304. It pins all named CI step bodies and adds a tracked UTF-8 text credential scanner. Run 58 self-audit fixes cover encrypted PKCS#8 keys with short final base64 lines and placeholder-looking URL credentials on non-example hosts.

PR #307 exact-head CI [46144710939](https://github.com/maisuradzee/bibmom/actions/runs/46144710939) passed **891 tests / 1 skipped**. The command contract matched all named step bodies; the scanner checked 475 tracked UTF-8 text files, skipped 3 binary/non-UTF-8 files and found no configured patterns. It remains pattern-based, does not scan Git history and is not proof that the repository is secret-free. The manifest/validator share the same public repository and are not an independent trust anchor. PR remains Draft pending independent security review; not merged.

Stale PRs #144 and #304 were closed as superseded; their commits remain in history and were not merged.

#### NOEMA-005

No new physical CPU experiment was run. Existing 330-case parallel-reduction simulation and frozen summaries passed in PR #306 CI. Existing 96-case real-thread summary with 288 timed runs passed in PR #307 CI. These are frozen-result checks, not new hardware measurements. Physical x86-64/ARM64, RSS and DRAM-counter work remains blocked on suitable hardware/access.

#### NOEMA-007

No new authorized Georgian warning-event or after-action dataset was obtained. Existing WRP 2025 and WRP 2026 action-enabler frozen reproductions passed in PR #306 CI. Operational delivery, comprehension, feasible action and after-action effectiveness remain unmeasured.

### Four-stream portfolio review

| Stream | Status | Run 58 blocker / next step |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active / Preliminary | Obtain the 2021–2025 RAR and authorized sample-level dictionary/export; after 2026-12-01 separately verify 2027 plan submission, approval and publication |
| NOEMA-005 | Active / Preliminary | Physical x86-64/ARM64, Pairwise/Binned/Exact methods, RSS/native memory and DRAM counters |
| NOEMA-007 | Active / Preliminary | Privacy-approved warning-event and after-action data with stage-specific denominators |
| INFRA-001 | Active / Engineering | Independent security review; external rollback-resistant trust anchor, encrypted off-host backup and clean-host restore |

No fifth stream was added. Catalogue remains 11 Preliminary / 0 Published. No private coordinates, person-level records, health data, credentials or restricted archive payloads were added. No Supabase project or other project database was created or used.

### Merge and deployment status

Main remains `f1924abccb8d184a86758c5c54560f56f5912588`. PR #306 and #307 have exact-head Quality CI success and are mergeable, but both remain Draft and unmerged pending independent review. No post-merge Main CI or Pages deployment is claimed. No direct commit to Main was made.

### Next priorities

1. AquaSignal: authorized RAR retrieval, archive inventory and SHA-256 after raw bytes are obtained; request the station/sample dictionary and permitted data export.
2. AquaSignal: after 2026-12-01, verify 2027 monitoring-plan submission, ministerial approval and public release separately.
3. INFRA-001: independent security review of PR #307.
4. NOEMA-005: physical x86-64/ARM64 benchmark with alternative algorithms, RSS and DRAM counters.
5. NOEMA-007: authorized event-stage and after-action aggregates.

## NOEMA — Run 57: frozen benchmark cell-matrix guard and CI command/credential preflight

**Date:** 2026-11-28  
**Starting Main:** 7fd05067097581c516ec944635ffc60f06d1fe2a  
**Main after NOEMA-005 PR #302:** a3e17a3169eb59cdbc85656d8be4dfec8d5f900c  
**Active streams reviewed:** 4  
**Catalogue:** 11 Preliminary / 0 Published  
**New streams:** 0

### Work completed

#### NOEMA-005 — exact Experiment 002 cell matrix

Merged [PR #302](https://github.com/maisuradzee/bibmom/pull/302).

- The frozen verifier now requires the exact six runner/architecture/runtime cells, unique cell IDs, 64 configurations and 192 measured runs per cell, and 48 measured runs per method.
- Correctness and diagnostic counters are bounded; speedup summaries must be finite, positive, ordered and consistent with the count of configurations beating the matching serial baseline.
- Mutation tests preserve global totals while corrupting one cell, proving that aggregate totals cannot conceal per-cell substitution.
- No benchmark values or artifacts changed. This is not a new physical-device experiment, RSS measurement or DRAM-counter result.
- Exact-head Quality CI [46139381431](https://github.com/maisuradzee/bibmom/actions/runs/46139381431): 878 passed, 1 skipped. GitHub reported mergeable=true; PR merged at Main SHA a3e17a3169eb59cdbc85656d8be4dfec8d5f900c.

#### INFRA-001 — CI command identity and public credential preflight

Current-Main Draft [PR #304](https://github.com/maisuradzee/bibmom/pull/304).

- Adds an exact-body contract for all 50 named steps in the CI workflow; the contract covers each step's command/action and other body fields, not only its display name.
- Adds regression tests for no-op replacement, changed body, duplicate, unlisted and unnamed steps.
- Adds a tracked UTF-8 text preflight for common provider token formats, complete private-key blocks, credential assignments, URL user-info, sensitive query/fragment names and credential-like path segments. Findings contain path, line and rule only; matched values are never printed.
- Exact current head d7ad3491132fe401e9a25e35f21c960fe1e2ae40, base a3e17a3169eb59cdbc85656d8be4dfec8d5f900c; Quality CI [46139730927](https://github.com/maisuradzee/bibmom/actions/runs/46139730927) succeeded: 889 passed, 1 skipped. The scanner inspected 474 tracked UTF-8 files, skipped 3 binary/non-UTF-8 files and reported no findings.
- PR #304 remains Draft pending independent security review. The manifest and validator are in the same public repository; this is a regression/review guard, not a signed trust anchor. The scanner is pattern-based, does not scan Git history and is not proof that no secret exists. No external high-water service, encrypted offsite backup, production key custody or clean-host restore is claimed.

PR #303 was closed as superseded without merge. Older CI recovery PR #291 remains unmerged and needs a current-Main review before any recovery-workflow integration.

#### AquaSignal — no new source payload

- The Decree №447 annual-plan submission-to-Minister deadline remains 2026-12-01 and had not passed on 2026-11-28.
- No new 2027 plan bytes, submission receipt, ministerial approval, official NEA RAR bytes or procurement acceptance act were obtained.
- The existing source-uninspected state remains; no non-submission, breach, water-quality or legal-compliance conclusion is inferred.

#### NOEMA-007 — no new operational dataset

- No authorized Georgian warning-event/after-action aggregates, stage-specific denominators or WRP survey-design variance/replicate-weight documentation were obtained.
- Existing 51/29/20 aggregate derivation remains a transformation of rounded global aggregates, not raw microdata, a causal result or a Georgia estimate.

### Portfolio status

| Stream | Status | Run 57 result / blocker |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active | 2026-12-01 plan deadline is upcoming; official plan, receipt, approval and annex bytes remain unverified. |
| NOEMA-005 | Active | PR #302 merged; next is physical x86-64/ARM64, representative workloads, 20+ measured repetitions, RSS/native allocation and DRAM/CPU counters. |
| NOEMA-007 | Active | No authorized Georgian warning-event dataset or survey design variance documentation. |
| INFRA-001 | Active | PR #304 Draft, exact-head CI passed; independent security review remains mandatory before merge. External trust anchor, encryption, retention and clean-host restore remain unimplemented. |

No fifth stream added. Catalogue remains 11 Preliminary / 0 Published.

### Main, CI, deployment and safety

- PR #302 exact-head Quality CI [46139381431](https://github.com/maisuradzee/bibmom/actions/runs/46139381431): SUCCESS, 878 passed, 1 skipped.
- PR #304 exact-head Quality CI [46139730927](https://github.com/maisuradzee/bibmom/actions/runs/46139730927): SUCCESS, 889 passed, 1 skipped.
- PR #304 is not merged.
- Post-merge Main Quality CI and Pages deployment for the PR #302 merge commit were not independently verified in this run. PR-level site build and publication-boundary checks passed; Pages is not described as updated.
- No new Supabase project was created and no other project's database was used. No private well coordinates, personal sampling records, WRP microdata, credentials, keys or restricted source payloads were added.

### Next priorities

1. Obtain independent security review for PR #304; do not merge solely on CI success.
2. After 2026-12-01, verify AquaSignal plan submission, ministerial approval and public release separately; obtain official annex/RAR bytes through an authorized route and hash before inspection.
3. NOEMA-005: run physical x86-64/ARM64 experiments only when hardware is available; compare Pairwise/Binned/Exact alternatives and capture RSS/native allocation and hardware DRAM counters.
4. NOEMA-007: obtain authorized Georgian warning-event/after-action aggregates and WRP survey design variance/replicate weights.
5. INFRA-001: after review, implement independent external monotonic high-water trust, encrypted off-host artifact lifecycle, retention verification and clean-host restore.

## NOEMA — Run 56: Decree 447 plan readiness and warning-to-action composition

**Date:** 2026-11-28  
**Starting Main:** `cfa02bc52ea467b8f00bcd72266bdcefe07b2eda`  
**Run 55 documentation sync:** `591f092a2f35dc151e359d53d47bbf9baccb7d2d`  
**AquaSignal research merge:** `0c2491e0f69f3049752eb634d6ce164ecd00d2d1`  
**Final research Main before this status update:** `88ff7ec9bf66eb6cf52087f8f2561f0ace866743`  
**Active streams reviewed:** 4  
**Catalogue:** 11 Preliminary / 0 Published  
**New streams:** 0

### Work completed

#### AquaSignal — NOEMA-2026-014: Decree №447 plan evidence intake

Merged [PR #297](https://github.com/maisuradzee/bibmom/pull/297), rebased after the Run 55 status merge.

- Added `noema_core/monitoring_plan_readiness.py`, a closed JSON intake schema, frozen current-state record, preliminary note and 10 deterministic tests.
- Keeps plan retrieval/inspection, SHA-256, submission to the Minister, ministerial approval, annex inspection and actual monitoring as distinct evidence states.
- Checks the five Article 5 programme categories, three Article 6 monitoring modes and selected Article 4 documentary requirements.
- Requires verified abstraction-data water-balance evidence before a claimed groundwater quantitative-status assessment.
- Output states are only `NOT_ASSESSABLE_SOURCE_UNINSPECTED`, `DOCUMENTARY_GAPS` and `READY_FOR_INDEPENDENT_REVIEW`. No legal-compliance or drinking-water safety verdict is emitted.
- **Current evidence:** the 2027 plan, submission receipt, ministerial approval and official Annex 1/2 bytes are not retrieved. Frozen status is `NOT_ASSESSABLE_SOURCE_UNINSPECTED`. The 2026-12-01 submission deadline is still upcoming as of this run; no non-submission or breach is inferred.
- Exact-head CI [run 46137343181](https://github.com/maisuradzee/bibmom/actions/runs/46137343181): **868 passed, 1 skipped**; all validation, research-index, schema, site-build and publication-boundary steps succeeded.

#### NOEMA-007 — NOEMA-2026-015: per-100 warning-to-action composition

Merged [PR #298](https://github.com/maisuradzee/bibmom/pull/298), rebased on top of AquaSignal PR #297.

- Frozen PROJWT-weighted aggregates: 80.0% warning receipt and 63.8% ability to act among warned respondents.
- Decimal arithmetic yields approximate mutually exclusive shares per 100 disaster-impacted adults: **51.0 warned and able; 29.0 warned but unable; 20.0 not warned**.
- Rounded components sum to 100.0 and agree with the UNDRR 2026-10-13 51/29/20 graphic after whole-percent rounding.
- This is a derivation from already rounded aggregate estimates, not raw-microdata reanalysis, a new survey, a causal effect, or a Georgia national estimate. No design-based confidence intervals were calculated.
- Exact-head CI [run 46137454685](https://github.com/maisuradzee/bibmom/actions/runs/46137454685): **874 passed, 1 skipped**; all validation and publication-boundary steps succeeded.

#### INFRA-001 — static security review of Draft PR #291

PR #291 remains Draft and is not merged. Static review of the v3 branch found two issues that must be addressed before an independent security review can close:

1. `validate_ci_workflow_contract.py` verifies required step IDs, `continue-on-error`, summary-gate placement and manifest equality, but does not bind each validation ID to its actual `run`/ `uses` command. Replacing a validator command with a successful no-op while retaining its ID can evade the current manifest contract and be counted as success by the aggregate gate. Add a versioned expected-command/step fingerprint contract and a regression test.
2. `_safe_public_source_url` inspects only URLs in explicit Sources sections and detects credential-like parameter names in query/fragment. It does not detect arbitrary secret values or opaque credential-like path segments and is not a full repository secret scanner. Keep the documented no-fetch/no-DNS boundary, add a dedicated secret scan, and retain independent review.

No CI recovery change was merged. No production external trust anchor, anti-rollback, encrypted staging or clean-host restore is claimed.

#### NOEMA-005 and remaining portfolio review

- No new physical x86-64/ARM64 device was available; no new hardware benchmark, RSS/native-memory or DRAM-counter result is claimed.
- Run 55's six hosted artifact cells, 384 configurations and 1,152 measured repetitions remain the latest independent artifact reproduction. No hosted threaded configuration beat its matching serial wall-time baseline (0/384).
- NOEMA-007's Georgian operational warning/after-action dataset remains unavailable. The new 51/29/20 composition is global descriptive context only.

### Portfolio status

| Stream | Status | Next step / blocker |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active | After 2026-12-01, retrieve and hash the 2027 plan, submission receipt, approval instrument and Annexes 1/2; independently review the Article 4-7 crosswalk. |
| NOEMA-005 | Active | Physical x86-64/ARM64, 20+ repetitions, representative workloads, RSS/native allocation and DRAM/CPU counters. |
| NOEMA-007 | Active | Obtain survey-design variance documentation/replicate weights and privacy-approved Georgian warning-event/after-action aggregates. |
| INFRA-001 | Active | Fix command-identity and secret-scanning gaps in Draft PR #291; obtain independent security review; then test encrypted staging, external trust anchor/anti-rollback and clean-host restore. |

Catalogue: **11 Preliminary / 0 Published**. No fifth stream added.

### Main, CI, deployment and safety

- PR #297 merged at Main SHA `0c2491e0f69f3049752eb634d6ce164ecd00d2d1`.
- PR #298 merged at Main SHA `88ff7ec9bf66eb6cf52087f8f2561f0ace866743`.
- GitHub Pages build and deployment for final research Main [run 46137522563](https://github.com/maisuradzee/bibmom/actions/runs/46137522563) succeeded.
- Post-merge Main Quality CI [run 46137682863](https://github.com/maisuradzee/bibmom/actions/runs/46137682863) succeeded: **874 passed, 1 skipped**; site build reported 0 Published / 11 Preliminary. GitHub Pages deployment [run 46137682856](https://github.com/maisuradzee/bibmom/actions/runs/46137682856) succeeded for Main SHA `ebf8e50a49f46ae3c03e2ba255f61ce582cc008a`.
- No new Supabase project was created and no other project's database was used.
- No raw WRP microdata, respondent identifiers, private well coordinates, sample-level water observations, credentials or secrets were added.

### Next run priorities

1. After 2026-12-01, verify the Georgian 2027 plan's submission, ministerial approval and public release separately.
2. Obtain official NEA report/methodology archive bytes and Annex 1/2; hash before inspecting.
3. Obtain WRP survey-design variance documentation or replicate weights before any confidence interval.
4. Conduct physical NOEMA-005 x86-64/ARM64 experiments with at least 20 measured repetitions and memory/DRAM counters.
5. Fix the two INFRA-001 static-review findings, then obtain independent security review before merge.
6. Seek authorized Georgian warning-event and after-action aggregates with stage-specific denominators.

## NOEMA — Run 55: research reproduction, source-access audit and CI resilience

**Date:** 2026-11-28  
**Starting Main:** `3a30d172be78e0b286374acd141fbcb7e9e05d26`  
**Main after research merges (before this documentation-only update):** `cfa02bc52ea467b8f00bcd72266bdcefe07b2eda`  
**Active streams reviewed:** 4  
**Catalogue:** 9 Preliminary / 0 Published  
**New streams:** 0

### Work completed

#### NOEMA-007 — warning action-enabler subgroup semantics

Merged [PR #285](https://github.com/maisuradzee/bibmom/pull/285) and [PR #292](https://github.com/maisuradzee/bibmom/pull/292).

- The WRP `CountryIncomeLevel` variable is the World Bank country-income classification at fieldwork (FY2024-25), not respondent or household personal income.
- Derived unadjusted differences from frozen PROJWT-weighted point estimates: 3 vs 1 warning channel +26.7 pp; both household plan + personal agency vs neither +56.4 pp; upper-middle vs low country-income group +27.5 pp; high vs lower-middle +24.0 pp.
- No design-based confidence intervals, effective subgroup sample sizes or causal effects were computed. These are descriptive prioritisation signals only.
- The public catalogue entry is version 1.2. Study remains Preliminary.

#### NOEMA-005 — Experiment 002 independent artifact reproduction

Merged [PR #288](https://github.com/maisuradzee/bibmom/pull/288).

- Six GitHub-hosted runner/runtime cells: x86-64 Ubuntu, ARM64 Ubuntu and ARM64 macOS, each GIL-enabled and free-threaded.
- 384 configurations / 1,152 measured runs (one warm-up, three measured repetitions).
- Run 55 independently downloaded six public artifact ZIPs and verified 6/6 ZIP SHA-256 plus 6/6 embedded JSON SHA-256.
- Recomputed all per-cell correctness, matching-serial speedup, median CPU/wall threshold counts and scalar-partial failure topology; every per-cell metric matched the frozen summary.
- Full Neumaier `(sum, correction)` state: 288/288 correctly rounded; scalar Neumaier: 252/288; worker-local `math.fsum` scalar partials: 252/288; naive scalar: 0/288.
- No threaded configuration beat its matching serial baseline (0/384). Free-threaded CPU/wall ratios show concurrent CPU use in some configurations, not wall-time speedup.
- All six legacy artifact lists were independently checked and empty after cleanup; raw native thread IDs and detailed platform build strings were absent.

**Limits:** all cells are hosted virtual runners; the workload is synthetic/cancellation-heavy; only three measured repetitions; no user-owned physical-device replication, representative scientific workload, RSS/native allocation, DRAM bandwidth, CPU-frequency or context-switch counters. Study remains Preliminary.

#### AquaSignal — source-access and statutory-deadline audit

Merged [PR #290](https://github.com/maisuradzee/bibmom/pull/290).

- The NEA's official 2026-11-26 announcement links the 2021-2025 groundwater report and nitrate-risk field methodology. The official RAR URL resolved, but the payload was served as `application/octet-stream`; this execution environment could not retrieve the bytes. No SHA-256 or annex content is claimed.
- The Folketing MOF Q199 page confirms a final-answer date of 2026-11-16; the answer PDF body remains unreviewed and its policy outcome is unknown.
- The 2027 state water-monitoring plan submission-to-Minister deadline is 2026-12-01. As of 2026-11-28 it was still upcoming. Submission, approval and public release are separate unverified states; no non-compliance inference is made.

#### INFRA-001 — fail-closed CI recovery proposal

The current-Main v3 proposal is in [Draft PR #291](https://github.com/maisuradzee/bibmom/pull/291), based on pre-catalog Main `726c9b335acf386d2dab29b005b7817b1e38d910`; it is not merged and must be rebased after this documentation update.

- 52 workflow steps: 2 fail-fast prerequisites + 48 independent validations, each with a stable ID; a closed 50-ID manifest; unconditional aggregate gate.
- Exact-head CI [run 46136022076](https://github.com/maisuradzee/bibmom/actions/runs/46136022076) passed 875 tests, 1 skipped; all 50/50 required outcomes were observed.
- The uploaded diagnostic artifact showed 51 drafts scanned, four metadata/heading-only repairs, zero remaining validation errors, zero source URL issues, and no changes to research claims, tests or frozen results. Its patch contained no source URL or credential values.
- A regression test now rejects a truncated workflow root/header.
- **Not merged:** independent security review of workflow logic, repair boundaries and diagnostic redaction is still required. No production backup/restore or external anti-rollback capability is claimed.

### Main verification

After PR #292, Main SHA was `cfa02bc52ea467b8f00bcd72266bdcefe07b2eda`.

- Main Quality CI [run 46136189253](https://github.com/maisuradzee/bibmom/actions/runs/46136189253): **858 passed, 1 skipped**.
- GitHub Pages [run 46136189284](https://github.com/maisuradzee/bibmom/actions/runs/46136189284): build and deploy jobs succeeded.
- No new Supabase project was created; no other project's database was used.
- No private well coordinates, sample-level water observations, respondent microdata, personal data, supplier bank details, credentials or secrets were added.

### Next priorities

1. After 2026-12-01, verify the Georgian 2027 monitoring-plan submission, ministerial approval and public release separately.
2. Obtain the NEA RAR through an authorized alternate route or final interactive PDF/acceptance record; hash bytes before inspection.
3. Retrieve and review the Folketing Q199 answer PDF before interpreting its policy outcome.
4. Run NOEMA-005 on controlled physical x86-64 and ARM64 systems with at least 20 measured repetitions, representative workloads, RSS/native allocation and DRAM/CPU counters.
5. For NOEMA-007, obtain design-based variance estimates/effective subgroup sample sizes and authorized operational warning-to-action data; do not infer Georgian operational effectiveness from global survey aggregates.
6. Rebase INFRA-001 onto current Main and obtain independent security review; then test encrypted staging, external trust-anchor/anti-rollback and clean-host restore.

[Full Run 55 audit](run-audits/2026-11-28-run-55.md).

---

## NOEMA — Run 54: nitrate evidence provenance and high-water write-failure atomicity

# NOEMA Run 54 — nitrate evidence provenance and high-water write-failure atomicity

**Date:** 2026-11-28  
**Starting Main:** 5c770ded936a193dc853476ad6a6d546883a0eea  
**Final Main after research merges:** cb5f3a507ea96b345c1fce98981149d356b9dabc  
**Active streams reviewed:** 4  
**Catalogue after merge:** 9 Preliminary / 0 Published

## Work completed

### AquaSignal / NOEMA-2026-006 — deep research and prototype

Added preliminary study **NOEMA-2026-013**, a public-source review of the 2026 New Zealand nitrate/preterm-birth cohort and the provenance of nitrate reference values.

Key evidence distinctions:

- WHO's 2026 consolidated drinking-water volume retains 50 mg/L as nitrate ion (NO3-); the nitrate fact sheet's assessment date is 2016, so the consolidated publication date is not a 2026 nitrate reassessment.
- Georgia Government Decree №58/2014 lists 50 mg/L as NO3- for nitrate within its Article 1 drinking-water scope; currentness and scope must be checked before compliance use.
- The Danish expert group report's corrected 2026-01-07 version recommends 6 mg/L as NO3- for drinking water. It corrected a previous NO3-/NO3-N unit confusion, and it states that only one study was suitable for its benchmark-dose modelling, using five exposure categories. This is an expert recommendation, not an enacted legal limit established by this review.
- Chambers et al. (Environmental Research, 2026; PMID 42385869; DOI 10.1016/j.envres.2026.125169) report an observational association in 735,831 New Zealand singleton births. Exposure is reported as mg/L NO3-N. The authors note residual confounding and exposure misclassification cannot be excluded. NOEMA did not reproduce the cohort analysis; its population-attributable estimate is conditional on a causal assumption.
- Greenpeace's 2026-11-03 report of an open letter by more than 80 organisations is recorded as an advocacy signal, not a WHO decision or revised guideline.
- Danish Parliament question 199 has a final answer dated 2026-11-16, but the answer PDF's substantive content was not reviewed; no policy outcome is inferred.

**Innovation:** added a typed benchmark-provenance helper that:
- compares only drinking-water matrix references;
- rejects NO3-N versus NO3- basis mismatch rather than silently converting;
- distinguishes international guidance, national regulatory text and expert recommendation;
- cannot accept a peer-reviewed study or advocacy statement as a numeric threshold;
- never emits a legal-compliance or potability decision.

Added a closed evidence register, JSON Schema, catalogue metadata, portfolio methodology/risks and CI required-file checks. No Georgian sample-level data or local exposure estimate was created.

### INFRA-001 — independent storage-failure test

Added a synthetic SQLite trigger that aborts the high-water generation upsert after BEGIN IMMEDIATE. The regression test verifies:
1. the write raises the injected error;
2. the previous generation remains unchanged after rollback;
3. after removing the trigger, retrying the exact next generation succeeds.

**Evidence status:** REPRODUCED_RESULT for a deterministic local SQLite transaction test only. It is not a power-loss, filesystem-corruption, host-compromise or remote anti-rollback test. The SQLite reference remains same-host only.

## Other streams reviewed

- **NOEMA-005:** no physical x86-64/ARM64 device, new native-memory/RSS measurement or hardware DRAM counter was available. Existing frozen raw-artifact reproduction and benchmark smoke checks ran in PR CI; no new physical experiment is claimed.
- **NOEMA-007:** no new authorised Georgian warning-event or after-action dataset was obtained. No new operational-effectiveness claim was added.
- **AquaSignal deadline watch:** Government Decree №447 requires the annual state water-monitoring plan to be submitted to the Minister by **2026-12-01**. As of 2026-11-28 the deadline had not yet passed; submission and approval were not verified. Public absence is not evidence of non-submission, and this is not the public-release deadline.

## GitHub and CI

- [PR #282](https://github.com/maisuradzee/bibmom/pull/282) merged as **8025833fa1b9f6318dcec5d83e09b63dff99adda**. Exact-head CI [46130005924](https://github.com/maisuradzee/bibmom/actions/runs/46130005924): SUCCESS, 840 passed / 1 skipped.
- [PR #283](https://github.com/maisuradzee/bibmom/pull/283) merged as **cb5f3a507ea96b345c1fce98981149d356b9dabc**. Exact-head CI [46130165759](https://github.com/maisuradzee/bibmom/actions/runs/46130165759): SUCCESS, 856 passed / 1 skipped, 51/51 steps.
- [PR #281](https://github.com/maisuradzee/bibmom/pull/281) was closed as superseded after its first CI run exposed a test-fixture type error. It was not merged; the corrected branch was recreated from the then-current Main as PR #283.
- Final Main is **cb5f3a507ea96b345c1fce98981149d356b9dabc**.
- Post-merge push-triggered Main Quality CI and GitHub Pages deployment are **not yet independently verified in this run**. The available workflow-run lookup exposes PR-triggered runs only; the final Main commit currently has no reported combined status in the connector response. Therefore Pages is not described as updated.

## Portfolio state

| Stream | Status | Next blocker |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active | Official NEA RAR/final PDF and acceptance act; Danish Q199 answer text; Georgian legal/hydrogeological review |
| NOEMA-005 | Active | Independent bare-metal x86-64/ARM64 hardware and DRAM/RSS measurement |
| NOEMA-007 | Active | Authorised warning-event and after-action aggregates |
| NOEMA-INFRA-001 | Active | External trust anchor, encrypted staging, provider retention and clean-host restore |

No fifth stream was added. NOEMA-2026-013 is a study within AquaSignal, not a new stream.

## Public-data boundary

No private well coordinates, sample identifiers, laboratory records, personal data, supplier banking/contact details, credentials or secrets were added. No Supabase project was created or modified, and no other project's database was used.

## Next priorities

1. Obtain the Danish Parliament Q199 answer PDF and review its substantive content.
2. Obtain the official NEA 2021–2025 groundwater RAR or final interactive PDF and acceptance act for T-100801; verify hashes and reuse rights.
3. After 2026-12-01, separately verify submission and approval of Georgia's 2027 state water-monitoring plan; do not infer breach from missing public evidence.
4. Verify the current legal status and scope of Decree №58/2014; obtain independent Georgian legal, toxicological and hydrogeological review.
5. Run NOEMA-005 on independent bare-metal x86-64 and ARM64 devices.
6. Obtain privacy-approved Georgian warning-event/after-action aggregates for NOEMA-007.
7. Complete INFRA-001 external high-water authority, encrypted staging and permissioned clean-host restore.

**Publication:** NOEMA-2026-013 remains Preliminary. No independent review has occurred.


---

# NOEMA — Run 53: nitrate-zone evidence crosswalk, procurement access route and frozen ARM64 re-audit

**Date:** 2026-11-28  
**Final Main:** `c0a6c5a6d46dcaf1ffa22687309f6317256e4fa6`  
**Merged PRs:** #277, #278, #279  
**Main Quality CI:** [46125953807](https://github.com/maisuradzee/bibmom/actions/runs/46125953807) — SUCCESS, 839 passed / 1 skipped  
**GitHub Pages:** [46125953795](https://github.com/maisuradzee/bibmom/actions/runs/46125953795) — build and deploy SUCCESS  
**Research catalogue:** 8 Preliminary / 0 Published  
**Portfolio:** 4 active streams; no fifth stream added

## Run 53 work

### AquaSignal — NOEMA-2026-012 (deep work)

Compared three primary evidence lanes:

1. NEAP-4 2024 monitoring report, Annex 2 activity 5.1.8, which reports groundwater nitrate-vulnerable-zone identification as implemented (100%) and attributes the work to EU technical-assistance experts.
2. Law No.1766-Vმს-XIმპ (2026-06-24), Article 37(2)(b.e), which requires the Minister to identify groundwater nitrate-polluted/risk zones and define nitrate-vulnerable zones by 2027-09-01.
3. NEA's 2026-11-26 announcement that the 2021-2025 groundwater report and nitrate field methodology were prepared.

**Inference:** these records concern the same broad subject, but available text does not prove that the historical programme deliverable and current statutory task have identical scope, geographic coverage, approval instrument or legal effect. This is an evidence-reconciliation gap, not proof of contradiction or non-compliance.

A primary procurement contract T-100801 (signed 2026-10-09) provides an alternate access route. It specifies an interactive-TOC PDF, 50 printed reports, 50 CD copies and 70 methodology booklets, with delivery within 20 calendar days (calculated date 2026-10-29) and an acceptance act. No delivery/acceptance record was verified; no breach is inferred. The contract says report text/maps are supplied by the contracting authority. Supplier contact, banking and tax details were not copied into the public repository.

Added:
- `noema_core/aquasignal_nitrate_zone_obligation.py`
- `tests/test_aquasignal_nitrate_zone_obligation.py`
- `data/noema-006/nitrate-zone-obligation-crosswalk-2026-11-28.json`
- `data/noema-006/nitrate-zone-obligation-crosswalk.schema.json`
- `research/preprints/NOEMA-2026-012-georgia-groundwater-nitrate-obligation-crosswalk.md`
- preliminary catalogue and AquaSignal portfolio metadata.

The gate is metadata-only. It can reach `READY_FOR_INDEPENDENT_LEGAL_REVIEW`, never `COMPLIANT` or `LEGAL_VIOLATION`. Official RAR bytes remain unavailable and unhashed; no groundwater samples, final zone map or designation instrument were obtained.

### NOEMA-005 — repeat frozen-artifact audit (small independent work)

Four hosted ARM64 ZIP artifacts from workflow run 46032894362 were downloaded and independently rechecked. This is the same frozen artifact set already reproduced in Run 45; Run 53 is a separately implemented cross-check, not new experimental data.

- 4/4 ZIP digests and 4/4 raw JSON SHA-256/byte-length pairs matched.
- 192 configurations / 576 measured runs were re-aggregated.
- Correctly rounded runs: naive 0/192; scalar Neumaier 168/192; full Neumaier state 192/192.
- CPU-time/wall-time ratio above 1.05: GIL 4/288; free-threaded 202/288.
- All per-cell median speedups remain below 1.0.

No new bare-metal x86-64/ARM64 run, RSS/native-memory measurement, DRAM hardware counter or external numerical-method review was performed.

### NOEMA-007 and INFRA-001 audit

- **NOEMA-007:** no new authorized Georgian warning-event or after-action dataset. No operational-effectiveness claim added.
- **INFRA-001:** same-UID and privileged-local-process limitations of 0700/0600 staging remain. No external high-water authority, provider retention proof, encrypted offsite backup or clean-host restore was demonstrated.

## Portfolio and PR state

- AquaSignal, NOEMA-005, NOEMA-007 and INFRA-001 remain active.
- No new fifth stream.
- PRs #277, #278 and #279 were merged after exact-head CI and mergeability checks.
- 40 unrelated open PRs remain; open Issues: 0. Stale CI recovery PRs #252, #251 and #246 were not merged or closed because they require current-Main refresh and separate review.
- No private well coordinates, sample-level data, personal/supplier contact details, bank data or secrets were added. No Supabase project or external database was created or used.

## Next priorities

1. After 2026-12-01, separately verify whether the 2027 state water-monitoring plan was submitted/approved; absence of public evidence must not be treated as proof of non-submission.
2. Obtain the official NEA RAR or final interactive PDF and acceptance act for T-100801; hash each received file and verify reuse terms before extracting data.
3. Obtain final groundwater nitrate-zone maps and formal approval instrument; obtain independent Georgian legal and hydrogeological review.
4. Repeat NOEMA-005 on independent bare-metal x86-64 and ARM64 devices with Pairwise/Exact methods, RSS/native memory and DRAM counters.
5. Obtain privacy-approved Georgian warning-event/after-action aggregates for NOEMA-007.
6. Complete INFRA-001 external high-water authority, encrypted staging and permissioned clean-host restore design.

---

# NOEMA — Run 52: raw-derived benchmark verification and groundwater readiness gate

- **Updated:** 2026-11-28.
- **Verified Main SHA before this status-only update:** `29994967d4669b340c1fd79e8947f4ee9d4530bd`.
- **NOEMA-005 PR #273 merged:** [recompute Run 51 derived metrics from raw samples](https://github.com/maisuradzee/bibmom/pull/273), merge commit `d842a8cf19862044653f5c8bc4058073942c27eb`. Exact-head push CI [46122507698](https://github.com/maisuradzee/bibmom/actions/runs/46122507698) and PR CI [46122514227](https://github.com/maisuradzee/bibmom/actions/runs/46122514227) succeeded. Post-merge Main Quality CI [46122724423](https://github.com/maisuradzee/bibmom/actions/runs/46122724423) and Pages deployment [46122724364](https://github.com/maisuradzee/bibmom/actions/runs/46122724364) succeeded on the merge SHA.
- **AquaSignal PR #275 merged:** [NOEMA-2026-011 groundwater quantitative-status readiness](https://github.com/maisuradzee/bibmom/pull/275), merge commit `29994967d4669b340c1fd79e8947f4ee9d4530bd`. Exact-head push CI [46122798976](https://github.com/maisuradzee/bibmom/actions/runs/46122798976) and PR CI [46122841801](https://github.com/maisuradzee/bibmom/actions/runs/46122841801) succeeded. PR #274 was closed as superseded without merge after its base became stale.
- **NOEMA-005 finding:** the Run 51 verifier now recomputes medians from five raw samples, speedup against the same-layout serial Neumaier baseline, and effective input-scan GiB/s from input bytes and median wall time. It rejects tampered derived values, malformed/nonpositive timing samples, invalid correctness counts and impossible thread-count ranges. The frozen result still represents one KVM-virtualized x86-64 host (Intel Xeon Platinum 8573C) with a four-CPU cgroup quota; no new physical device or independent second-host experiment was performed. Effective input-scan throughput is not a hardware DRAM counter.
- **AquaSignal / NOEMA-2026-011:** official Matsne Decree №447 Article 7(1) uses hydrogeological units until groundwater bodies are designated; Article 7(2) makes an authority-prepared water balance based on abstraction data a prerequisite to the recharge/abstraction balance assessment for quantitative status. The new metadata-only gate returns blocked states or `PREREQUISITES_MET_REQUIRES_AUTHORITY_ASSESSMENT`; it never assigns good/poor status and always requires authority review. Primary source: https://matsne.gov.ge/ka/document/view/7000572.
- **Annex evidence boundary:** Legali.ge's Annex 2 transcription is retained only as `SECONDARY_TRANSCRIPTION_ONLY`. The official Matsne attachment is listed as a 46,049-byte DOCX, but its bytes were not retrieved or hashed. No Annex frequency or sampling method is encoded as an operational rule. No official groundwater water-balance record or sample-level data were obtained.
- **INFRA-001 audit:** PR #272's verified-byte staging is now integrated with the local SQLite restore consumer. Its 0700/0600 staging permissions reduce access by other UIDs but do not isolate against same-UID processes or privileged local actors. This remains same-host reference integration; encryption, secure erasure, external anti-rollback, provider retention and clean-host recovery remain unimplemented.
- **NOEMA-007 audit:** no new authorized Georgian operational warning-event or after-action dataset was obtained; no new operational-effectiveness claim is made.
- **Final Main Quality CI after PR #275:** [46122901289](https://github.com/maisuradzee/bibmom/actions/runs/46122901289) — SUCCESS on `29994967d4669b340c1fd79e8947f4ee9d4530bd`; **828 Python tests passed, 1 skipped**. Site build verified 0 Published, 7 Preliminary and 7 generated HTML pages.
- **Final Pages deployment after PR #275:** [46122901297](https://github.com/maisuradzee/bibmom/actions/runs/46122901297) — build and deploy SUCCESS for the same Main SHA.
- **Portfolio:** four independent active streams remain AquaSignal / NOEMA-2026-006, NOEMA-005, NOEMA-007 and INFRA-001. No fifth stream was added. Catalogue contains **7 Preliminary, 0 Published**; NOEMA-2026-011 is a new study within AquaSignal, not a new stream.
- **GitHub state before this status-only PR:** 40 open PRs, 0 open issues. Legacy recovery PRs #252, #251 and #246 remain stale/unmergeable and were not merged; independent security review remains required.
- **Public-data boundary:** no private water-balance records, abstraction volumes, sample-level observations, personal well-owner identifiers, exact private coordinates, raw survey respondents, secrets or private annex bytes were added. No Supabase project was created or modified; no other project's database was used.

---

# NOEMA — მიმდინარე პროექტის მდგომარეობა

## Run 49 — AquaSignal nitrate/nitrite boundary and INFRA verified-artifact staging

- **Updated:** 2026-11-28.
- **Verified Main SHA:** `c1d2b0636cb7f433e9a5a3dc409b7fc87704a118`.
- **Merged research PR #265:** [AquaSignal nitrate/nitrite crosswalk](https://github.com/maisuradzee/bibmom/pull/265), merge commit `997fe84f3517b83391542318a28ca3918e04677c`. Exact-head push CI [46111385871](https://github.com/maisuradzee/bibmom/actions/runs/46111385871) and PR CI [46111389274](https://github.com/maisuradzee/bibmom/actions/runs/46111389274) succeeded. Main CI [46111461081](https://github.com/maisuradzee/bibmom/actions/runs/46111461081) and Pages deployment [46111461073](https://github.com/maisuradzee/bibmom/actions/runs/46111461073) succeeded.
- **Merged engineering PR #266:** [INFRA-001 verified artifact staging](https://github.com/maisuradzee/bibmom/pull/266), merge commit `c1d2b0636cb7f433e9a5a3dc409b7fc87704a118`. Exact-head push CI [46111601638](https://github.com/maisuradzee/bibmom/actions/runs/46111601638) and PR CI [46111605101](https://github.com/maisuradzee/bibmom/actions/runs/46111605101) succeeded; Python suite: 793 passed, 1 skipped. Main CI [46111676218](https://github.com/maisuradzee/bibmom/actions/runs/46111676218) passed 793 tests with 1 skipped. Pages deployment [46111676232](https://github.com/maisuradzee/bibmom/actions/runs/46111676232) succeeded for this Main SHA.
- **AquaSignal / NOEMA-2026-009:** added WHO 2026 nitrate/nitrite and Georgian Decree №58/2014 crosswalk. WHO guidance: 50 mg/L as NO3-, 3 mg/L as NO2-, combined same-drinking-water-sample ratio. Georgian Decree №58/2014: nitrate 50 mg/L with short-term limiting sign; nitrite 0.2 mg/L with long-term limiting sign; Article 2(21) refers to chemicals sharing the same limiting sign. The interaction is recorded as an inference requiring independent Georgian legal review, not a local compliance rule. Catalogue: 5 Preliminary, 0 Published.
- **AquaSignal implementation:** Decimal nitrite basis conversion (rounded WHO factor 0.304) and WHO-only ratio helper; requires one pseudonymous sample ID, timezone-aware timestamp, drinking-water matrix, mg/L and native ion bases. No Georgian sample data, potability result, exposure estimate or operational alert was created.
- **INFRA-001 implementation:** open_verified_artifact() copies one opened regular-file descriptor into an anonymous TemporaryFile while hashing, verifies exact length/digest and before/after descriptor metadata, and returns the rewound staged handle. During-hash path replacement fails closed; replacement or in-place source mutation after verification cannot alter the staged copy. The restore consumer is not yet wired to this API; TemporaryFile may be disk-backed and is not encryption or secure erase.
- **CI correction:** the first PR #266 head failed one test because the test expected a path replacement during hashing to succeed. The observed implementation correctly failed closed; the test was corrected to assert that behavior. The final exact-head SHA `d820b2807bdddfd41e2559b5041ceb2949552085` passed both push and PR CI.
- **NOEMA-005:** frozen hosted-result reproduction and runtime/memory smoke checks passed in CI; no new physical x86-64 or ARM64 device experiment was performed.
- **NOEMA-007:** no new authorized Georgian operational warning-event or after-action dataset was obtained; no operational effectiveness claim is made.
- **AquaSignal data blocker:** NEA 2021–2025 groundwater RAR remains linked but not extracted/hashed; no paired Georgian nitrate/nitrite sample-level laboratory data, LOD/LOQ or QA/QC were available.
- **Portfolio:** four independent active streams remain AquaSignal / NOEMA-2026-006, NOEMA-005, NOEMA-007 and INFRA-001. No fifth stream added.
- **GitHub state:** 40 open PRs, 0 open issues. PRs #252, #251 and #246 remain stale/unmergeable against current Main and were not merged; refresh and independent security review are still required.
- **Public-data boundary:** no sample records, personal identifiers, exact private coordinates, private well-register data, secrets, provider credentials or Supabase changes were added. No new Supabase project or other project's database was used.

---

## Previous verified status snapshot (Run 48)

- **განახლდა:** 2026-11-28 (Run 48 final — Georgia warning-authority crosswalk and backup path-binding hardening).
- **საცავი:** https://github.com/maisuradzee/bibmom
- **Verified Main SHA before this status-only update:** `4da99b1ae3eda2b9a6b915cd40a0060e2b9c13a9`.
- **Run 48 / NOEMA-007:** PR [#262](https://github.com/maisuradzee/bibmom/pull/262) merged as `d8df7bfade2b9ce2d392576e30691106b6175cce`; exact-head push CI [46107082587](https://github.com/maisuradzee/bibmom/actions/runs/46107082587) and PR CI [46107085468](https://github.com/maisuradzee/bibmom/actions/runs/46107085468) succeeded. Main CI [46107155252](https://github.com/maisuradzee/bibmom/actions/runs/46107155252) passed 764 tests; Pages deployment [46107155134](https://github.com/maisuradzee/bibmom/actions/runs/46107155134) succeeded on that merge SHA.
- **Run 48 / INFRA-001:** PR [#263](https://github.com/maisuradzee/bibmom/pull/263) merged as `4da99b1ae3eda2b9a6b915cd40a0060e2b9c13a9`; exact-head Quality CI [46107271580](https://github.com/maisuradzee/bibmom/actions/runs/46107271580) succeeded with 766 tests (one skipped). The verifier now checks that the final path still names the opened inode after hashing; post-return TOCTOU remains.
- **Final Main Quality CI:** [46107334582](https://github.com/maisuradzee/bibmom/actions/runs/46107334582) — SUCCESS on `4da99b1ae3eda2b9a6b915cd40a0060e2b9c13a9`, 766 tests passed, one skipped.
- **Final Main Pages deployment:** [46107334597](https://github.com/maisuradzee/bibmom/actions/runs/46107334597) — build/deploy SUCCESS for `4da99b1ae3eda2b9a6b915cd40a0060e2b9c13a9`; https://maisuradzee.github.io/bibmom/.
- **INFRA-001 recovery proposal PRs:** #252, #251 and #246 remain open/unmerged and stale against Main. PR #252 is the most complete fail-closed CI-recovery proposal, but it still requires current-Main refresh and independent security review. The local backup path-binding fix in #263 does not make off-host recovery production-ready.
- **აქტიური პორტფელი:** ოთხივე ნაკადი აქტიურია — AquaSignal / NOEMA-2026-006, NOEMA-005, NOEMA-007 და INFRA-001.
- **კვლევის კატალოგი:** 4 Preliminary, 0 Published. Run 48 NOEMA-007 crosswalk remains a draft; no research item was promoted to Published.
- **GitHub state at audit:** 40 open PRs, 0 open issues. Legacy drafts are not treated as completed work.

## Run 38 — ექვსი hosted benchmark cell, ახალი ქართული groundwater access lead და მონაცემთა სანდოობის კონტროლები

### NOEMA-005 — REPRODUCED RESULT (preliminary)
- Experiment 002: CPython 3.14.10 GIL-enabled/free-threaded × x86-64 Ubuntu, ARM64 Ubuntu და ARM64 macOS.
- 6 cells × 64 configurations × 3 repetitions = 1,152 measured runs; თითო მეთოდზე 288 run.
- სწორად დამრგვალებული: naive scalar 0/288; scalar Neumaier 252/288; full Neumaier state 288/288; worker-local math.fsum scalar partials 252/288.
- Scalar Neumaier და worker-local fsum ერთსა და იმავე deterministic grouped-cancellation/contiguous partition-ში (2 და 8 workers) კარგავს residual-ს; full compensation state ამ stress-test-ში ინარჩუნებს სიზუსტეს.
- არცერთმა 384 threaded configuration-მა შესაბამის serial baseline-ს არ აჯობა. Free-threaded CPU/wall ratio >1.05 იყო 34–36/48 configurations/method; GIL-enabled 0/48. CPU concurrency არ უდრის wall-time speedup-ს.
- ექვსი ახალი artifact ZIP და report JSON SHA-256-ით გადამოწმდა; raw native thread IDs და დეტალური host-build strings sanitizer-მა ამოიღო. PR #200-ის cleanup-მა ექვსი ძველი unsanitized artifact წაშალა და GitHub-მა მათი artifact list-ები ცარიელად დაადასტურა.
- Frozen aggregate: `data/noema-005/experiment-002-summary.json`; reproduction: `scripts/reproduce_noema005_experiment_002.py`. შედეგი რჩება Preliminary; hosted synthetic runs არ არის physical x86/ARM replication.

### AquaSignal — ახალი ოფიციალური groundwater source lead
- NEA-ს 2026-11-26 განცხადება ადასტურებს 2021–2025 მიწისქვეშა მტკნარი სასმელი წყლების ჰიდროგეოლოგიური ანგარიშისა და ნიტრატების რისკის საველე მეთოდოლოგიის მომზადებას; მითითებულია საჯარო RAR archive.
- RAR არ ჩამოტვირთულა/არ გახსნილა; sample count, station count, nitrate values, thresholds, site coordinates და reuse terms უცნობია. წყარო metadata-only Draft-ია.
- 2026-06-24 კანონი ადგენს 2027-09-01 milestone-ებს; მეთოდოლოგიის მომზადება არ ამტკიცებს ფორმალურ დამტკიცებას ან ზონების იდენტიფიკაციის დასრულებას.
- PR #202-ით merged strict canonical event JSON parsing; ეს მონაცემთა ინტერპრეტაციის კონტროლია და არა ციფრული ხელმოწერა.

### NOEMA-007 — no-update / blocker
- ახალი ავტორიზებული ქართული alert-to-action ოპერაციული მონაცემები არ მიღებულა. WMO cross-country შედეგები დარჩა კონტექსტად და არა საქართველოს ეფექტიანობის ან მიზეზშედეგობრივი მტკიცებულებად.

### INFRA-001 — engineering hardening, production recovery ჯერ არ დადასტურებულა
- AquaSignal event payload parser/64 KiB bound, NOEMA-005 public-artifact sanitizer/cleanup და INFRA-001 backup-manifest depth limit აუმჯობესებს მონაცემთა სანდოობასა და საჯარო evidence boundary-ს.
- Offsite backup, დამოუკიდებელი key custody, recovery owner, high-water authority და clean-host restore კვლავ დაუდასტურებელია.

### PR / CI
- PR #200 — merged; exact-head Quality 534 tests, x86-64/ARM64 workflows და cleanup SUCCESS.
- PR #202 — merged; exact-head Quality 539 tests და CPU workflow SUCCESS.
- PR #204 — merged; exact-head Quality 544 tests და site build SUCCESS.
- PR #205 — merged; 64 KiB UTF-8 event payload limit, exact-head Quality CI SUCCESS.
- PR #206 — merged; backup-manifest JSON nesting depth limit, exact-head Quality CI SUCCESS.
- PR #207 — merged; CPU benchmark workflow now runs on relevant PR paths only; exact-head Quality/CPU CI SUCCESS.
- PR #196/#201/#203 დაიხურა, როგორც rebased PR-ებით superseded; PR #197/#198/#199-ის commits PR #200-ის merge-ში მოხვდა.
- Run38 documentation/frozen-result synchronization PR #208-ის rebase ვერსია მიმდინარეა; Main-ში პირდაპირი commit არ შესრულებულა.

### შეზღუდვები და შემდეგი პრიორიტეტები
1. NEA RAR-ის ავტორიზებული მიღება, SHA-256, file inventory, data dictionary, station/sample denominators და reuse review.
2. NOEMA-005-ის independent numerical-method review; ფიზიკური x86-64/ARM64 ≥20 repetitions, RSS/native allocation და DRAM bandwidth.
3. საქართველოს alert delivery/receipt/comprehension/protective-action აგრეგირებული მონაცემები.
4. INFRA-001 clean-host restore და დამოუკიდებელი trust-domain.
5. Pages განახლებულად ჩაითვალოს მხოლოდ ამ main snapshot-ზე წარმატებული deploy job-ის შემდეგ.


## Run 11 — კვლევითი მტკიცებულებების შეჯერება და აღდგენის numeric-boundary hardening

- **NOEMA-005 / Draft PR #175:** ექვსი hosted x86-64 და ოთხი hosted ARM64 report-ის cross-architecture aggregate synthesis. საერთო პროტოკოლი და input SHA-256-ები ემთხვევა; 10 report, 480 configuration და 1,440 measured run. Neumaier-state exact-reference 480/480, scalar Neumaier 420/480, naive scalar 0/480. მხოლოდ ორი x86-64 Azure free-threaded report-ის median speedup იყო 1.0-ზე მეტი; ოთხივე ARM64 report და x86-64 AWS free-threaded report 1.0-ზე დაბალია. ეს hosted synthetic, backend-dependent შედეგია და არა causal architecture effect ან ზოგადი free-threading speedup.
- **NOEMA-005 exact-head checks:** PR #175 head `5f56ae3c88f0beaa2b48872f37f455a1fc9ff181`; Quality CI [46037800793](https://github.com/maisuradzee/bibmom/actions/runs/46037800793) — 482 tests SUCCESS; actual CPU-thread workflow [46037800770](https://github.com/maisuradzee/bibmom/actions/runs/46037800770) — GIL-enabled და free-threaded jobs SUCCESS; დამატებითი Quality run [46037792528](https://github.com/maisuradzee/bibmom/actions/runs/46037792528) SUCCESS. GitHub mergeable=true/clean, მაგრამ PR რჩება Draft დამოუკიდებელი numerical review-ის გამო.
- **INFRA-001 / Draft PR #176:** finite numeric guard პორტირებულია მიმდინარე main-ზე. `restore_duration_seconds`, `data_loss_seconds`, `rpo_target_seconds` და `rto_target_seconds` მოწმდება `math.isfinite`-ით; უარყოფილია NaN, ±Infinity, ორივე boolean და ისეთი integer, რომლის finite float conversion overflow-ს იწვევს. Exact-head Quality CI [46037806779](https://github.com/maisuradzee/bibmom/actions/runs/46037806779) — 473 tests SUCCESS; დამატებითი push CI [46037798077](https://github.com/maisuradzee/bibmom/actions/runs/46037798077) SUCCESS. GitHub mergeable=true/clean, მაგრამ PR რჩება Draft დამოუკიდებელი security review-ის გამო.
- **AquaSignal:** WHO-ს 2026-11-19 fact sheet-ის reference years ცალ-ცალკეა შენარჩუნებული: 1.7 მილიარდი ადამიანი 2022 წელს იყენებდა ფეკალური დაბინძურების მქონე წყაროს; safely managed drinking-water coverage 2024 წელს 74% იყო; დაახლოებით 505,000 წლიური დიარეით სიკვდილი WHO-ს შეფასებაა. ეს არ არის საქართველოს prevalence estimate. NEA 2021–2025 RAR-ის payload კვლავ მიუწვდომელია ამ გარემოში; მისი შიგთავსი/ლიცენზია არ არის ნავარაუდევი.
- **AquaSignal / Draft PR #178:** ოფიციალური სახელმწიფო შესყიდვების ხელშეკრულება T-100801 (NAT260019441) ადასტურებს 50 ბეჭდურ ანგარიშს, საბოლოო ინტერაქტიული სარჩევის PDF-ის მომზადებას, 50 CD-ს და 70 ნიტრატების მეთოდოლოგიის ბროშურას. ეს ქმნის NEA-სგან საბოლოო PDF-ის/საჯარო გაცნობის მოთხოვნის ოფიციალურ გზას, მაგრამ არ ადასტურებს საჯარო ჩამოტვირთვას, დასრულებულ მიწოდებას, CD-ის ზუსტ შიგთავსს ან reuse უფლებას. PR შეიცავს მხოლოდ საჯარო კონტრაქტის მეტამონაცემს და არა მიმწოდებლის პირად საკონტაქტო/საბანკო მონაცემებს.
- **NOEMA-007:** WRP 2025-ის pinned Parquet source commit შენარჩუნებულია, მაგრამ 7,070,416-byte payload ვერ იქნა მიღებული UTF-8-only GitHub fetch გზით. NOEMA-ს დამოუკიდებელი aggregate reproduction, local Parquet SHA-256 ან საქართველოს ოპერაციული warning-effectiveness შედეგი არ არსებობს. საქართველოს warning-question base 99 რჩება source ranking threshold 100-ზე ქვემოთ.
- **INFRA-001 evidence boundary:** finite-number guard არის ადგილობრივი validation fix. არც provider, production key, offsite trust-domain, external high-water authority ან clean-host restore არ გამოყენებულა/არ ჩატარებულა. RFC 8259 §6 JSON number grammar-იდან NaN/Infinity-ს გამორიცხავს; Python-ის default decoder ამ tokens-ს extension-ად იღებს.
- **Portfolio synchronization:** PR #177 exact-head CI-ის შემდეგ გაერთიანდა commit `ce1184eaab9e0664548b2716064d2924b76ab79b`-ში; ოთხივე stream-ის source metadata, status_detail და next steps main-შია. Merge commit-ზე Quality CI და Pages deploy წარმატებულია.

### Run 11-ის შეზღუდვები და შემდეგი ნაბიჯები

1. NOEMA-005: კონტროლირებული ფიზიკური x86-64/ARM64 host-ები, მინიმუმ 20 repetition/configuration, RSS/native allocation და DRAM bandwidth.
2. AquaSignal: NEA-სგან checksum-იანი ალტერნატიული RAR/HTTPS მიწოდება, sample-level data dictionary და reuse პირობები; NFA potable-water denominator ცალკე.
3. NOEMA-007: WRP Parquet-ის binary retrieval approved path-ით და დამოუკიდებელი aggregate reproduction; შემდეგ საქართველოს authorized event-level/after-action aggregates.
4. INFRA-001: დამოუკიდებელი recovery owner, security review, key custody, external high-water trust-domain და clean-host restore.
5. Draft PR-ები არ გადავიდეს Published სტატუსში დამოუკიდებელი დარგობრივი/სარედაქციო რეცენზიის გარეშე.

## Run 32 — გლობალური წყლის ზიანისა და გაფრთხილებიდან მოქმედებამდე არსებული ხარვეზის კვლევა

- **PR #162** გაერთიანდა exact head ed63d7451207ec0c86ea1096e95dfb8a6130a9cf-ზე, merge commit c37d8bf08279df7420fa1a27b9d549c02e0584a4. Exact-head Quality CI 46028240754 და CPU-thread workflow 46028240768 წარმატებული იყო; mergeable=true და საჯარო შინაარსი შემოწმდა. Post-merge main Quality CI 46028448316 — 457 tests SUCCESS; Pages build/deploy 46028448436 SUCCESS.
- **AquaSignal / Draft PR #166:** დაემატა LRF World Risk Poll 2025-ის 13%-იანი თვითრეპორტირებული drinking-water harm სიგნალის წყაროებზე დაფუძნებული კვლევითი ჩანაწერი. ჩანაწერი განმარტავს WP22443-ის code 1 + code 3 წესს, PROJWT-ის გამოყენებას, CC BY-SA 4.0 ლიცენზიას და peer-reviewed source-to-point-of-use ლიტერატურას. ეს არის source-published survey result და არა NOEMA-ს დამოუკიდებელი გამეორება, ლაბორატორიული დაბინძურების მტკიცებულება ან საქართველოს prevalence estimate. Exact-head Quality CI 46029419068 SUCCESS; PR Draft და mergeable=true.
- **NOEMA-007 / Draft PR #167:** დაემატა WRP 2025 warning-to-action კვლევითი ჩანაწერი. წყაროს ანგარიშში 80.0% warning receipt და 35.8% unable-to-act სხვადასხვა ბაზებზეა: 24,249 warning-question respondents და 16,996 action-question respondents. საქართველოს warning-question base არის 99, ანგარიშის 100-პირიან country-ranking threshold-ზე ნაკლები; ამიტომ robust national ranking ან ოპერაციული ეფექტიანობის მტკიცება არ კეთდება. Peer-reviewed 2026 warning-response და risk-communication მიმოხილვები დაემატა. Exact-head Quality CI 46029506881 SUCCESS; PR Draft და mergeable=true.
- **NOEMA-005:** ოთხივე აქტიური ნაკადის აუდიტი შესრულდა. ახალი ფიზიკური x86-64/ARM64 ექსპერიმენტი არ ჩატარებულა. PR #165-ის წინა ექვსი hosted artifact hash შემოწმება ძალაში რჩება მხოლოდ მითითებული artifact-ებისთვის; PR ახლა main-ს ჩამორჩება და mergeable=false.
- **INFRA-001:** PR #163-ის non-finite restore-measurement guard-ის exact-head Quality CI 46024546433 წარმატებული იყო, მაგრამ PR base ჩამორჩება მიმდინარე main-ს და mergeable=false. დამოუკიდებელი security review, recovery owner, production key custody, offsite trust-domain და clean-host restore კვლავ არ არსებობს.
- **ძველი Draft PR-ები:** #156, #157, #158, #163, #164 და #165 მიმდინარე main-ს ჩამორჩება და GitHub-ის მიხედვით mergeable=false; მათი განახლება და exact-head CI ხელახლა გაშვება აუცილებელია. არცერთი არ გაერთიანებულა.
- **კვლევის სტატუსი:** data/research.json უცვლელია — 1 Preliminary, 0 Published. PR #166/#167-ის ფაილები research/drafts-შია და Pages build მათ არ აქვეყნებს.
- **უსაფრთხოება:** WRP respondent-level ჩანაწერები არ ჩამოტვირთულა/არ დამატებულა NOEMA-ს საცავში; პირადი/სამედიცინო/ოჯახის/ზუსტი კერძო მდებარეობის მონაცემი არ დამატებულა. Supabase პროექტი არ შექმნილა და სხვა პროექტის ბაზა არ გამოყენებულა.

### კვლევითი დასკვნა

- **AquaSignal:** 13% არის გლობალური თვითრეპორტირებული ზიანის სიგნალი. იგი ვერ ადგენს წყლის ხარისხს, კონკრეტულ დამაბინძურებელს ან მიზეზობრივ კავშირს. საჭიროა დამოუკიდებელი NOEMA reproduction და NEA/NFA-ს ავტორიზებული sample-level მონაცემები.
- **NOEMA-007:** warning receipt არ უდრის comprehension-ს, feasible action-ს ან verified protective action-ს. საქართველოს n=99 warning-question base არ იძლევა ანგარიშის ranking threshold-ის დაკმაყოფილებას. საჭიროა event-level delivery/acknowledgement/after-action მონაცემები.
- **NOEMA-005:** hosted runner-ების შედეგები ვერ ანაცვლებს დამოუკიდებელ ფიზიკურ x86-64/ARM64 replication-ს.
- **INFRA-001:** local validation ვერ ადასტურებს production disaster-recovery მზადყოფნას.

### შემდეგი პრიორიტეტები

1. დამოუკიდებლად გაიმეოროს WRP 2025 WP22443 და warning/action აგრეგატები pinned Parquet commit/blob/hash-ით; მხოლოდ aggregate outputs შეინახოს.
2. მიიღოს NEA 2021–2025 RAR და NEA122 payload ოფიციალური/ავტორიზებული გზით; NFA potable-water sample denominator ცალკე შეინარჩუნოს.
3. მიიღოს საქართველოს warning-event და after-action აგრეგირებული მონაცემები და წინასწარ დაარეგისტრიროს last-mile survey.
4. განაახლოს PR #163/#164/#165 და #156/#157/#158 მიმდინარე main-ზე; rerun exact-head CI და მოითხოვოს დამოუკიდებელი security/GIS/DRR/numerical review.
5. NOEMA-005-ზე ჩაატაროს ფიზიკური x86-64/ARM64 20+ გამეორებით; INFRA-001-ზე მოამზადოს permissioned clean-host restore.

- **Run 32 audit file:** docs/run-audits/2026-11-27-run-32.md
- **Portfolio:** data/research-portfolio.json განახლებულია ოთხივე ნაკადის წყაროებით, ბლოკერებითა და შემდეგი ნაბიჯებით.



## Run 30 — post-merge synchronization

- PR #161 merged as `fdfa25db97534632161e90c0a2fe768cb0c69e9c` after exact-head Quality CI [46014537233](https://github.com/maisuradzee/bibmom/actions/runs/46014537233) and [46014494741](https://github.com/maisuradzee/bibmom/actions/runs/46014494741) SUCCESS, both CPU-thread jobs [46014537203](https://github.com/maisuradzee/bibmom/actions/runs/46014537203) SUCCESS, mergeable=true and public-boundary review.
- Post-merge main Quality CI [46014645053](https://github.com/maisuradzee/bibmom/actions/runs/46014645053) — SUCCESS (457 tests, site build and publication-boundary checks); Pages build/deploy [46014645110](https://github.com/maisuradzee/bibmom/actions/runs/46014645110) — SUCCESS.
- PRs #155–#159 use merge base `2852b7b5ee3fa7470ebc9c3eda339fc0e6235eda`, two commits behind current main. Current GitHub mergeability: #155=true, #156=true, #157=true, #158=false, #159=true. All remain Draft; #156/#159 exact-head checks passed, but rebase/refresh and exact-head revalidation are still preferred before merge so the final reviewed head includes current main changes. No research PR is merged without independent review.
- Main currently has 33 open PRs and 0 open Issues. The research catalogue remains 1 Preliminary / 0 Published. No research PR was merged or promoted to Published in this synchronization.


## Run 30 — evidence integrity, URL metadata და პორტფელის აუდიტი (2026-11-27)

- **PR #160:** Run 29 audit/portfolio ცვლილებები გაერთიანდა exact head `5e44b336ac1cab350db9742b91a784f853933c32`-ზე, merge commit `a14884ca65887b6c324d4e9968b5796362b30503`. PR-ის Quality CI და ორივე CPU-thread job წარმატებული იყო; mergeable=true და საჯარო შინაარსი შემოწმებული იყო. Post-merge main Quality CI [46013610873](https://github.com/maisuradzee/bibmom/actions/runs/46013610873) და Pages build/deploy [46013610962](https://github.com/maisuradzee/bibmom/actions/runs/46013610962) წარმატებულია.
- **NOEMA-005 / PR #159 (Run 31-ში superseded by PR #165):** ექვსი hosted artifact (სამი GIL-enabled/free-threaded workflow pair, 48 კონფიგურაცია × 3 გამეორება თითო artifact-ში; სულ 864 timed repetition) შენარჩუნებულია sanitized ფორმით. Run 30-ში ექვსივე ორიგინალი Actions ZIP და თითოეული ZIP-ის source JSON SHA-256 დამოუკიდებლად შევადარე manifest-ს — 6/6 ZIP და 6/6 source-report hash დაემთხვა. ორი free-threaded snapshot-ის ძველი Base64 დაზიანების გარდა, exact-head validation-მა მესამე, GIL-enabled Run 46011557117 snapshot-შიც არასწორი Base64 სიგრძე გამოავლინა; იგი ორიგინალი ZIP-იდან აღდგა, regenerated gzip SHA-256 დაემთხვა manifest-ს, raw measurements არ შეცვლილა. საბოლოო head `cb25a0b4aad6a8c556cd517c4fe575e0ca0c0cd2`; Quality CI [46013707604](https://github.com/maisuradzee/bibmom/actions/runs/46013707604) და GIL/free-threaded CPU-thread workflow [46013707725](https://github.com/maisuradzee/bibmom/actions/runs/46013707725) SUCCESS. PR Draft-ია; დამოუკიდებელი numerical-method review და physical x86-64/ARM64 replication კვლავ საჭიროა.
- **NOEMA-007 / PR #156:** public source URL guard გაფართოვდა double-percent-encoded credential parameter-ებისა და 
## Run 29 — source-metadata safety და cgroup mountinfo audit (2026-11-27)

- **NOEMA-007 / PR #156:** `source_url` metadata guard ამოწმებს HTTPS URL-ის hostname-ს, უარყოფს user-info credentials-ს, ცნობილ credential-like query/fragment პარამეტრებს, control characters/whitespace-ს, არასწორ port-ს და ზედმეტ parameter count-ს. ჩვეულებრივი საჯარო კატალოგის selector-ები დაშვებულია. URL-ები არ იტვირთება და source authenticity არ მოწმდება. Head `92ded19d5040631bbb73ba09fc4ee4df70f2254d`; exact-head Quality CI [46009306236](https://github.com/maisuradzee/bibmom/actions/runs/46009306236) SUCCESS; CPU-thread workflow [46009306097](https://github.com/maisuradzee/bibmom/actions/runs/46009306097) SUCCESS; mergeable=true; Draft.
- **NOEMA-005 / PR #157:** Linux kernel mountinfo path decoder გაფართოვდა kernel `seq_escape()`-ის path character set-ზე: space, tab, newline, hash და backslash. დაემატა newline/hash და literal escaped-backslash regression checks. Head `40d5bf9617f6ee6d6fc7b1d7da1748b1af429fe0`; exact-head Quality CI [46009633734](https://github.com/maisuradzee/bibmom/actions/runs/46009633734) SUCCESS; mergeable=true; Draft. Live mount namespace და ახალი timing benchmark არ ჩატარებულა.
- **PR #165:** hosted GIL/free-threaded evidence package კვლავ Draft-ია; ამ Run 29 აუდიტში მისი სრული four-artifact reproduction და exact-head status ხელახლა არ შესრულებულა.
- **PR #158:** Run 28 portfolio/status audit კვლავ ღიაა; ამ Run 29 ცვლილებებმა main-ში არაფერი გააერთიანა.
- **AquaSignal:** NEA122 payload/API, sample-level data dictionary და reuse terms კვლავ ბლოკერია; არანაირი ახალი წყლის observation არ შემოტანილა.
- **INFRA-001:** production key custody, independent trust-domain, immutable offsite retention და clean-host restore კვლავ არ არსებობს.
- **საიტი:** main snapshot-ის ბოლო დაფიქსირებული deployment წარმატებულია; PR branch-ების ცვლილებები ჯერ გამოქვეყნებული არ არის.

სრული მეთოდოლოგია, source classification, შეზღუდვები და შემდეგი პრიორიტეტები: [Run 29 audit](run-audits/2026-11-27-run-29.md).

---

## Run 19 — exact research/engineering PR state

- **Main base snapshot:** `84512d4fa57235b06842568ef933a72b2edcd698`.
- **PR #117 — NOEMA-007 mobile-inclusive AER sampling pre-registration:** head `75abf94f3d7c9cc905415844ce60a06614699a6b`; [quality CI 45947883409](https://github.com/maisuradzee/bibmom/actions/runs/45947883409) SUCCESS; [actual CPU-thread workflow 45947883396](https://github.com/maisuradzee/bibmom/actions/runs/45947883396) both GIL-enabled and free-threaded jobs SUCCESS; GitHub mergeable=true. Draft; not merged pending independent accessibility/privacy review and a competent-authority event-review mandate.
- **PR #118 — INFRA-001 restore attestation gate:** current head `aea303043083a33846704a92fcd148ed004ec9aa`; source metadata refreshed to TUF v1.0.37 (last modified 2026-10-08). Exact-head quality CI [45948345409](https://github.com/maisuradzee/bibmom/actions/runs/45948345409) SUCCESS; exact-head CPU-thread workflow [45948345376](https://github.com/maisuradzee/bibmom/actions/runs/45948345376) — GIL-enabled and free-threaded jobs SUCCESS. GitHub mergeable=true. Draft; not merged pending independent security review, recovery-owner assignment and a permissioned clean-host restore drill.
- **Superseded drafts:** PR #115 closed in favor of #117; PR #116 closed in favor of #118. Their replacement branches were recreated from the current main base; no code was merged from the superseded drafts.
- **Open PRs at this snapshot:** 19 research/engineering PRs plus status/audit PR #119 (20 total); **open Issues:** 0. Research catalogue remains 1 Preliminary / 0 Published.
- **Deployment:** neither research PR was merged; no Pages deployment is claimed for either PR branch. Latest verified Pages deployment remains the c507a91 main snapshot above.

## მიმდინარე მდგომარეობა

| კომპონენტი | მდგომარეობა | მტკიცებულება |
|---|---|---|
| NOEMA mission/autonomy core | შეზღუდული, ტესტირებადი foundation | noema_core/mission.json, mission.py, jobs/worker/workflow/scheduler/supervisor/service |
| DISCOVERY · RESEARCH · INNOVATION | ერთიანი სამუშაო მოდელი | docs/NOEMA_OPERATING_MODEL.md |
| NOEMA-005 numerical reduction | active / preliminary | PR #87-ის ორი 96 MiB KVM raw JSON ანგარიში დამოუკიდებლად გადაითვალა run 19-ში; source SHA და cgroup პარამეტრები ემთხვევა. Neumaier-state median speedup ორ გაშვებას შორის 12.2–17.5%-ით იცვლება worker-ის მიხედვით; ერთი virtualized x86-64 host, 4-CPU quota. ფიზიკური hardware და representative workload ჯერ არ არის. |
| NOEMA-006 AquaSignal | active / prototype | Main-ში NEA122 catalogue metadata და NEA 2021–2025 RAR direct URL; PR #108-ში Article 32(3) NEA data-request route, Article 31(3) NFA role და Resolution No.424 registry boundary. Archive და sample-level payload კვლავ უცნობია; PR #108 Draft-ია. |
| NOEMA-007 Last-Mile Action Gap | active / draft | PR #112 retains the mobility/AER finding-register proposal; PR #117 adds a pre-registered sampling contract and semantic validator for distinct resident/time-location/partner/service-point/endpoint frames, probability-only population estimates and separate endpoint/person denominators. Exact-head quality CI 45947883409 and both CPU-thread jobs 45947883396 SUCCESS. Synthetic fixtures only; no Georgian event/field pilot. |
| NOEMA-INFRA-001 reliability | active / engineering | Main retains local manifest/hash/signature verification; PR #101 is the single-host high-water reference model; PR #118 adds a strict restore-attestation contract and distinguishes local round-trip from offsite clean-host completeness. Current TUF v1.0.37 head passed exact-head quality CI 45948345409 and both CPU jobs in 45948345376. No provider, external high-water authority or clean-host restore is deployed. |
| საჯარო კვლევითი კატალოგი | 1 preliminary, 0 published | data/research.json; Draft კვლევები არ არის Published. |
| Main quality CI | Last verified SUCCESS | run 45946337600 — exact main snapshot c507a91a213435cf6992abf37c233426882cb973; later current main 84512d4fa57235b06842568ef933a72b2edcd698 is not independently verified in this run. |
| GitHub Pages | Last verified DEPLOYED | run 45946337647 — build და deploy SUCCESS exact main snapshot c507a91a213435cf6992abf37c233426882cb973-ზე; 84512d4 current main snapshot-ის deployment ჯერ დაუდასტურებელია. https://maisuradzee.github.io/bibmom/ |
| Supabase | NOEMA-სთვის ახალი პროექტი არ შექმნილა | Git-ით ვერსიაკონტროლირებადი JSON/SQLite reference architecture; სხვა პროექტის ბაზა არ გამოიყენება. |

## Run 18 — ზუსტი PR და CI მდგომარეობა

- **PR #87 — NOEMA-005 memory-backed native reduction:** head `87b4253bac196714e1637226df427a9afafc9fd3`; [quality CI 45945835133](https://github.com/maisuradzee/bibmom/actions/runs/45945835133) SUCCESS. Added two raw local KVM JSON reports and five regression tests. The exact C source blob/SHA-256 was checked against PR #87's source revision. The PR is still based on `b97b30de2c4a25127c81f3ca601203104f9421fd`, behind current main; GitHub reports `mergeable=false`. The original source-revision benchmark and CPU-thread workflows remain documented separately; no physical-host claim is made.
- **PR #112 — NOEMA-007 mobility-aware early-warning inclusion:** head `ba0839cfd76efb023a9c8e78604028eff0ea250e`; [quality CI 45945550160](https://github.com/maisuradzee/bibmom/actions/runs/45945550160) and [CPU-thread workflow 45945550181](https://github.com/maisuradzee/bibmom/actions/runs/45945550181) SUCCESS. Added the AER method note, closed public-safe finding-register schema and eight synthetic schema tests. It was based on main `0a6dbe4c4c0c18f49540f966c89d6b53b99425bf`; after PR #113 advanced main to `c507a91a213435cf6992abf37c233426882cb973`, GitHub reports `mergeable=false`. It remains Draft pending rebase, exact-head CI, independent review and a permissioned Georgian event-review mandate.
- Earlier validation failures on these branches were corrected: draft metadata/headings now satisfy the repository validator; the local benchmark reports are stored as validated JSON (not the first failed compressed representation). Final-head CI above is the authoritative result.
- **Main snapshot:** quality CI [45934655564](https://github.com/maisuradzee/bibmom/actions/runs/45934655564) and Pages build/deploy [45934655643](https://github.com/maisuradzee/bibmom/actions/runs/45934655643) SUCCESS on exact main `0a6dbe4c4c0c18f49540f966c89d6b53b99425bf`. No research PR was merged in run 18; no Pages deployment was claimed for PR branches.

## Run 17 — ზუსტი PR და CI მდგომარეობა

- **PR #108 — AquaSignal Georgia water-data access:** head `abcc7c0b913ea9f962747e1f02b653c26d0d3b03`; [quality CI 45934314385](https://github.com/maisuradzee/bibmom/actions/runs/45934314385) and [CPU-thread workflow 45934314263](https://github.com/maisuradzee/bibmom/actions/runs/45934314263) SUCCESS; original base at PR creation `2291b3bbe326ab2d8416023acdb05bfabd807e2d`; after main advanced to `cc2825245e336b170b54edd241920acd3670b30b`, branch content was synchronized with the run-17 status/audit files; GitHub reports mergeable=true. Open Draft; no request sent or personal data imported. Adds the Article 32(3) NEA request route, Article 31(3) NFA responsibility and Resolution No.424/NEA registry privacy and coverage boundaries. No request was sent and no personal data was imported.
- **PR #109 — NOEMA-007 statutory flood-risk roles:** head `0d398cb2ab3dc436a9ee4b4e56babd712c44dfe9`; [quality CI 45934321333](https://github.com/maisuradzee/bibmom/actions/runs/45934321333) and [CPU-thread workflow 45934321337](https://github.com/maisuradzee/bibmom/actions/runs/45934321337) SUCCESS; original base at PR creation `2291b3bbe326ab2d8416023acdb05bfabd807e2d`; after main advanced to `cc2825245e336b170b54edd241920acd3670b30b`, branch content was synchronized with the run-17 status/audit files; GitHub reports mergeable=true. Open Draft; no official maps or event data ingested. Adds the Article 34 role split and distinguishes flood-specific statutory maps/plans from the eleven-basin multi-hazard programme. No official maps or event data were ingested.

- Main quality CI [45934165599](https://github.com/maisuradzee/bibmom/actions/runs/45934165599) and Pages build/deploy [45934165591](https://github.com/maisuradzee/bibmom/actions/runs/45934165591) succeeded on exact main `cc2825245e336b170b54edd241920acd3670b30b`.
- Existing Draft PRs #99/#100/#101, #103/#104, #85, #91/#93 and #87/#88 use older base snapshots and require current-main refresh plus exact-head CI before merge consideration. Research PRs remain unmerged.

- **PR #110 — run-17 audit/status:** merged as `cc2825245e336b170b54edd241920acd3670b30b`; exact-head quality CI 45934072779 and CPU-thread workflow 45934072768 succeeded; post-merge main quality CI 45934165599 and Pages build/deploy 45934165591 succeeded.

## Run 16 — ზუსტი PR და CI მდგომარეობა

### ახალი კვლევითი სამუშაო

- **PR #103 — NOEMA-007 Georgia heat-health readiness:** current head `bcd205d7837f901be19098c6780fa2b56e8ddd95` (supersedes earlier `e9172ddfebb047f0ddc4295dc31e914d9dfbd8b0`); [quality CI 45928568372](https://github.com/maisuradzee/bibmom/actions/runs/45928568372) SUCCESS; [actual CPU-thread workflow 45928568397](https://github.com/maisuradzee/bibmom/actions/runs/45928568397) — GIL-enabled და free-threaded jobs SUCCESS. Draft; primary NCDC guidance, formal plan status, authorized aggregate data და independent public-health/privacy review აკლია.
- **PR #104 — NOEMA-005 ARM64 scaling analysis:** head `d7c4f4b315a3b8f5fae83961f762cf87f9bf9979`; [quality CI 45928005822](https://github.com/maisuradzee/bibmom/actions/runs/45928005822) SUCCESS. ეს არის frozen summary-ის derived analysis და არა ახალი CPU experiment. Draft; raw ARM64 reports, controlled physical hardware და external review კვლავ საჭიროა.

### არსებული ღია Draft PR-ები

- **PR #99 — NOEMA-005 hosted rerun archive:** head `6b1f3478b6d02ebf127fcfd5bc0f9dbbc4775ec0`; quality CI 45916546335 და CPU-thread workflow 45916546277 SUCCESS. Base snapshot 5829188241; current main-ზე refresh/revalidation საჭიროა.
- **PR #100 — NOEMA-007 Georgia multi-hazard spatial catalogue:** head `e407d87bf99d3aec96416d706e94c6fd5b52f36d`; quality CI 45921999557 SUCCESS. Base snapshot 5829188241; current main-ზე refresh/revalidation საჭიროა.
- **PR #101 — INFRA-001 local high-water reference:** head `8102e874604c40476c08e4638943d82a1217a7ca`; quality CI 45922148800 და CPU-thread workflow 45922148866 SUCCESS. Base snapshot 5829188241; current main-ზე refresh/revalidation საჭიროა; independent security/architecture review და separate trust-domain owner აკლია.
- **PR #93, #91, #88, #87, #85, #46, #27, #7, #5:** ღია Draft/engineering proposals; თითოეულს სჭირდება scope triage, current-main refresh და შესაბამისი exact-head revalidation იქამდე, სანამ merge განიხილება.
- **PR #102, #105 და #106:** გაერთიანებულია main-ში; PR #95 დახურულია როგორც superseded by #101.

არცერთი PR #99–#104 არ გაერთიანებულა ამ ციკლში. Draft სტატუსი შენარჩუნებულია იქ, სადაც დამოუკიდებელი რეცენზია, ავტორიზებული მონაცემი ან production trust boundary ჯერ არ არსებობს.

## შემდეგი პრიორიტეტები

1. NOEMA-005: შეინახოს ARM64 raw artifacts მათი 2026-12-26 retention expiry-მდე; შემდეგ ჩატარდეს მინიმუმ 20 repetition თითო კონფიგურაციაზე კონტროლირებად ARM64/x86-64 hardware-ზე, RSS/native allocation და memory bandwidth-ის ცალკე გაზომვით.
2. NOEMA-007: მოიპოვოს NEA heat-warning metadata, ოფიციალური heat-health plan-ის სტატუსი, primary NCDC guidance და controller-approved aggregate MNCH/heat-exposure data.
3. AquaSignal: მოიპოვოს NEA 2021–2025 RAR-ის ოფიციალური ხელმისაწვდომი ასლი, SHA-256, file inventory, data dictionary და reuse terms.
4. INFRA-001: დამოუკიდებელი trust-domain owner და security review-ის გარეშე არ განხორციელდეს production anti-rollback claim, provider adapter ან key custody.
5. ძველი PR #99/#100/#101 განახლდეს current main-ზე ცალკე branch-ებით და exact-head CI-ით; არ მოხდეს ავტომატური merge მხოლოდ იმიტომ, რომ ძველი head-ის CI წარმატებული იყო.

## უსაფრთხოება და გამოქვეყნება

- საჯარო საცავში არ დამატებულა პირადი, კონფიდენციალური, ოპერატიული ან ლიცენზიით შეზღუდული მონაცემი.
- NOEMA-007-ის heat-health addendum არ შეიცავს app telemetry-ს, IP/location/device identifiers-ს ან individual health records-ს.
- NOEMA-005 addendum იყენებს მხოლოდ უკვე commit-ებულ frozen summary JSON-ს.
- No new Supabase project was created; no other project's database was used.
- No research item was promoted to Published; independent review remains required.


## Run 20 — 2026-11-27

- **AquaSignal / NOEMA-006:** [PR #123](https://github.com/maisuradzee/bibmom/pull/123), head `aaceb0fc085fc3ade38ba94c324734210444b6a8`, Draft, mergeable=true. Added published-aggregate denominator audit: 2020 national/regional counts 502/500; 2021 599/621; 2022 and 2023 reconcile. The 2023 JECM 49.5% vs UNECE/WHO 44.5% remains unresolved. Quality CI 45951993138 and CPU-thread workflow 45951993172 SUCCESS.
- **NOEMA-005:** [PR #124](https://github.com/maisuradzee/bibmom/pull/124), head `cbe526f4aa90c93ed609e6f2dbb54c3079a01743`, Draft, mergeable=true. Frozen OpenMP report audit found 9/80 paired CPU/wall ratios above 4.05 across five cases, max 13.287713, despite four reported effective CPUs. Neumaier accuracy remains 40/40; naive 0/40. Quality CI 45952298256 and dedicated audit workflow 45952298265 SUCCESS.
- **NOEMA-007:** PR #121 head `1c8069a0c2114c816ba89b9a2228d289e3f8642a`; Quality CI 45948750137 and CPU-thread workflow 45948750310 SUCCESS; Draft.
- **INFRA-001:** PR #122 head `794c08716d0a4c216e4d9958e9fe79792019e03d`; Quality CI 45948753708 and CPU-thread workflow 45948753734 SUCCESS; Draft.
- Main `68d1aefbf8fa32d8bfecbfca798eadc7eb2c36a9`: Quality CI 45951718946 SUCCESS; Pages build/deploy 45948563354 SUCCESS. Catalogue remains 1 Preliminary, 0 Published. At the audit snapshot before this status PR there were 22 open PRs and 0 open non-PR issues. No merges, no new Supabase project, and no other project's database used.
- Full methods, source boundaries, limitations, file list and next steps: [Run 20 audit](run-audits/2026-11-27-run-20.md).


## Run 21 — 2026-11-27

- **AquaSignal / NOEMA-2026-006:** [PR #123](https://github.com/maisuradzee/bibmom/pull/123), head `487ff547f6a8b456d4c336a616538020df134b34`, Draft, mergeable=true. Source metadata and portfolio now distinguish the Government of Georgia's UNECE/WHO submission from an independent survey; the report says Georgia is not a Party to the Protocol and did not set 2022–2024 target indicators. Sample-source field, E. coli denominator and urban/rural rows are blank; small rural systems were included in 2024. The 2023 JECM 49.5% and government narrative 44.5% remain unreconciled. Exact-head Quality CI 45961315691 and CPU-thread workflow 45961315674 SUCCESS.
- **NOEMA-005:** [PR #124](https://github.com/maisuradzee/bibmom/pull/124), current observed head `9b42586ef21a6371a881dcae191dd9404075c5b0`, ready for review, mergeable=true. The v2 frozen gzip archive was restored to the deterministic 8,533-byte object matching the manifest; exact-head Quality CI 45961553472 and OpenMP audit 45961553450 SUCCESS; actual CPU-thread workflow 45961553457 was IN PROGRESS at the last check.
- **NOEMA-005 cgroup follow-up:** [PR #126](https://github.com/maisuradzee/bibmom/pull/126), head `d294403ce85d1f01b83e2d5d9b03205ea7a83edd`, Draft, stacked on PR #124. Added a synthetic test for unknown worker cgroup membership and a research note. It must be refreshed against the final parent head and exact-head CI rerun before merge.
- **NOEMA-007:** remains Draft; no authorized Georgian event/after-action data or field partner was obtained in this run.
- **INFRA-001:** remains engineering/Draft; separate trust-domain owner, key custody and clean-host restore evidence remain missing.
- Main snapshot `563cad6fed0c18583f09471e88ea55d5d5c51078`: Quality CI 45957075745 SUCCESS; Pages build/deploy 45957075729 SUCCESS. At this audit snapshot: 22 open PRs, 0 open non-PR issues; catalogue 1 Preliminary, 0 Published. No research item was promoted to Published.
- Full methods, evidence labels, source links, limitations and next steps: [Run 21 audit](run-audits/2026-11-27-run-21.md).


## Run 22 — 2026-11-27

- **Main:** `736012774f411f64e674488fcffaa6aa35680008`. Quality CI [45964685524](https://github.com/maisuradzee/bibmom/actions/runs/45964685524) SUCCESS; Pages build/deploy [45964685539](https://github.com/maisuradzee/bibmom/actions/runs/45964685539) SUCCESS.
- **NOEMA-005:** [PR #124](https://github.com/maisuradzee/bibmom/pull/124) merged at `fa711306d5eb588d1c9e97b207d8358c879fd04a`; [PR #126](https://github.com/maisuradzee/bibmom/pull/126) merged at `fc4b44f768ff5d1256c6f1e5209925cababcd868`. Cross-architecture native results: full Neumaier state and exact superaccumulator rounded correctly in 40/40 cases on both x86-64 and ARM64; naive partials and pairwise tree were 0/40 on both. Python Neumaier-state was 48/48 per environment, but median speedup stayed below 1.0 in all four runner/runtime cells. Hosted-runner, synthetic-workload evidence only; no physical-device or application-workload claim.
- **INFRA-001:** [PR #122](https://github.com/maisuradzee/bibmom/pull/122) merged at `736012774f411f64e674488fcffaa6aa35680008` after exact-head Quality CI [45964506253](https://github.com/maisuradzee/bibmom/actions/runs/45964506253) and both CPU-thread jobs [45964506283](https://github.com/maisuradzee/bibmom/actions/runs/45964506283) succeeded. This is a pure restore-attestation completeness gate with ten synthetic tests, not a real offsite restore or production anti-rollback service.
- **AquaSignal / NOEMA-2026-006:** [PR #128](https://github.com/maisuradzee/bibmom/pull/128) is Draft, current head `272f3a25e402ae26da259f90bd395c3d6af5aa0b`, mergeable=true. Exact-head Quality CI [45964721254](https://github.com/maisuradzee/bibmom/actions/runs/45964721254) SUCCESS. New evidence-led question: public access and comprehensibility of authorized drinking-water results. Public Defender's 2025 report records monitoring visits in five regions, 35 villages and 15 municipalities and recommends a unified information platform plus supplementary channels. This is not a nationally representative sample. JECM's 2023 49.5% and the Government-submitted 44.5% remain unreconciled.
- **NOEMA-007:** remains active/Draft. No authorized Georgian warning-event/after-action aggregates, event-review mandate or field partner were obtained in this run.
- **HadCRUT5 coverage validation:** separate workflow [45963513863](https://github.com/maisuradzee/bibmom/actions/runs/45963513863) failed on the `fa711306` snapshot: sigma RMSE 0.0003516123 °C, max absolute difference 0.0006968631 °C versus 0.0005 °C tolerance; area-fraction max difference was only 3.44e-8. No tolerance was relaxed. The exact ERA5/RMS method, regridding and source-series version require reconciliation before combined-trend results are used.
- **Portfolio:** four active streams (AquaSignal, NOEMA-005, NOEMA-007, INFRA-001); no new stream added and none marked complete. Catalogue remains 1 Preliminary, 0 Published. At this snapshot: 21 open PRs and 0 open non-PR issues. PRs #121/#123 and older drafts still need current-main review/rebase before any merge.
- No personal, household, sample-level, health, private-well or credential data was added. No new Supabase project was created and no other project's database was used.
- Full evidence classifications, methodology, source links, limitations, file/commit list and next steps: [Run 22 audit](run-audits/2026-11-27-run-22.md).



## Run 23 — 2026-11-27

- **Main snapshot:** `0135a361a03b7e213225e2ef4ba5adb922c4d044`. Quality CI [45965380543](https://github.com/maisuradzee/bibmom/actions/runs/45965380543) SUCCESS; Pages build/deploy [45965380585](https://github.com/maisuradzee/bibmom/actions/runs/45965380585) SUCCESS. The two new research PRs below are not merged, so the deployed site remains the main snapshot above.
- **AquaSignal / NOEMA-2026-006:** [PR #129](https://github.com/maisuradzee/bibmom/pull/129), Draft, head `8b5198000b2a9743fd9b217a40ac1308e5328a53`, base `0135a361a03b7e213225e2ef4ba5adb922c4d044`, mergeable=true. Exact-head push Quality CI [45975883608](https://github.com/maisuradzee/bibmom/actions/runs/45975883608) and pull-request Quality CI [45975889729](https://github.com/maisuradzee/bibmom/actions/runs/45975889729) SUCCESS. Adds a closed metadata schema with required supply-type scope, same-period comparability gate, source-observation fixture, research draft and 17 focused tests; full suite: 472 tests, one skipped. WHO 2026 surveillance guidance also informs a proposed, public-safe remedial-action follow-up record. The gate refuses to compare the JECM 2023 49.5% and Government-submitted 44.5% reports while indicator definition, water matrix, standard/version, sampling frame/design, inclusion rule, method, count unit, numerator definition and denominator definition are unknown. The gate now requires all three count-semantics fields and blocks missing/mismatched definitions. It never emits a population-safety or causal claim.
- **NOEMA-007:** [PR #130](https://github.com/maisuradzee/bibmom/pull/130), Draft, head `46ce488a425da256345c41e8eac1a1d6138cbed0`, base `0135a361a03b7e213225e2ef4ba5adb922c4d044`, mergeable=true. Exact-head push Quality CI [45976110643](https://github.com/maisuradzee/bibmom/actions/runs/45976110643) and pull-request Quality CI [45976114767](https://github.com/maisuradzee/bibmom/actions/runs/45976114767) SUCCESS. Extends the aggregate survey contract with optional, backward-compatible self-reported timely-receipt fields and explicit denominators. A paired event-specific rule reference/source URL is required before computing the rate; absent source leaves the rate null. Caller-supplied privacy approval booleans are explicitly treated as unverified declarations, and the validator never authorizes publication. The timing measure is respondent recall only; endpoint receipts remain separate and no raw device logs or Georgian event data were added.
- **NOEMA-005:** [PR #132](https://github.com/maisuradzee/bibmom/pull/132), Draft, head `b4d150a94d9aebbb1ee6c36e67768a805926a22c`, base `0135a361a03b7e213225e2ef4ba5adb922c4d044`, mergeable=true. Exact-head push Quality CI [45974905412](https://github.com/maisuradzee/bibmom/actions/runs/45974905412) and pull-request Quality CI [45974913049](https://github.com/maisuradzee/bibmom/actions/runs/45974913049) SUCCESS; focused reproduction: 5 tests; full suite: 462 tests, one skipped. New hosted x86-64 AWS rerun [45972740197](https://github.com/maisuradzee/bibmom/actions/runs/45972740197) preserves raw reports and verifies input hashes/native thread identities. Full Neumaier state: 48/48 accuracy in both runtimes, but median speedup is only 0.7541x (GIL) and 0.7021x (free-threaded); no speedup claim. This remains hosted virtual hardware, not physical-device replication.
- **INFRA-001 audit:** the restore-attestation evaluator remains a metadata-completeness gate. It does not authenticate signatures, query provider retention, decrypt artifacts, or prove clean-host restoration. Independent recovery owner, key custody, external high-water authority and a permissioned clean-host restore remain outstanding.
- **NOEMA-007 discovery:** the official WMO/UNDRR 2026 report continues to show the gap between country-reported capability and end-to-end completeness: 136 countries report MHEWS, 64 report all four pillars; disaster-risk knowledge is the weakest pillar (72/136). These are country-level capability counts, not population coverage or local Georgian warning effectiveness.
- **Portfolio:** four active streams remain (AquaSignal, NOEMA-005, NOEMA-007, INFRA-001); no stream was added, paused or marked complete. The AquaSignal and NOEMA-007 portfolio changes are in Draft PRs #129 and #130; NOEMA-005 Run 23 raw reports and frozen summary are in Draft PR #132. None is yet on main. Catalogue remains 1 Preliminary, 0 Published. After merging this status audit PR, there are 23 open PRs and 0 open non-PR issues; several older Draft PRs target ancestors of current main and require separate rebase/review before any merge.
- No research PR was merged in this run. No personal, household, sample-level, health, private-well or credential data was added. No new Supabase project was created and no other project's database was used.
- Full methodology, evidence labels, source links, test outcomes, limitations and next steps: [Run 23 audit](run-audits/2026-11-27-run-23.md).


### Run 23 follow-up verification — 2026-11-27

- AquaSignal PR #129 was extended with required `count_unit`, `numerator_definition_id` and `denominator_definition_id`; missing count semantics remain null for the two Georgian 2023 reports. Exact-head CI passed at `8b5198000b2a9743fd9b217a40ac1308e5328a53`.
- NOEMA-007 PR #130 now retains the timely-receipt numerator/denominator but returns a null rate when no event-specific rule reference and HTTPS source are supplied. A provided source is explicitly not independently verified. Caller-supplied privacy approval booleans are not treated as authenticated approval, and the validator returns `publication_authorized_by_validator=false`. Exact-head CI passed at `46ce488a425da256345c41e8eac1a1d6138cbed0`.
- NOEMA-005 PR #132 was updated to `b4d150a94d9aebbb1ee6c36e67768a805926a22c`; exact-head push CI [45974905412](https://github.com/maisuradzee/bibmom/actions/runs/45974905412) and PR CI [45974913049](https://github.com/maisuradzee/bibmom/actions/runs/45974913049) passed.
- Two raw Run 23 artifact ZIPs were independently downloaded from GitHub Actions and their ZIP SHA-256 values and extracted JSON SHA-256 values matched the frozen summary. The 48-case matrices and aggregates were recomputed from raw JSON: full Neumaier state 48/48 in each runtime; median speedup 0.7541x GIL and 0.7021x free-threaded; CPU-time/wall-time >1.05 in 0/48 and 36/48 respectively. This is artifact-level reproduction of a hosted synthetic batch, not a physical-device replication.


## Run 24 — 2026-11-27

- **Main snapshot:** `ff10cbfdb9005ef75245fc95620b1fffc12bdd0c`. PR #131 (Run 23 documentation audit) was merged only after exact-head Quality CI and CPU-thread workflow success. Post-merge Quality CI [45979963023](https://github.com/maisuradzee/bibmom/actions/runs/45979963023) and Pages build/deploy [45979962723](https://github.com/maisuradzee/bibmom/actions/runs/45979962723) both succeeded for this exact SHA.
- **AquaSignal:** review of Draft PR #129 found that equal opaque definition IDs were not bound to trusted source artifacts. Follow-up Draft PR #134 adds SHA-256 and locator metadata for seven material definitions; exact-head CI [45980458985](https://github.com/maisuradzee/bibmom/actions/runs/45980458985) succeeded (22 focused tests; full suite 479). The comparator does not authenticate or fetch source documents; a trusted acquisition layer remains required. Georgian 49.5%/44.5% reports remain non-comparable.
- **NOEMA-005:** review of Draft PR #132 found that its Run 23 verifier did not enforce the full 2-layout × 4-worker × 2-partition matrix. Follow-up Draft PR #133 now validates the complete matrix, numeric bounds, thread identity, timing medians and CPU/wall flags. Final exact-head CI [45980689146](https://github.com/maisuradzee/bibmom/actions/runs/45980689146) succeeded (14 focused tests; full suite 471). Two earlier attempts failed due to the incomplete matrix model and were corrected. Original ZIP SHA remains acquisition-time metadata; the committed verifier re-hashes extracted report bytes only. No physical-device replication or speedup claim.
- **NOEMA-007:** Draft PR #130 remains active; review identified that minimum timely-receipt lead time is not yet bounded by the warning-to-action deadline window. No Georgian field data or authorized event-review mandate was obtained.
- **INFRA-001:** no production offsite/clean-host recovery proof. Independent recovery owner, key custody, external high-water authority and immutable retention remain blockers.
- **Portfolio:** four active streams; no new stream added, paused or completed. Catalogue remains 1 Preliminary, 0 Published. Repository has 25 open PRs and 0 open Issues; older drafts require individual current-main review/rebase.
- No personal, household, sample-level, health, private-well, location-tracking or credential data was added. No new Supabase project was created and no other project's database was used.
- Full findings, methodology, evidence boundaries, CI outcomes and next steps: [Run 24 audit](run-audits/2026-11-27-run-24.md).



### Run 24 follow-up verification — 2026-11-27

- Main advanced to `a48af6aae5c41575d80645b4cb9d81118c212153` after merging the Run 24 documentation audit. Exact-main Quality CI [45981086254](https://github.com/maisuradzee/bibmom/actions/runs/45981086254) and Pages build/deploy [45981086157](https://github.com/maisuradzee/bibmom/actions/runs/45981086157) both succeeded.
- NOEMA-007 follow-up [PR #136](https://github.com/maisuradzee/bibmom/pull/136) constrains the positive minimum timely-receipt lead to the warning issue-to-action-deadline interval and reports the available interval. Exact-head Quality CI [45981048842](https://github.com/maisuradzee/bibmom/actions/runs/45981048842) succeeded; 24 focused tests and 471 full-suite tests passed. PR #136 remains Draft and targets parent PR #130's branch; no field data or authority-approved rule is implied.
- Full follow-up evidence and limitations: [Run 24 follow-up audit](run-audits/2026-11-27-run-24-follow-up.md).



## Run 25 — post-revert status and evidence (2026-11-27)

- **Current main:** `0b22644bb2c669d4d152487e8b3e82a38f7843df`. PR #143 reverted an accidental direct-main write of the run audit file; the audit is being reintroduced only through a proper branch-based PR. No research code or data was committed directly to main. The corrective PR's exact-head Quality CI runs [45989720439](https://github.com/maisuradzee/bibmom/actions/runs/45989720439) and [45989759548](https://github.com/maisuradzee/bibmom/actions/runs/45989759548) both passed. The post-revert main push CI and Pages deployment are not independently verified.
- **Last verified main snapshot:** `21db09ddf1b98de6a58929c63260de16728f4ff8`; Quality CI [45981391575](https://github.com/maisuradzee/bibmom/actions/runs/45981391575) SUCCESS; Pages build/deploy [45981391564](https://github.com/maisuradzee/bibmom/actions/runs/45981391564) SUCCESS. The corrective revert restores the same content tree, but no new deployment is claimed.
- **PR #144 — AquaSignal:** head `8879ac1b0397e2f5f07c72bad6ac97e3024f01d3`, mergeable=true, Draft. Exact-head Quality CI [45990304985](https://github.com/maisuradzee/bibmom/actions/runs/45990304985) SUCCESS, including draft completeness, water-comparability schema/tests, NEA 2025 aggregate snapshot schema/tests, full Python unit suite and site/publication-boundary build. CPU-thread workflow [45990304897](https://github.com/maisuradzee/bibmom/actions/runs/45990304897) — GIL-enabled and free-threaded jobs SUCCESS.
- **PR #145 — NOEMA-007:** head `f00aa59a48458c5eea95f101b17270a7a0046049`, mergeable=true, Draft. Exact-head Quality CI [45990379296](https://github.com/maisuradzee/bibmom/actions/runs/45990379296) SUCCESS; CPU-thread workflow [45990379332](https://github.com/maisuradzee/bibmom/actions/runs/45990379332) — both runtime jobs SUCCESS.
- **PR #146 — INFRA-001:** head `1f493a9ec18d3930e3ea599a51eb4c3970bed876`, mergeable=true, Draft. Exact-head Quality CI [45990428306](https://github.com/maisuradzee/bibmom/actions/runs/45990428306) SUCCESS, including local high-water validation, full Python unit suite and site/publication-boundary build; CPU-thread workflow [45990428281](https://github.com/maisuradzee/bibmom/actions/runs/45990428281) — GIL-enabled and free-threaded jobs SUCCESS.
- **AquaSignal discovery update:** the official NEA 2025 annual-report PDF is accessible at https://nea.gov.ge/en/Download/File/1444. It reports 124 groundwater monitoring points (74 planned + 50 field-instrumental), 681 lab samples from 74 points, nitrate field work at 50 points (19 wells, 30 springs, 1 household well; NEA's source term is “საყოფაცხოვრებო ჭა”, household well), and separate surface-water monitoring at 238 points / 2,571 samples. It separately lists parameter coverage at 73 surface-water points. The 73/74 relationship is unresolved; sample counts are not a compliance numerator/denominator or safety estimate. The distinct 2021–2025 RAR announced 2026-11-26 remains inaccessible through the automated retrieval path.
- **NOEMA-007:** no Georgian event or participant data was obtained. The new lead-window contract is synthetic and mathematical only; it does not authenticate the authority or deadline, and respondent recall is not timestamp-verified receipt.
- **NOEMA-005:** no new scientific benchmark conclusion is claimed in Run 25. The CPU-thread workflows also ran on non-NOEMA-005 research branches due to repository workflow triggers; those generic CI runs are not treated as new research results. Physical x86-64/ARM64 replication, ≥20 repetitions/configuration, RSS/native allocation and memory-bandwidth measurement remain outstanding.
- **INFRA-001:** the local SQLite reference model tests single-file compare-and-advance semantics only. It is not an independent trust domain, production anti-rollback service or clean-host restore.
- **Portfolio:** four active streams remain; no fifth stream added, none paused/completed. Research catalogue remains 1 Preliminary / 0 Published. Repository: 24 open PRs, 0 open Issues.
- No personal, household, private-well, health, device, location-tracking, credential or restricted data was added. No new Supabase project was created and no other project's database was used.
- Full methodology, exact heads, evidence boundaries and next priorities: [Run 25 audit](run-audits/2026-11-27-run-25.md).


## Run 26 — post-merge portfolio and evidence audit (2026-11-27)

- **Main snapshot:** `2469d0c82e065db0a1fe1982f457a1b66fb45ba6`. PR #149 corrected the NEA nitrate point translation in the public Run 25 audit. Exact-head PR CI [45994023360](https://github.com/maisuradzee/bibmom/actions/runs/45994023360) and CPU-thread workflow [45994023267](https://github.com/maisuradzee/bibmom/actions/runs/45994023267) succeeded. Post-merge main Quality CI [45994175616](https://github.com/maisuradzee/bibmom/actions/runs/45994175616) and Pages build/deploy [45994175596](https://github.com/maisuradzee/bibmom/actions/runs/45994175596) succeeded for the exact main SHA.
- **AquaSignal:** the NEA 2025 report's Georgian term `საყოფაცხოვრებო ჭა` means household well, not household well. The corrected public audit is merged; PR #144's data/schema/tests use `control_wells` and exact-head Quality CI [45993708487](https://github.com/maisuradzee/bibmom/actions/runs/45993708487) plus CPU-thread workflow [45993708489](https://github.com/maisuradzee/bibmom/actions/runs/45993708489) succeeded. PR #144 remains Draft and needs base refresh and independent water-quality/statistical review.
- **NOEMA-005:** PR #148's malformed truncated JSON was replaced with a valid compact report preserving 48 configurations and 960 raw wall-time samples. Derived medians and speedups were recomputed from raw samples; one row changed from 1,035,946 ns / 0.322461789 to 1,034,764 ns / 0.322830133. The serial baseline wall medians remain; serial baseline process-CPU details are omitted from the compact JSON. Exact-head Quality CI [45994073404](https://github.com/maisuradzee/bibmom/actions/runs/45994073404) and [45994065722](https://github.com/maisuradzee/bibmom/actions/runs/45994065722) succeeded for head `ee822df98142ee786160a777ed6bc2fb83f25673`. This is a report-integrity correction, not a new benchmark execution or performance conclusion. PR #148 remains Draft and requires base refresh, independent numerical review and physical-device replication.
- **NOEMA-007:** PR #145 remains Draft. Its UTC timestamp and feasible minimum-lead checks passed exact-head CI [45990379296](https://github.com/maisuradzee/bibmom/actions/runs/45990379296) and CPU-thread workflow [45990379332](https://github.com/maisuradzee/bibmom/actions/runs/45990379332); synthetic validation only, no Georgian event or participant data.
- **INFRA-001:** PR #146 remains Draft. Its local SQLite high-water reference model passed Quality CI [45990428306](https://github.com/maisuradzee/bibmom/actions/runs/45990428306) and CPU-thread workflow [45990428281](https://github.com/maisuradzee/bibmom/actions/runs/45990428281); no external trust domain, production anti-rollback service or clean-host restore exists.
- **Portfolio:** four active streams remain; no fifth stream added and none paused/completed. Research catalogue remains 1 Preliminary / 0 Published. Open PRs: 25; open Issues: 0. PRs #144–#148 remain Draft/stale-base; do not merge until refreshed against current main and exact-head checks are repeated.
- **Evidence/safety:** NEA's 2025-09-18 network disclosure (72 groundwater points, 238 surface-water locations, 12 Black Sea locations) and 2025 annual report counts (74 laboratory-sampling points, 73 listed-parameter points, 124 combined reported groundwater monitoring points) are different reporting frames; no 72→74 trend or unique-site count is inferred. The 681 laboratory sample counts are not a compliance denominator or water-safety estimate. No personal, household, private-well-owner, health, device, location-tracking, credential or restricted data was added. No new Supabase project was created and no other project's database was used.
- Full methodology, source boundaries and next steps: [Run 26 audit](run-audits/2026-11-27-run-26.md).


### Run 26 post-merge synchronization

- PR #150 merged as `27edcf226bd27981c32b935d66c697321384a84c`.
- Exact post-merge main Quality CI [45994569018](https://github.com/maisuradzee/bibmom/actions/runs/45994569018) and GitHub Pages build/deploy [45994568948](https://github.com/maisuradzee/bibmom/actions/runs/45994568948) both succeeded.
- The merged Run 26 portfolio records all four active streams, source-frame distinctions, AquaSignal's corrected control-well terminology, and the NOEMA-005 frozen-report packaging/derived-metric audit.


## Run 34 — WRP 2025 independent reproduction and restore numeric hardening (2026-11-27)

- **Main before this research PR:** caf2940614b8a8d7b814cc54129fd963730ca91c. PR #180 merged the INFRA-001 finite-measurement guard. Exact-head Quality CI [46041078881](https://github.com/maisuradzee/bibmom/actions/runs/46041078881) succeeded across schema checks, all Python tests, frozen reproductions, site build and publication-boundary checks.
- **NOEMA-007:** the LRF WRP 2025 Parquet was downloaded in an ephemeral GitHub Actions runner and independently aggregated. Source commit f2b810c3c4333de6347ad2c9eade3c48ae17be4c; Git blob SHA-1 3e785688e067ded5fdfbe9b50721023ecea87826; byte length 7,070,416; local SHA-256 07b4632826e13ec1975ec977b0e057b528547c6f7805c0838abc1586b78da56b. Workflow [46041436183](https://github.com/maisuradzee/bibmom/actions/runs/46041436183), job 140649865106, artifact 15219814678. Results: 24,249 warning base; 16,996 warned; weighted warning receipt 80.011542% (publisher rounding 80.0%). Among warned: 9,479 able (63.779158%), 7,383 unable (35.759146%), 134 DK/refused (0.461696%). Georgia: 101 impacted, 99 warning-question base, below publisher n>=100 country-ranking threshold.
- **Evidence boundary:** independent arithmetic on the publisher's public microdata is not an independent survey or operational early-warning audit. Survey recall does not establish timestamp-verified delivery, comprehension, feasible action, verified protective action or avoided loss. Global estimates are not Georgian estimates. Raw microdata and respondent identifiers were not committed or uploaded; only aggregate JSON is retained.
- **CI correction:** the first PR's dedicated data workflow succeeded, but main Quality CI stopped at draft validation because the research note lacked the repository's required Georgian headings/date/status metadata. The corrected research record uses the required Georgian headings; a refreshed PR reruns the dedicated dataset workflow and all Quality CI checks.
- **Portfolio:** four active streams remain. NOEMA-007's next blocker is authorised Georgian event-level warning and after-action data. AquaSignal still needs the NEA RAR or authorised alternate PDF transfer, station/sample dictionary and reuse terms. NOEMA-005 still needs physical x86-64/ARM64 replication with at least 20 repetitions per configuration and RSS/native-memory/DRAM-bandwidth measurements. INFRA-001 still needs an independent recovery owner, trust domain and clean-host restore.
- No new Supabase project or other project's database was used. No respondent-level, private, health, location-tracking, credential or restricted data was committed.


### AquaSignal — WRP 2025 WP22443 independent reproduction

The pinned LRF WRP 2025 Parquet was downloaded on an ephemeral GitHub Actions runner. Git blob SHA-1 3e785688e067ded5fdfbe9b50721023ecea87826, byte length 7,070,416 and SHA-256 07b4632826e13ec1975ec977b0e057b528547c6f7805c0838abc1586b78da56b were verified. Workflow [46042747456](https://github.com/maisuradzee/bibmom/actions/runs/46042747456), job 140654329587, aggregate-only artifact 15221271518.

WP22443 base: 143,459 respondents, 140 countries/territories, zero missing. PROJWT-weighted code 1 (personally experienced) 7.106988%, rounded 7%; code 3 (both) 5.850209%, rounded 6%; publisher rounded sum 13%. Unrounded combined value: 12.957198%. All six response categories and DK/refused remain in the denominator.

Evidence boundary: WP22443 is self-reported serious harm over the past two years, not laboratory contamination, compliance, exposure attribution or a Georgian prevalence estimate. Only aggregate JSON was uploaded; no respondent-level records were committed. Main Quality CI first stopped at draft validation because the heading did not begin with NOEMA-; the corrected preprint now uses the required NOEMA-2026-006 title and will be rechecked in PR #183. The NEA RAR, NFA denominator and paired sample-level data remain blockers.


### NOEMA-005 — two additional hosted x86-64 real-thread run pairs

Workflow runs [46042334393](https://github.com/maisuradzee/bibmom/actions/runs/46042334393) and [46043232025](https://github.com/maisuradzee/bibmom/actions/runs/46043232025) produced four aggregate-only artifacts (48 configurations and 144 measured threaded runs per artifact; 576 runs total). Across 192 configurations: Neumaier-state was correctly rounded in 192/192 runs, scalar Neumaier in 168/192, naive scalar in 0/192. No configuration beat its matching serial baseline (0/192). Free-threaded process CPU/wall ratio exceeded 1.05 in 72/96 configurations; GIL-enabled in 0/96. Native thread counts matched requested worker counts.

Run 1 used the same AWS x86-64 runner family for both runtime modes. Run 2 used AWS for free-threaded and Azure for GIL-enabled, so Run 2 is not a matched cross-mode comparison. These are hosted x86-64 synthetic results, not physical-device or ARM64 replication. tracemalloc is Python allocation accounting only, not RSS/native memory; DRAM bandwidth was not measured. The frozen aggregate summary and four artifact ZIP/JSON hashes are in data/noema-005/threaded-run-2026-11-27-summary.json.


## Run 35 — CPU-thread evidence freeze და WRP survey-input validation (2026-11-27)

### პორტფელის მდგომარეობა

- **AquaSignal / NOEMA-2026-006 — active, preliminary:** WRP 2025 WP22443-ის pinned aggregate უცვლელია. PR #186-ის შემდეგ response code-ები მკაცრად მოწმდება: მხოლოდ integral, non-boolean და გამოქვეყნებულ კოდთა ნაკრებში არსებული მნიშვნელობები მიიღება. PROJWT წონა უნდა იყოს finite, non-negative `numbers.Real`; built-in/NumPy bool და numeric string უარყოფილია. NEA RAR/HTTPS ასლი, მონაცემთა ლექსიკონი, reuse პირობები და NFA denominator კვლავ ბლოკერია.
- **NOEMA-005 — active, preliminary:** PR #184-ით დაემატა ოთხი hosted x86-64 artifact, 192 configuration და 576 measured threaded run. Neumaier-state 192/192 correctly-rounded, scalar Neumaier 168/192, naive scalar 0/192; threaded speedup >1.0 იყო 0/192 configuration-ში. ეს hosted synthetic evidence-ია და არა physical-device ან ARM64 replication.
- **NOEMA-2026-007 — active, preliminary:** PR #185-მა გაამკაცრა warning/action response-code ტიპები რვა warning channel-ზე, WP24215-სა და WP24213-ზე; PR #187-მა PROJWT-ის numeric type validation გაამკაცრა. Pinned WRP aggregate და denominator-ები უცვლელია. საქართველოს უფლებამოსილი event-level warning/after-action მონაცემები კვლავ არ არსებობს.
- **INFRA-001 — active, engineering:** ამ ციკლში production recovery არ შესრულებულა. დამოუკიდებელი recovery owner, trust-domain, key custody, immutable offsite retention და clean-host restore კვლავ აუცილებელია.

### რეალურად შესრულებული სამუშაო

1. **NOEMA-005 — PR #184 merged** as `e7d9652b0bfb6deb99aac58686736cda99ecbad1`. Run 34-ის ოთხი aggregate-only artifact შენარჩუნდა. Exact-head Quality CI [46044459870](https://github.com/maisuradzee/bibmom/actions/runs/46044459870) და CPU-thread workflow [46044459895](https://github.com/maisuradzee/bibmom/actions/runs/46044459895) წარმატებულია. თავდაპირველი privacy test `"thread_id"` substring-ით `thread_identity` protocol აღწერას შეცდომით კრძალავდა; ტესტი გადაკეთდა recursive JSON object-key შემოწმებად. Raw native thread identifiers საცავში არ დამატებულა.
2. **NOEMA-007 — PR #185 merged** as `810da5e4b51b7b2dc5d4700e0fb90b4071e0dfdf`. Python-ში `bool` არის `int`-ის subclass და `True == 1`; ამიტომ response-code membership შემოწმება შეცვლილია strict `numbers.Integral` validation-ით. რვა warning channel, WP24215 და WP24213 უარყოფს bool და float lookalikes. Exact-head Quality CI [46044833779](https://github.com/maisuradzee/bibmom/actions/runs/46044833779) და WRP reproduction [46044833793](https://github.com/maisuradzee/bibmom/actions/runs/46044833793) წარმატებულია.
3. **AquaSignal — PR #186 merged** as `b5267cb7dd7578cc46bd1b1837ce2f77e3852abf`. WP22443 response code-ები მკაცრად მოწმდება; PROJWT წონა უნდა იყოს finite non-negative real numeric value. Exact-head Quality CI [46045040482](https://github.com/maisuradzee/bibmom/actions/runs/46045040482), AquaSignal reproduction [46045040425](https://github.com/maisuradzee/bibmom/actions/runs/46045040425) და push Quality CI [46045036687](https://github.com/maisuradzee/bibmom/actions/runs/46045036687) წარმატებულია.
4. **NOEMA-007 — PR #187 merged** as `8851e8f2d6af2abaf7cd931aaf55d1712d60007b`. PROJWT ახლა მოითხოვს `numbers.Real`-ს; უარყოფილია numeric strings, NumPy bool, NaN, ±Infinity და უარყოფითი წონები. Python/NumPy numeric scalars მხარდაჭერილია. Exact-head Quality CI [46045173173](https://github.com/maisuradzee/bibmom/actions/runs/46045173173), WRP reproduction [46045173225](https://github.com/maisuradzee/bibmom/actions/runs/46045173225) და push Quality CI [46045168260](https://github.com/maisuradzee/bibmom/actions/runs/46045168260) წარმატებულია.

### მტკიცებულების სტატუსი და შეზღუდვები

- **FACT:** Python-ის ოფიციალური დოკუმენტაცია განსაზღვრავს `bool`-ს როგორც `int`-ის subclass-ს; შესაბამისად, bool response code-ის რიცხვად მიღება რეალური ტიპური შეცდომაა. წყარო: https://docs.python.org/3/library/stdtypes.html#boolean-type
- **REPRODUCED RESULT:** Run 34-ის hosted x86-64 aggregate; 576 measured threaded runs, 192 configurations, Neumaier-state 192/192 correctly-rounded. არცერთი threaded configuration არ აჯობა matching serial baseline-ს.
- **REPRODUCED RESULT:** WRP 2025 pinned Parquet-ის warning/action და water-harm aggregate-ები dedicated ephemeral CI workflow-ებში უცვლელად მეორდება; საცავში მხოლოდ aggregate JSON ინახება.
- **INFERENCE:** strict input types ამცირებს malformed synthetic/ingestion input-ის არასწორი კლასიფიკაციის რისკს; ეს არ ცვლის უკვე დათვლილ WRP შედეგებს და არ ადასტურებს მონაცემის წარმომავლობას ან survey methodology-ს.
- **UNTESTED IDEA:** ფიზიკურ x86-64/ARM64-ზე 20+ გამეორება, RSS/native allocation, DRAM bandwidth და CPU-frequency measurements კვლავ არ ჩატარებულა.
- WRP microdata მხოლოდ ephemeral runner-ზე მუშავდება. Raw respondent rows, IDs, health details და household locations საცავში არ ინახება.
- AquaSignal-ის NEA ანგარიში/ნიტრატების მონაცემები და NOEMA-007-ის საქართველოს event-level after-action data ჯერ არ მიგვიღია.
- INFRA-001-ის production clean-host restore არ შესრულებულა. არც ახალი Supabase პროექტი შექმნილა და არც სხვა პროექტის ბაზა გამოყენებულა.

### Main validation

- Main SHA audited: `1278c856857121cb0d3bf623666fe5c495a4975c`.
- Quality CI: [46045601007](https://github.com/maisuradzee/bibmom/actions/runs/46045601007) — SUCCESS, 491 Python tests, schema/frozen-result checks, site build და publication-boundary checks.
- Pages: [46045601021](https://github.com/maisuradzee/bibmom/actions/runs/46045601021) — build/deploy SUCCESS.
- PR #184–#188 merged; მიმდინარე ღია PR-ები 38; ღია Issue 0.
- Research catalogue: 3 Preliminary, 0 Published.

### შემდეგი პრიორიტეტები

1. AquaSignal: NEA-სგან ავტორიზებული HTTPS/checksum-ით დამოწმებული ანგარიშის ასლი, sample/station dictionary, reuse terms და NFA denominator.
2. NOEMA-007: მონაცემთა კონტროლერის მიერ დამტკიცებული ქართული event-level warning/after-action aggregate-ები და წინასწარ განსაზღვრული denominators.
3. NOEMA-005: ფიზიკური x86-64/ARM64 კონტროლირებული benchmark, 20+ repetitions, RSS/native memory და DRAM bandwidth.
4. INFRA-001: დამოუკიდებელი recovery owner, trust-domain, key custody და permissioned clean-host restore.


## Run 36 — NFA 2025 access lead და restore-attestation parser hardening

### შესრულებული სამუშაო

- **AquaSignal / PR #190 (Draft):** NFA-ს ოფიციალური 2026-01-08 გვერდი დააფიქსირებს 2025 Food Department-ის ადმინისტრაციულ მაჩვენებლებს და XLSX endpoint-ს, რომელიც აღწერილია როგორც საკვებისა და სასმელი წყლის მონიტორინგის ნიმუშებში გამოვლენილი დარღვევები. XLSX payload არ ჩამოტვირთულა, არ დაიჰეშა და არ გაიხსნა. წყლის ცალკე მნიშვნელი, სრული ტესტირებული ნიმუშების frame და reuse terms უცნობია. Metadata-only JSON, closed schema, 5 test და draft note დაემატა.
- **INFRA-001 / PR #191 (Draft):** დაემატა `load_restore_attestation_bytes()` და `evaluate_restore_attestation_bytes()`: ზუსტი UTF-8 bytes, 1 MiB ზღვარი, recursive duplicate-key rejection, NaN/Infinity token rejection და object-root მოთხოვნა. დაემატა 6 synthetic regression test. ეს არ ამოწმებს evidence signatures-ს და არ ქმნის production recovery trust-domain-ს.
- **NOEMA-007:** pinned WRP 2025 warning/action reproduction run 46041436183-ის reproduce job ხელახლა შემოწმდა — SUCCESS. ახალი ქართული operational event/after-action მონაცემები არ მიგვიღია.
- **NOEMA-005 / PR #193 (Draft):** PR #190 და #191-ის CPU-thread workflow-ებიდან ოთხი hosted x86-64 artifact ჩამოიტვირთა; ZIP/report SHA-256, input hashes და native-thread counts შემოწმდა. 192 configuration / 576 measured run: Neumaier-state 192/192 სწორად დამრგვალდა, scalar Neumaier 168/192, naive 0/192. Free-threaded Neumaier-state CPU/wall >1.05 იყო 72/96 measured run-ში (24/32 configuration), GIL-enabled 0/96-ში. Median speedup PR190 free-threaded 1.145852x-დან PR191 free-threaded 0.947358x-მდე შეიცვალა; სტაბილური აჩქარება არ დასტურდება. PR193 ინახავს მხოლოდ aggregate snapshot-ს და ავიწროებს benchmark workflow path filters-ს, რათა დოკუმენტაციის PR-ებმა ახალი benchmark არ გამოიწვიოს. ფიზიკური x86-64/ARM64, RSS/native memory და DRAM bandwidth კვლავ ბლოკერებია.

### კვლევითი მიგნებები და მტკიცებულების საზღვრები

- **FACT:** NFA-ს ოფიციალური გვერდი 2025 წელს 21,874 Food Department inspection-ს, 10,521 გადამოწმებულ business operator-ს და 554 critical non-compliance operator-ს ასახელებს; იმავე გვერდიდან ხელმისაწვდომია combined food/drinking-water violations XLSX ბმული.
- **INFERENCE:** violations-only ფაილი ვერ იძლევა non-compliance prevalence-ს სრული tested-sample denominator-ისა და sampling frame-ის გარეშე.
- **HYPOTHESIS:** data-controller-approved, de-identified წყლის აგრეგატები შეიძლება გამოყენებულ იქნეს provenance-preserving მონიტორინგისთვის.
- **UNTESTED IDEA:** ავტორიზებული aggregate export-ის private staging adapter და disclosure-reviewed public output.
- NFA XLSX-ის payload, SHA-256, worksheet/column inventory, row count, water-only denominator და reuse terms უცნობია. 2025 NFA access lead არ ავსებს ცალკე 2024 E. coli მაჩვენებლის დაკარგულ მნიშვნელს.
- RFC 8259 §4 duplicate object names-ის შემთხვევაში parser-ებს შორის განსხვავებულ ქცევას აღწერს; Python 3.14 JSON decoder დოკუმენტაცია ასახელებს object_pairs_hook-სა და non-standard NaN/Infinity-ის ნაგულისხმევ მიღებას. PR #191 strict bytes API ამ ორ ambiguity-ს input boundary-ზე კეტავს.

### Exact-head CI

- PR #190 head `b7503f4c2d5f02feacfef4e4e792cacaf45f8546`: Quality CI [46048328724](https://github.com/maisuradzee/bibmom/actions/runs/46048328724) — SUCCESS, 496 Python tests; CPU-thread workflow [46048328705](https://github.com/maisuradzee/bibmom/actions/runs/46048328705) — GIL-enabled და free-threaded jobs ორივე SUCCESS. საწყისი PR-head run draft validator-ის სავალდებულო ქართული heading-ების გამო ჩავარდა; დრაფტი შაბლონს მოვარგე და ახალ exact head-ზე CI წარმატებით გავიდა.
- PR #191 head `e888bb5c445f81b4ff6ab4f1974019c86daed9f5`: Quality CI [46048363033](https://github.com/maisuradzee/bibmom/actions/runs/46048363033) — SUCCESS, 497 Python tests; CPU-thread workflow [46048363044](https://github.com/maisuradzee/bibmom/actions/runs/46048363044) — GIL-enabled და free-threaded jobs ორივე SUCCESS.
- PR #193 head `30af18b90ec4340a0c5039c8030497199210bc90`: Quality CI [46049582648](https://github.com/maisuradzee/bibmom/actions/runs/46049582648) — SUCCESS, 498 Python tests; Run 36 frozen aggregate reproduction, schema, site build and publication boundary SUCCESS. CPU-thread workflow [46049582641](https://github.com/maisuradzee/bibmom/actions/runs/46049582641) — GIL-enabled და free-threaded jobs ორივე SUCCESS. ეს workflow run PR #193-ში workflow path-filter ცვლილების დასამოწმებლად გაეშვა; მისი ახალი artifacts Run 36 snapshot-ში არ შედის.
- ორივე PR Draft-ად დარჩა; ამ ციკლში არცერთი არ გაერთიანებულა. მათი mergeability=true ამ ჩანაწერში დადასტურებული არ არის.
- Main-ის ბოლო დადასტურებული Quality CI/Pages runs ზემოთ მითითებული 1278 snapshot-ისთვისაა; მიმდინარე main 107a-ზე ახალი deployment არ დამიდასტურებია.

### უსაფრთხოება და შემდეგი ნაბიჯები

- საჯარო საცავში არ დაემატა XLSX payload, respondent-level მონაცემი, operator/personal identifier, credential, private key ან production database content.
- NFA XLSX-ის მიღებამდე საჭიროა data-controller authorization, private inspection, schema, სრული denominator, privacy review და reuse terms.
- INFRA-001-ში შემდეგი ნაბიჯია დამოუკიდებელი security review, recovery owner, separately trusted high-water service და permissioned clean-host restore.
- NOEMA-005-ის შემდეგი ნაბიჯია ფიზიკური მოწყობილობის controlled benchmark; NOEMA-007-ის — authorized Georgian warning/after-action aggregates.
- `data/research.json` main-ზე უცვლელია: 3 Preliminary, 0 Published; PR #193 branch-ში NOEMA-005 Preliminary ჩანაწერი Run 36-ის ახალი aggregate-ებით განახლდა. `RESEARCH_STANDARD.md` და `research/TEMPLATE.md` გადამოწმდა; ახალი Published კვლევა არ შექმნილა.

## Run 37 — scheduled research and engineering audit (2026-11-27)

### Work performed

- **AquaSignal:** added a metadata-only record for the National Food Agency's 2026-08-12 notice about critical hygiene/infrastructure nonconformities and suspension of a drinking-water/lemonade production process in Zugdidi. The public record omits the business name, exact street address, tax identifier and personal data. The notice does not report laboratory water results, sample count, analytes or a denominator; no contamination or prevalence claim is made.
- **NOEMA-005:** audited the Run 36 sanitized artifact snapshot and found that full Linux kernel/glibc platform strings remained in the public runner metadata, contrary to the evidence-minimization intent. PR #193 was corrected to keep only a coarse AWS/Azure hosted-runner family; detailed platform strings and raw thread/process identifiers are excluded. Original ZIP/report hashes and numeric measurements are unchanged. The corrective exact-head CI is pending.
- **NOEMA-007:** re-opened WMO's 2026 MHEWS report page and UNDRR/WMO's 2026-11-12 COP31 update. Source-reported context: 136 countries reported MHEWS as of August 2026; fewer than half had all four pillars; countries with substantial/comprehensive systems had nearly sixfold lower disaster death rates than countries with limited/moderate systems. This is an observational cross-country association, not a causal estimate or Georgian result. PR #194 adds strict URL hygiene to the aggregate warning/evidence-source validator; URLs are not fetched.
- **INFRA-001:** reviewed the strict UTF-8 bytes parser in PR #191. It remains a Draft security change pending independent review; production key custody, offsite retention and clean-host restore remain unimplemented.

### Portfolio and evidence state

- Four active streams remain: AquaSignal, NOEMA-005, NOEMA-007 and INFRA-001.
- No new fifth stream was added.
- No research was promoted to published.
- WRP respondent-level data, private identifiers, raw NFA workbooks, raw thread IDs and secrets were not committed.
- No Supabase project was created and no other project's database was used.

### Pull requests and validation

- PR #190 now includes the metadata-only NFA 2026 inspection event in addition to the 2025 XLSX access lead; exact-head CI is pending.
- PR #193 now minimizes public runner identity; the first CI attempt caught a test assertion that also matched explanatory prose. The assertion was narrowed and a fresh exact-head run is pending.
- PR #194 adds credential-bearing URL rejection for warning and evidence-source URLs; exact-head CI is pending.
- PR #192 carries this portfolio/status synchronization and the Run 37 audit. No new merge or Pages deployment is claimed in this audit.

### Next priorities

1. Obtain an authorized NFA/NEA sample-level data export and its denominator, dictionary, QA/QC and reuse terms.
2. Complete exact-head CI and review for PR #193; retain physical x86-64/ARM64 replication as an external blocker.
3. Run exact-head tests for PR #194 and request independent privacy/GIS/DRR review.
4. Keep PR #191 Draft until independent security review; later require a permissioned clean-host restore before any offsite readiness claim.


### AquaSignal additional official NFA source review

The NFA 2026 State Control Programme (official PDF, accessed 2026-11-27) plans 550 base drinking-water samples: K=1.5 × A=365 = 547.5, rounded to 550, plus approximately 200 additional bottled-water samples, total 750 planned. It also says monitoring of produced bottled-water volume is not planned. These are programme targets, not actual sample counts or results.

The NFA 2026-09-25 Tbilisi kindergarten investigation update reports approximately 70 inspected facilities and 694 combined food/drinking-water samples. It separately reports 129 food samples tested with no violations. The 694 count is not a water-only denominator; the 129 compliant results are food-only. Water-only sample counts and results remain unavailable. No claim is made that drinking water caused the reported norovirus-associated gastroenteritis cases.

### Run 37 validation update

- PR #193 exact-head Quality CI and CPU-thread workflow both succeeded after replacing full runner platform strings with coarse provider-family metadata.
- PR #194 exact-head Quality CI and CPU-thread workflow both succeeded; its URL hygiene guard remains Draft pending independent review.
- PR #190 and PR #192 had new commits after their first CI attempts; latest exact-head checks are being re-evaluated. No Main merge or deployment is claimed from those Draft PRs.


### Main merge update — 2026-11-27

- PR #193 (NOEMA-005 Run 36 artifact reproduction and public runner metadata minimization) merged as `58fe694a4656c1ca020d096af279d1a9eb752e91`. Research remains Preliminary; no peer-reviewed publication claim is made.
- PR #190 (AquaSignal NFA 2025/2026 source access and metadata) merged as `e079dc8141c6a763f1eb79e13c5a56f8f0707c90`. The 750 sample figure remains a plan target, and the 694 investigation count remains combined food/water; actual water-only counts/results are not available.
- PR #192 is refreshed onto the latest main and carries Run 37 portfolio/audit updates; exact-head CI is pending.
- PR #191 remains Draft pending independent security review. PR #194 remains Draft pending fresh exact-head CI and independent privacy/GIS/DRR review.
- Main CI and Pages deployment for the new main tip must be checked separately; no deployment is claimed until its deploy job succeeds.


### Verified Main CI and deployment — 2026-11-27

Main commit `e079dc8141c6a763f1eb79e13c5a56f8f0707c90` passed NOEMA Quality CI run [46056954547](https://github.com/maisuradzee/bibmom/actions/runs/46056954547) and GitHub Pages deployment run [46056954562](https://github.com/maisuradzee/bibmom/actions/runs/46056954562). The site is updated to this exact Main commit.

PR #192 portfolio synchronization head `bcc7f93d95236a880f2b4ebfd0a47a96e2552a03` passed exact-head Quality CI run 46057020903. PR #191 head 1a7d4cc and PR #194 head 24e462d are rebased onto current Main; their new exact-head Quality CI runs are in progress. PR #190 and PR #193 are merged.


## Run 37 — final post-merge status (2026-11-27)

### Main

- Main SHA: `4651645c16b5198723b519d47f841d4523be78f0`.
- NOEMA Quality CI: [46057489444](https://github.com/maisuradzee/bibmom/actions/runs/46057489444) — SUCCESS, 524 Python tests, schema/frozen-result checks, site build and publication-boundary checks passed.
- GitHub Pages: [46057489440](https://github.com/maisuradzee/bibmom/actions/runs/46057489440) — SUCCESS for the exact Main SHA above.
- Site build: 0 published, 3 preliminary; drafts remain outside the public Pages artifact.

### Merged research changes

- PR #193 — NOEMA-005 Run 36 artifact reproduction and public runner identity minimization; merged as `58fe694a4656c1ca020d096af279d1a9eb752e91`.
- PR #190 — AquaSignal NFA 2025/2026 source access and metadata; merged as `e079dc8141c6a763f1eb79e13c5a56f8f0707c90`.
- PR #192 — Run 37 research portfolio, source metadata, draft notes and audit; merged as `4651645c16b5198723b519d47f841d4523be78f0`.

### Remaining Draft work

- PR #194 — URL credential hygiene for NOEMA-007; exact-head Quality CI passed at `24e462dd7e54546f4379159c9b7e6059f657e3fa`; independent privacy/GIS/DRR review remains pending.
- PR #191 — strict restore-attestation JSON ingestion; latest head `88a6e3e3f7934cef625008fbd20b4121b88e376c` has exact-head Quality CI in progress; independent security review remains pending.

### Portfolio

Four streams remain active: AquaSignal, NOEMA-005, NOEMA-007 and INFRA-001. No fifth stream was added. No study was promoted to Published. The repository currently has 40 open PRs and 0 open Issues.


### Remaining Draft PR validation update

- PR #191 latest head `88a6e3e3f7934cef625008fbd20b4121b88e376c`: exact-head Quality CI [46057543397](https://github.com/maisuradzee/bibmom/actions/runs/46057543397) — SUCCESS. The parser normalizes a mocked RecursionError into the domain validation error; independent security review remains pending.
- PR #194 head `24e462dd7e54546f4379159c9b7e6059f657e3fa`: exact-head Quality CI [46057083661](https://github.com/maisuradzee/bibmom/actions/runs/46057083661) — SUCCESS. URL hygiene is documented in RESEARCH_STANDARD; independent privacy/GIS/DRR review remains pending.
- Neither Draft is merged or treated as Published.


## Run 38 audit reference

Detailed audit: [docs/run-audits/2026-11-28-run-38.md](run-audits/2026-11-28-run-38.md). Frozen NOEMA-005 aggregate and reproduction: [summary](../data/noema-005/experiment-002-summary.json), [script](../scripts/reproduce_noema005_experiment_002.py).

Run38 AquaSignal historical baseline/legal crosswalk details: [research draft](../research/drafts/NOEMA-2026-006-nea-2021-2025-groundwater-report-access-lead-2026-11-28.md) and [structured record](../data/noema-006/nea-2021-2025-groundwater-report-access-lead.json).

## Run 38 final merge record

- PR #213 merged at `b3b347bec68e8c22f2781476d55148d576ae028a`.
- Exact-head Quality CI: [46068511890](https://github.com/maisuradzee/bibmom/actions/runs/46068511890) — SUCCESS, 578 Python tests, schema validation, frozen-result reproduction, publication-boundary checks and site build (0 Published, 3 Preliminary).
- Run 39 repository query found 38 open PRs and 0 open Issues; most remaining PRs are legacy Drafts on older base SHAs and need individual triage. No bulk closure was performed.
- Post-merge Main Quality CI [46068624666](https://github.com/maisuradzee/bibmom/actions/runs/46068624666) and Pages [46068624734](https://github.com/maisuradzee/bibmom/actions/runs/46068624734) both succeeded for `b3b347bec68e8c22f2781476d55148d576ae028a`.


## Post-Run38 research-standard synchronization

- PR #214 merged the final portfolio/status synchronization at `8f6203c9a7d671a57c63ec34231b69d60338edc2`.
- PR #215 adds the five-label evidence taxonomy and a template-contract test; final exact-head Quality CI run 46069188841 passed 584 tests and site build (0 Published, 3 Preliminary).
- Main Quality CI [46068888158](https://github.com/maisuradzee/bibmom/actions/runs/46068888158) and Pages [46068888182](https://github.com/maisuradzee/bibmom/actions/runs/46068888182) both succeeded for `8f6203c9a7d671a57c63ec34231b69d60338edc2`.


## Final evidence-standard merge record

- PR #215 merged at `9d2841be14be7fd56b498c0aaac9d1410a585ef8`.
- Final exact-head Quality CI: [46069188841](https://github.com/maisuradzee/bibmom/actions/runs/46069188841) — SUCCESS, 584 Python tests, publication-boundary checks and site build (0 Published, 3 Preliminary).
- This final PR head included the template/standard contract and the post-Run38 status/audit synchronization.
- Run 39 repository query found 38 open PRs and 0 open Issues before the Run 39 audit PR; legacy Drafts require per-PR review.
- Main Quality CI [46069295590](https://github.com/maisuradzee/bibmom/actions/runs/46069295590) and Pages [46069295569](https://github.com/maisuradzee/bibmom/actions/runs/46069295569) both succeeded for `9d2841be14be7fd56b498c0aaac9d1410a585ef8`.


## Run 39 — portfolio, source and engineering audit (2026-11-28)

### Main and CI

- Run 39 audit base Main SHA: `b7c976c481da47470423b219b8e3184c25d09395`.
- Main Quality CI [46069627415](https://github.com/maisuradzee/bibmom/actions/runs/46069627415): SUCCESS, 584 Python tests; schema validation, frozen-result reproduction, benchmark smoke tests, site build and publication-boundary checks passed.
- GitHub Pages [46069627539](https://github.com/maisuradzee/bibmom/actions/runs/46069627539): SUCCESS for the exact Main SHA; site reports 0 Published and 3 Preliminary.
- Repository snapshot before the Run 39 audit PR: 38 open PRs and 0 open Issues. Most remaining PRs are legacy Drafts based on earlier main snapshots; no bulk closure was performed because relevance and supersession need per-PR review.

### Completed research/infrastructure changes

- **AquaSignal — PR #213 merged** as `b3b347bec68e8c22f2781476d55148d576ae028a`. The ENI SEIS II East / EEA C11 indicator records NEA-provided groundwater nitrate data for 2016–2017: 34 of 45 monitoring sites had data, sampling was twice per year, 33/34 site averages were above 10 mg NO3/L by the indicator's “all except one” statement, and all reported averages were below 50 mg NO3/L. Western sites were reported below 1 mg NO3/L, but their count and raw site/sample values are not supplied. This is historical aggregated context, not a 2026 exposure estimate. Matsne Government Decree №58/2014 sets 50 mg/L as NO3- and 0.2 mg/L as NO2- for water within its stated scope; WHO 2026 nitrite guidance of 3 mg/L is not Georgian law. The 2021–2025 NEA RAR remains metadata-only and was not retrieved, hashed or inspected. Exact-head Quality CI [46068511890](https://github.com/maisuradzee/bibmom/actions/runs/46068511890): SUCCESS, 578 tests; post-merge Main CI [46068624666](https://github.com/maisuradzee/bibmom/actions/runs/46068624666) and Pages [46068624734](https://github.com/maisuradzee/bibmom/actions/runs/46068624734): SUCCESS.
- **NOEMA-007 — PR #216 merged** as `5dd5ffeb9402a5228e3f6f0fff76dc6de44a6376`. Runtime and JSON Schema now share the canonical UTC shape `YYYY-MM-DDTHH:MM:SS[.ffffff]Z`; synthetic tests reject arbitrary separators, missing seconds and over-precision, while accepting valid fractional seconds. Exact-head Quality CI [46069012996](https://github.com/maisuradzee/bibmom/actions/runs/46069012996): SUCCESS, 580 tests; post-merge Main CI [46069112780](https://github.com/maisuradzee/bibmom/actions/runs/46069112780) and Pages [46069112858](https://github.com/maisuradzee/bibmom/actions/runs/46069112858): SUCCESS. This is input-contract engineering only; no Georgian operational warning dataset or effectiveness estimate was added.
- **Research standard/template — PR #215 merged** as `9d2841be14be7fd56b498c0aaac9d1410a585ef8`. The five evidence labels FACT, REPRODUCED RESULT, INFERENCE, HYPOTHESIS and UNTESTED IDEA are explicit in the standard and template. The template requires human benefit, provenance, denominators/units, uncertainty, competing explanations and practical-solution safety/feasibility. Exact-head Quality CI [46069188841](https://github.com/maisuradzee/bibmom/actions/runs/46069188841): SUCCESS, 584 tests; Main CI/Pages for that snapshot [46069295590](https://github.com/maisuradzee/bibmom/actions/runs/46069295590) and [46069295569](https://github.com/maisuradzee/bibmom/actions/runs/46069295569): SUCCESS.
- **Run 38 status synchronization — PR #214 merged** as `8f6203c9a7d671a57c63ec34231b69d60338edc2`; Main CI [46068888158](https://github.com/maisuradzee/bibmom/actions/runs/46068888158) and Pages [46068888182](https://github.com/maisuradzee/bibmom/actions/runs/46068888182): SUCCESS.
- **Run 38 evidence-standard status correction — PR #217 merged** as `b7c976c481da47470423b219b8e3184c25d09395`; Main CI/Pages above: SUCCESS. It corrected the final PR #215 test count to 584; Run 39 further corrects the stale open-PR and Pages statements.

### Four-stream review

- **AquaSignal — active / Preliminary.** Historical baseline and legal crosswalk are source-grounded; current NEA RAR, station/sample dictionary, raw sample values, QA/QC, detection limits and reuse terms remain unavailable. Planned NFA counts are not actual water-only denominators.
- **NOEMA-005 — active / Preliminary.** Experiment 002 remains the six-cell hosted comparison (1,152 measured runs) already frozen in Main. No new physical x86-64/ARM64 device run, RSS/native-memory measurement or DRAM-bandwidth result was performed in Run 39; hosted CPU/wall concurrency is not a speedup claim.
- **NOEMA-007 — active / Preliminary.** Canonical timestamp input validation improved; WRP remains global survey context. No authorized Georgian event-level issued/delivered/received/comprehended/feasible/actioned/verified warning dataset is available.
- **NOEMA-INFRA-001 — active / engineering.** Strict restore-attestation and backup-manifest parsers remain synthetic/local controls. No provider, production keys, offsite retention policy or clean-host restore is configured or verified.

### Limitations, safety and next priorities

- No individual NFA/NEA sample, survey respondent, child, business contact, precise private location, credential, key or restricted archive content was added to the public repository.
- No new Supabase project was created and no other project's database was used.
- No research was promoted to Published; the catalogue remains 3 Preliminary and 0 Published.
- Next priorities: obtain an authorized NEA archive and dictionary; perform physical x86-64/ARM64 NOEMA-005 replication with at least 20 repetitions and RSS/DRAM measurements; obtain privacy-approved Georgian warning/after-action aggregates; and conduct an independently owned offsite clean-host restore drill.


## Run 40 — source-grounded water/flood discovery and recovery reference (2026-11-28)

### Main baseline and repository state

- Run 40 research branches are based on Main SHA `2600d28f7c05332ca3faeedcfcbb8c6528d78d08`.
- Baseline Main Quality CI [46070948133](https://github.com/maisuradzee/bibmom/actions/runs/46070948133): SUCCESS, 593 Python tests.
- Baseline Pages deployment [46070948135](https://github.com/maisuradzee/bibmom/actions/runs/46070948135): SUCCESS for the exact Main SHA.
- Repository query after the Run 40 branches: 42 open PRs, 0 open Issues. Existing legacy Drafts were not bulk-closed.

### Research and engineering work completed in separate PRs

- **AquaSignal — PR #223** ([PR](https://github.com/maisuradzee/bibmom/pull/223), head `b684f37a7fc1ff25026ca3ba4a1908c91bda14ae`). Records Government Decree №447/2026, effective from 2026-09-01, including NEA risk-based representative environmental-water monitoring, standardized data formats, public-access/privacy conditions, observational/operational/investigative modes and the groundwater transition to hydrogeological units until groundwater bodies are defined. Adds a Decimal NO3 ↔ NO3-N helper using the WHO-published rounded factor 0.226 and preserves the original water matrix. EEA C11 distinguishes rivers/lakes (mg NO3-N/L) from groundwater (mg NO3/L). Exact-head Quality CI [46072117376](https://github.com/maisuradzee/bibmom/actions/runs/46072117376) and [46072122186](https://github.com/maisuradzee/bibmom/actions/runs/46072122186): SUCCESS, 622 tests; site build reports 0 Published / 3 Preliminary. PR remains Draft pending independent water-chemistry and Georgian legal review. Decree №447 annex DOCX was listed but not retrieved/inspected; no sample-level results or compliance estimate were added.
- **INFRA-001 — PR #224** ([PR](https://github.com/maisuradzee/bibmom/pull/224), head `5a5867a2df69d1bd90de015ced7e474a9847b1fe`). Ports the existing local SQLite high-water compare-and-advance reference model onto the current Main base; adds stricter stream/object-version and expected-state validation, bounded finite busy timeout, idempotent retry, lineage/rollback/equivocation checks and two-connection writer tests. Exact-head Quality CI [46072267138](https://github.com/maisuradzee/bibmom/actions/runs/46072267138) and [46072277514](https://github.com/maisuradzee/bibmom/actions/runs/46072277514): SUCCESS, 610 tests; site build reports 0 Published / 3 Preliminary. PR remains Draft pending independent security review and recovery-owner assignment. This is a single-file SQLite model, not an external trust domain, provider adapter or production anti-rollback service.
- **NOEMA-007 — PR #225** ([PR](https://github.com/maisuradzee/bibmom/pull/225), head `49e6687dd68eca0478b1173810384427236f1091`). Records Government Decree №440/2026: NEA preliminary flood-risk assessment responsibilities, inputs, five principal flood types and two conditional processes, risk criteria, six-year review cycle, methodology deadline 2027-06-01 and first national assessment deadline 2028-12-31. The decree is a risk-discovery/prioritization framework, not evidence of published hazard maps or an operational warning service. One initial test assertion was corrected to match the official text; the final exact-head Quality CI [46072580669](https://github.com/maisuradzee/bibmom/actions/runs/46072580669) and [46072584198](https://github.com/maisuradzee/bibmom/actions/runs/46072584198): SUCCESS, 601 tests; site build reports 0 Published / 3 Preliminary. PR remains Draft pending independent disaster-risk/legal review.

### Four-stream portfolio review

- **AquaSignal — active / Preliminary.** New legal monitoring framework and nitrate unit-basis crosswalk are documented. No Annex DOCX, current NEA annual plan, raw sample results, complete station dictionary or authorized reuse terms have been retrieved. Planned sample counts are not actual denominators.
- **NOEMA-005 — active / Preliminary.** Existing hosted Experiment 002 remains the six-cell, 1,152-measured-run frozen comparison. Run 40 performed no new physical x86-64/ARM64 device experiment, RSS/native-memory measurement or DRAM-bandwidth measurement. No new speedup claim is made.
- **NOEMA-007 — active / Preliminary.** Decree №440 adds a statutory national risk-assessment framework and future milestones. No methodology, first national assessment, risk-area list, hazard/risk maps or authorized Georgian warning/after-action dataset was retrieved.
- **NOEMA-INFRA-001 — active / engineering.** The local high-water reference model is ported in PR #224 but remains a single-host SQLite conformance model. No external authority, provider retention, production key custody or clean-host restore is deployed.

### Evidence, safety and next priorities

- The nitrate conversion factor 0.226 is rounded; it is not suitable as the sole basis for legal pass/fail decisions near a threshold. Surface-water ecological limits, groundwater context and drinking-water compliance remain separate matrices/regimes.
- Decree №447 annexes were not inspected. Operational monthly/quarterly frequency is not generalized to every station/analyte.
- Decree №440 does not measure alert issuance, delivery, receipt, comprehension, feasible action or protective action.
- No personal, child, respondent, business-contact, precise private-location, raw sample, restricted archive, credential or key material was added to the public repository.
- No new Supabase project was created and no other project's database was used.
- No research PR #223–225 was merged in Run 40; all three remain Draft pending their stated independent reviews. The separate status/portfolio synchronization PR #226 contains no research implementation. Main and Pages therefore remain at the baseline SHA above until that documentation-only PR is merged and its deployment is verified.
- The portfolio remains four active streams, three Preliminary catalogue entries and zero Published studies.
- Next priorities: inspect Decree №447 Annex 1/2 and obtain the NEA annual monitoring plan after 2026-12-01; obtain authorized NEA/NFA sample data and dictionary; complete NOEMA-005 physical-device replication with at least 20 repetitions plus RSS/DRAM measurements; monitor the Decree №440 methodology and 2028 assessment milestones; assign an independent recovery owner and design an external high-water trust domain.


## Run 40 post-merge verification — 2026-11-28

- Documentation-only portfolio/status PR #226 merged successfully as Main commit `639ad4485dbf7fc73e523245844cd4bdc663849b`.
- Exact Main Quality CI [46073034749](https://github.com/maisuradzee/bibmom/actions/runs/46073034749): SUCCESS, 593 Python tests; site build job in [46073034713](https://github.com/maisuradzee/bibmom/actions/runs/46073034713): SUCCESS, 0 Published / 3 Preliminary; Pages deploy job in the same workflow: SUCCESS, deployment URL https://maisuradzee.github.io/bibmom/.
- PRs #223, #224 and #225 remain Draft and unmerged pending independent reviews. Their exact-head CI runs remain successful, but each branch is based on prior Main SHA `2600d28f7c05332ca3faeedcfcbb8c6528d78d08`; current Main is `639ad4485dbf7fc73e523245844cd4bdc663849b`. GitHub now reports `mergeable=false` for all three due to base drift. They must be refreshed from current Main and revalidated before any merge.
- Repository snapshot after #226 merge: 42 open PRs, 0 open Issues; 4 active portfolio streams; 3 Preliminary catalogue entries; 0 Published studies.
- The merge of #226 did not merge any of the research implementations from #223–225. No Run 40 research PR is represented as deployed.


## Run 41 — research and engineering continuation (2026-11-28)

**Main base reviewed:** `726c71c9ef1a4e1c00dbc4a44b950e4b371c02f0`.

### Research branches refreshed onto current Main

- **AquaSignal — PR #230**: Government Decree №447/2026 metadata, Georgia nitrate reporting-basis crosswalk, Decimal NO3/NO3-N conversion prototype and WHO 2026 consolidated-edition scope audit. The WHO PDF was inspected: its nitrate/nitrite fact sheet appears on printed pp. 466–472 and states assessment date 2016, while the consolidated edition publication date is 2026-06-17. Exact-head Quality CI succeeded at `8952b8d0d1d25751fbf9ab3219b1999f5e1378c0` (629 tests; exact-head Quality CI run 46075712366); site build: 0 Published / 3 Preliminary. PR remains Draft pending independent water-chemistry and Georgian legal review.
- **INFRA-001 — PR #231**: local SQLite high-water compare-and-advance reference model, canonical ASCII stream identifiers, persisted-state validation and synthetic concurrency/corruption tests. Exact-head Quality CI succeeded at `1265dbe579f88950bb05bb94f4afddc402bb349f` (613 tests); site build: 0 Published / 3 Preliminary. This is same-host conformance only, not an external anti-rollback service or clean-host recovery proof. Draft pending independent security review and recovery-owner assignment.
- **NOEMA-007 — PR #232**: Government Decree №440/2026 preliminary flood-risk assessment framework and statutory milestones. Exact-head Quality CI succeeded at `394babab804457ac59db64cd6044304f5fe52838` (601 tests); site build: 0 Published / 3 Preliminary. It does not establish operational warning delivery or protective-action effectiveness. Draft pending independent disaster-risk and Georgian legal review.

### Other portfolio status

- **NOEMA-005**: no new physical x86-64/ARM64 hardware benchmark was performed in this run. Existing hosted synthetic CPU-thread evidence remains preliminary; access to independently controlled physical devices and RSS/DRAM-bandwidth measurement remains the blocker.
- **AquaSignal**: no NFA/NEA sample-level dataset or paired nitrate/nitrite results were obtained. No local combined ratio, prevalence or compliance result is calculated.
- **NOEMA-007**: no authorized Georgian event-level or warning-response dataset was obtained; statutory risk assessment remains separate from operational warning performance.
- **INFRA-001**: no external high-water authority, production provider adapter, key custody or permissioned clean-host restore was configured.

### Main and publication status

Main remains at `726c71c9ef1a4e1c00dbc4a44b950e4b371c02f0`. Main Quality CI [46073846925](https://github.com/maisuradzee/bibmom/actions/runs/46073846925) and Pages deployment [46073846772](https://github.com/maisuradzee/bibmom/actions/runs/46073846772) both succeeded on that SHA. The three refreshed research PRs are Draft, mergeable and unmerged; no independent external review is recorded. The public site remains at 0 Published / 3 Preliminary until a reviewed publication is approved.


### NOEMA-005 Run 41 independent local-container reproduction

- **PR #233**: [Run 41 20-repeat local threaded reduction reproduction](https://github.com/maisuradzee/bibmom/pull/233), exact head `65ecccf59ff1dc5d401c412b5fa0cfac3e74c3ed`.
- Environment: CPython 3.13.5, GIL-enabled, Linux x86_64 managed container; bare-metal not verified.
- 48 configurations, 20 repetitions each, 960 threaded measurements; full Neumaier state 320/320 correctly rounded, scalar partial merge 280/320, naive 0/320; no threaded configuration exceeded its matching serial baseline.
- Exact-head Quality CI [46076248313](https://github.com/maisuradzee/bibmom/actions/runs/46076248313) succeeded (600 tests; 0 Published / 3 Preliminary). Native thread IDs and host-identifying metadata are not persisted.
- This is not physical x86-64/ARM64, free-threaded, RSS or DRAM-bandwidth evidence. Independent numerical-method review remains required.


## Run 42 — research and engineering continuation (2026-11-28)

- **Main base reviewed:** `1a281d51559bda52552a41a055506630f67059d0` after Run 41 and the current WHO-source provenance update.
- **INFRA-001:** PR #235 fixed an idempotent retry edge in the local SQLite high-water reference model: persisted state is now validated before the retry shortcut. A synthetic regression test reproduces a corrupted `state_version` that previously could be accepted because immutable-candidate comparison intentionally omitted that field. Exact-head Quality CI [46081953230](https://github.com/maisuradzee/bibmom/actions/runs/46081953230) succeeded across all checks; PR #235 merged as `c79ede393ec99a1cb2fe9325c92c80495be6aef5`. This remains a same-host reference model, not an external anti-rollback authority or production recovery service.
- **AquaSignal:** inspected the current WHO consolidated chemical fact-sheet PDF from the 2026 edition. Printed pp. 466–472 retain the nitrate/nitrite fact sheet's assessment date 2016, conversion factor 0.226, nitrate 50 mg/L as ion, nitrite 3 mg/L as ion and combined sum-of-ratios rule. The 2026 consolidated publication date is not a new nitrate/nitrite assessment. Crosswalk source metadata, schema and regression test were updated in PR #237; exact-head Quality CI [46082149711](https://github.com/maisuradzee/bibmom/actions/runs/46082149711) succeeded (666 tests, site build 0 Published / 3 Preliminary). PR #237 merged as `1a281d51559bda52552a41a055506630f67059d0`. WHO guidance remains distinct from Georgian legal standards and raw environmental-water thresholds.
- **NOEMA-007:** NEA's 2026-10-26 notice records a working meeting about a unified national approach to mapping/zoning floods, avalanches, landslides and mudflows under the climate-risk programme. It confirms discussion of methodology, technical-legal harmonization, work plan and expected outcomes only; it does not establish adopted regulations, published maps, risk rankings or operational warning performance. Structured record, closed schema, six tests, portfolio source metadata and explicit CI step merged in PR #238 as `bb4418c1660919637586a753e8bbda8586070781`. Exact-head Quality CI [46082474148](https://github.com/maisuradzee/bibmom/actions/runs/46082474148) succeeded (672 tests; site build 0 Published / 3 Preliminary). The first attempt [46082397472](https://github.com/maisuradzee/bibmom/actions/runs/46082397472) exposed a portfolio-source field-name mismatch (`date` vs required `publication_date`/`accessed_at`); the schema mismatch was corrected and the full suite rerun successfully.
- **NOEMA-005:** Run 41 remains the latest independent local-container reproduction (48 configurations, 20 repetitions/configuration, 960 threaded measurements). No new physical x86-64/ARM64, free-threaded, RSS or DRAM-bandwidth experiment was possible in this run; those remain blocked on controlled hardware.
- **Portfolio:** four active streams remain; no fifth stream was added. NOEMA-007's next step is to monitor formal regulation/map publication and keep map-risk outputs separate from warning-to-action measures. AquaSignal still lacks authorized Georgian sample-level results and complete denominators. INFRA-001 still lacks independent recovery ownership, an external trust domain, provider retention/key custody and a permissioned clean-host restore.
- **Safety:** no raw NFA/NEA workbook, personal/child/respondent data, exact private locations, critical-infrastructure coordinates, credentials or key material were added. No new Supabase project or other project's database was used. All new study outputs remain Draft/Preliminary; no study was marked Published.


### Run 42 final Main snapshot

- Final Main SHA after the Run 42 merges: `bb4418c1660919637586a753e8bbda8586070781`.
- PR #235 (INFRA-001), PR #237 (AquaSignal WHO source-version provenance) and PR #238 (NOEMA-007 hazard-mapping coordination signal) are merged. Each exact-head Quality CI run succeeded; PR #238's initial failure was corrected and rerun.
- Open pull requests: 40; open Issues: 0. Older Draft PRs remain open; several have stale base SHAs and must not be merged without refresh and exact-head CI.
- The PR validation jobs built the public site with 0 Published / 3 Preliminary and passed the publication-boundary check. A post-merge Main Pages deployment job for `bb4418c...` was not independently verified in this run; do not treat Pages as updated until its deploy job is confirmed.
- PR #234 (bounded CI recovery) remains Draft and behind Main. A review comment records a research-integrity issue: it must not move arbitrary URLs from narrative/next-step text into the source list, and must validate credential-like URLs before emitting repair artifacts. No merge is authorized until corrected, refreshed and revalidated.


## Run 43 — Decree №447 annex evidence boundary and CI recovery review (2026-11-28)

- Main baseline reviewed: `4e03bf65ca7ff4986df4680d2f395e1bdc78d2d7`. Four active streams remain; no fifth stream added.
- **AquaSignal:** primary Matsne HTML main text for Decree №447/2026 was rechecked. The official page lists a 46,049-byte DOCX attachment, but the bytes were not retrieved or hashed. Legali.ge's secondary transcription was inspected as a discovery lead for Annex 2 groundwater monitoring frequencies and nitrate/low-flow sampling methods. These annex rows remain `SECONDARY_TRANSCRIPTION_ONLY`; they are not treated as primary facts or automated alert thresholds. A closed-schema audit record, seven synthetic tests, draft note and portfolio provenance update were added.
- **NOEMA-005:** Run 41 remains the latest managed Linux x86_64 GIL-enabled 20-repeat result (48 configurations / 960 threaded measurements). No physical x86-64/ARM64, RSS/native-memory or DRAM-bandwidth experiment was performed in Run 43; no new speedup claim is added.
- **NOEMA-007:** the current NEA public news index was checked. The latest relevant public signals include 25 November 2026 consultations on multi-hazard risk-management plans for seven river basins and the 26 October 2026 hazard-mapping/zoning coordination notice. No adopted technical regulation, published map or Georgian warning-to-action dataset was confirmed.
- **INFRA-001:** reviewed the open bounded-CI-recovery proposal. The existing draft can promote arbitrary narrative URLs into a Sources section. A corrected, separate implementation keeps metadata/heading repairs bounded, never promotes URLs from other sections, flags credential/signed-URL patterns without echoing their values, and retains a final aggregate CI failure gate. It awaits exact-head CI and independent security review.
- No study was promoted to Published. No sample-level, personal, child, respondent, business-contact, precise station-coordinate, restricted attachment, credential or key material was added. No new Supabase project or other project's database was used.
- Next priorities: retrieve/hash the official Decree №447 DOCX; check the annual water-monitoring plan after the 1 December submission deadline; run physical x86-64/ARM64 NOEMA-005 replication with RSS/DRAM measurements; obtain privacy-reviewed Georgian warning/after-action aggregates; complete independent CI recovery security review.


## Run 43 — NOEMA-007 seven-basin plan-status reconciliation (2026-11-28)

- NEA's 2026-11-25 official notice describes a two-day consultation on preparation of multi-hazard risk-management plans for Alazani, Iori, Mtkvari, Khrami-Ktsia, Chorokhi-Acharistskali, Enguri and Rioni; the wider programme target is eleven basins and the listed hazard classes are floods, debris flows, avalanches, landslides, droughts, hailstorms and strong winds.
- GEO Outlook's secondary project-implementer page reports a September 2024–October 2026 project period and says plans were developed for seven basins, but the same sentence also says "for 4 river basins of Georgia". This wording is ambiguous and is not primary proof of approval/adoption/publication.
- The source-status difference is recorded as UNRESOLVED_SOURCE_STATUS. Draft development, consultation/validation, formal approval, publication and implementation are separate states. No 7/11 coverage percentage is calculated.
- The 10-record official spatial-data catalogue remains metadata-only: public/free does not prove direct feature download, an open reuse licence, current model validity or operational forecast capability. No feature payload, station coordinates or household data was added.
- Next: obtain signed/approved plans and official decisions for each basin; compare map/model scale, reference period, scenario assumptions and validation; obtain authorised privacy-reviewed warning/after-action aggregates.


## Run 43 — AquaSignal NEA 2021–2025 report access lead (2026-11-28)

- Re-opened NEA's official 26 November announcement. It says the 2021–2025 groundwater report and nitrate-risk field methodology were prepared and describes quantity/quality assessment, automatic monitoring, historical-data digitization and observation-network development.
- The announcement does not expose sample-level concentrations, station observations or a data dictionary. Its RAR link returned application/octet-stream and could not be inspected; archive remains NOT_RETRIEVED and unhashed.
- Official procurement contract T-100801 (tender NAT260019441), signed 2026-10-09, specifies a final interactive PDF, 50 CD media units and printed deliverables. This does not prove public access, CD contents, formal acceptance or reuse rights.
- Added a strict metadata record/schema, focused tests and a draft access note. No supplier contact/bank/signature data or report payload was copied.
- Next: request the final PDF/public-inspection route, acceptance/delivery act, exact CD contents, data dictionary, checksum and reuse terms from NEA.


## Run 44 — seven-basin programme chronology and CI-recovery review (2026-11-28)

- **Main base:** `a62b2575db43fcf65663abff0367c4e23b78ef60`. README, research standard, project status, template, catalogue, portfolio, schemas, open PRs and issues were audited. Four active streams remain; no fifth stream was added.
- **NOEMA-007:** three NEA primary notices were reconciled: 2025-10-06 (four previously prepared plans discussed; seven remaining basins planned by 2026), 2026-04-02 (risk-assessment validation process/results for seven basins presented to stakeholders), and 2026-11-25 (consultation on preparation of plans for seven named basins). These notices describe different stages. The April notice does not name the basins; the November notice does. No signed final plans, formal approval decisions, public map/model versions or operational warning outcomes were found. GEO Outlook's ambiguous secondary statement remains a separate SECONDARY_CLAIM.
- **NOEMA-007 implementation:** a metadata-only chronology record, closed JSON Schema, seven synthetic tests and a draft note were added on a separate research branch. No coordinates, household data, event telemetry or exposure estimates were added; 7/11 is not reported as an implementation percentage.
- **INFRA-001:** static review of Draft PR #246 at head `4ebb23d898706bb4e0de288063c1fed64a09ed9c` found (a) no explicit required-step manifest in the aggregate CI gate and (b) no maximum URL length or `parse_qsl(max_num_fields=...)` bound in the source URL validator. A review comment records both findings. PR remains Draft/unmerged pending fixes and independent security review.
- **AquaSignal:** no authorized sample-level NEA/NFA data, data dictionary or reuse permission was obtained. The NEA groundwater RAR remains NOT_RETRIEVED. The 2026-12-01 annual-plan submission milestone has not yet passed.
- **NOEMA-005:** no new physical x86-64/ARM64, RSS/native-memory or DRAM-bandwidth experiment was performed; existing frozen evidence is unchanged.
- **Safety:** no personal, child, respondent, exact private-location, station-coordinate, event-level or critical-infrastructure data was added. No new Supabase project was created and no other project's database was used.
- **Next:** obtain signed basin plans and approval decisions; retrieve/inspect the official Decree №447 annex and NEA groundwater report through authorized routes; acquire controlled physical hardware for NOEMA-005; fix PR #246's missing-step and URL-bounds issues before merge.


## Run 44 post-merge verification — 2026-11-28

- PR #247 was merged only after its exact head `62523f36b57e5a44853d11533fd1683b4daa51e6` passed both push Quality CI [46092514227](https://github.com/maisuradzee/bibmom/actions/runs/46092514227) and pull-request Quality CI [46092518104](https://github.com/maisuradzee/bibmom/actions/runs/46092518104); GitHub reported `mergeable=true` before merge.
- Squash merge created Main commit `218021f38ed8bf3732b449fcdfea2cbbb821e96a`.
- Exact Main Quality CI [46092675339](https://github.com/maisuradzee/bibmom/actions/runs/46092675339) succeeded: 712 Python tests; required-file and draft-completeness checks; schema validation; WRP and NOEMA-005 frozen-result reproduction; NOEMA-005 runtime/memory smoke test; public site build and publication-boundary check.
- Exact Main Pages workflow [46092675352](https://github.com/maisuradzee/bibmom/actions/runs/46092675352) completed both build and deploy jobs successfully. Deployment URL: https://maisuradzee.github.io/bibmom/.
- Public catalogue remains 3 Preliminary / 0 Published. The new Georgia seven-basin chronology is a draft evidence note and does not claim formal approval, public map publication or operational warning performance.
- PR #246 remains unmerged pending the two security fixes and independent review; its base is stale after the Main update.


## Run 44 final status-sync verification (2026-11-28)

- Documentation-only PR #248 merged as `cc63c75660096b70cb3f277c5c01b6b55a7200d7`.
- Main Quality CI [46092850682](https://github.com/maisuradzee/bibmom/actions/runs/46092850682) succeeded on that exact SHA: 712 Python tests, all schema/frozen-result/site/publication-boundary checks passed.
- Pages build/deploy [46092850684](https://github.com/maisuradzee/bibmom/actions/runs/46092850684) succeeded on the same SHA; the published site is https://maisuradzee.github.io/bibmom/.
- This entry records the verified Run 44 snapshot; later Main commits may advance independently.


## Run 45 — Georgia early-warning capability signal (2026-11-28)

- **Reviewed Main base:** `f5a7d57d70705f2378a78e76e23013e6fb112835`; this research change is isolated on `research/noema007-cop31-early-warning-capability-signal-2026-11-28` and is not merged.
- **NOEMA-007 primary source:** NEA's 2026-11-16 COP31 notice reports a presentation on hazard assessment/zoning, hydrometeorological observation and forecasting modernization, early-warning mechanisms and digital transformation. It describes agency-reported expansion of the observation network, modern forecasting technologies, improved access to hazard information and the meteo.gov.ge mobile application.
- **Evidence boundary:** the notice provides no station count/inventory, uptime, hazard-specific forecast verification, app reach/accessibility, alert-delivery/receipt/comprehension/action denominators or outcome estimate. The record is classified as an agency-reported capability signal, not an independently reproduced result or evidence of causal impact.
- **Discovery relevance:** the operational gap is now more specific: verify whether reported infrastructure/capability improvements translate into reliable, inclusive last-mile warning receipt and feasible protective action. Keep issued, sent, delivered, acknowledged, understood, feasible and actioned measures separate.
- **Adjacent signal kept out of scope:** NEA's 2026-11-24 COP31 discussion on riverine/marine debris and Black Sea pollution is a separate marine/river pollution discovery lead; it is not merged into drinking-water compliance or warning-effectiveness data.
- **Safety:** only public agency-level claims and public URLs are recorded. No person-level app data, exact private locations, event-level warning logs or critical-infrastructure coordinates are included.
- **Validation:** exact-head CI and merge/deployment status are pending. The note remains in `research/drafts/`; no catalogue status is changed and no study is marked Published.


## Run 45 — AquaSignal Decree 447 monitoring requirements (2026-11-28)

- **Research branch:** `research/aquasignal-decree447-operational-monitoring-2026-11-28`; merged into Main by commit `149b50de310f77e15b7c53627fe79841c2124f8c` (exact Quality CI [46099234948](https://github.com/maisuradzee/bibmom/actions/runs/46099234948) and Pages deployment [46099234911](https://github.com/maisuradzee/bibmom/actions/runs/46099234911) SUCCESS).
- **Primary legal source:** Government Decree №447, adopted 2026-09-15 and effective for relations arising from 2026-09-01; official Matsne HTML Articles 3–7 reviewed.
- **Key requirements:** NEA submits the annual State Water Resources Monitoring Plan by 1 December; the plan is representative/risk-based and standardized; the system includes hydrological, hydrochemical, hydrobiological, hydromorphological and hydrogeological programmes; microbiological monitoring is determined by water-body type, pressures, use and microbial risk; operational monitoring of at-risk bodies is monthly or quarterly; investigative monitoring addresses pollution incidents or unknown reasons for failure to achieve good status.
- **Matrix transition:** priority-substance monitoring in biota/sediment is introduced progressively; until full implementation chemical-status assessment may mainly use water-column results. For substances requiring those matrices, monitoring must start no later than 2028-01-01.
- **Legal scope separation:** the consolidated Water Resources Management Law assigns drinking-water quality state control to NFA (Article 31(3)) and sets 2027-09-01 for a separate human-consumption water quality technical regulation (Article 37(1)(b)(b), commencement in Article 42). Decree 447 is not itself a tap-water compliance standard.
- **Deadline status:** the next 1 December annual-plan deadline is upcoming on 2026-11-28; submission/publication is not yet verified.
- **Limitations:** the official annex DOCX was not downloaded; annex tables, exact station schedules and laboratory methods remain unverified. No sample counts or water-quality results were invented.
- **Safety:** only public legal text and metadata are recorded; no raw lab records, station coordinates, household records or restricted annex payloads were added.
- **Validation:** exact-head CI pending; note remains Draft and is not Published.

## Run 45 — NOEMA-005 ARM64 Run 33 frozen artifact verification (2026-11-28)

- **Research branch:** `research/noema005-arm64-run33-artifact-verification-2026-11-28`; merged via PR #254 as Main commit `0d24667727a8eb90bf420e6c3dc44e4f5185d6d1`; exact-head Quality CI [46100302948](https://github.com/maisuradzee/bibmom/actions/runs/46100302948) SUCCESS. The run only verifies frozen artifacts; no new benchmark is claimed.
- **Frozen source:** experiment `NOEMA-2026-005-REAL-THREADS-ARM64-001`, workflow run [46032894362](https://github.com/maisuradzee/bibmom/actions/runs/46032894362), benchmark head `176ab78fa998060621b4056c65fd2e1f155b1058`.
- **Independent artifact check:** downloaded all four hosted ARM64 ZIP artifacts; all four ZIP SHA-256 values and all four extracted raw-report SHA-256/byte lengths match the frozen manifest. Recomputed aggregates match: 192 configurations / 576 measured runs; naive 0/192, scalar Neumaier 168/192, Neumaier-state 192/192 correctly-rounded runs; GIL-enabled CPU/wall >1.05 samples 4/288; free-threaded 202/288.
- **Performance interpretation:** all four hosted ARM64 runner/runtime cells show median wall-time speedup below 1.0 for all three methods. CPU-time/wall-time above 1.05 indicates concurrent CPU activity, not useful throughput or wall-time acceleration.
- **Innovation:** added an offline artifact verifier that checks ZIP/raw SHA-256, byte lengths, accuracy, CPU/wall counts, median speedups and input-layout hash equivalence without emitting raw thread IDs or full host build strings.
- **Limitations:** hosted runners only; three repetitions per configuration; synthetic cancellation inputs; tracemalloc only; no RSS/native allocator or DRAM bandwidth; no physical-device replication.
- **Next:** pairwise-tree and exact/superaccumulator comparison, representative memory-bandwidth workload, then 20+ repetitions on independent physical x86-64 and ARM64 with RSS/DRAM measurements.
- **Status:** research note remains Draft; no new benchmark is claimed and no catalogue/Published status changes.


### Run 45 verification follow-up

- An independent local SHA-256 pass found one malformed 61-character digest in the verification record for ARM64 Ubuntu free-threaded artifact 15215700349. The downloaded ZIP and frozen summary agree on the corrected 64-character digest; the record was corrected.
- All four raw-report hashes and byte lengths matched. A second independent calculation recomputed each case median from raw `wall_samples_ns` and speedup from the matching serial-baseline median; all stored values matched.
- Regression tests now validate the closed record schema, cross-check every artifact entry against the frozen summary, and reject tampered derived speedups and medians.
- No benchmark measurements or frozen aggregates changed; this is an artifact-record and verifier-integrity correction.


## Run 46 — AquaSignal source-provenance follow-up (2026-11-28)

- Re-opened the NEA 2026-11-26 announcement and followed its official RAR payload link. The announcement page and binary payload are now linked explicitly in the source-access inventory through `announcement_url`.
- The RAR remains `official_report_archive_linked_not_extracted`: no archive SHA-256, internal file list, sample-level schema, data dictionary or reuse terms are claimed.
- A retrieval limitation in this execution environment is recorded narrowly; it does not establish that the official server is generally unavailable.
- No raw water observations, owner identifiers, coordinates or restricted data were imported.

- **PR #255 — AquaSignal source provenance:** merged as `66bd3bf52c42715039798ff4c82649f859c414bc`; exact-head push CI [46100599299](https://github.com/maisuradzee/bibmom/actions/runs/46100599299) and pull-request CI [46100604299](https://github.com/maisuradzee/bibmom/actions/runs/46100604299) both SUCCESS; Main Quality CI and Pages deployment also SUCCESS on the merge SHA.


## Run 46 — INFRA-001 fail-closed CI recovery contract review (2026-11-28)

- **Current proposal:** PR #252, branch `engineering/ci-recovery-required-step-gate-run45-2026-11-28`, remains Draft and unmerged. Its base is `d4ea596120eaca7254052169bc90b532d8210f46`, older than current Main `66bd3bf52c42715039798ff4c82649f859c414bc`; GitHub reports mergeable=false.
- **Finding:** the first workflow-contract validator checked that the final summary step existed and ran always, but did not pin its command or the `STEP_OUTCOMES` environment input. A successful no-op could therefore defeat the intended fail-closed gate while independent checks continued after errors.
- **Fix on PR #252 branch:** require the exact summary command, versioned required-step manifest, `STEP_OUTCOMES`, recovery preflight/report paths and diagnostic upload action/paths; add negative tests for no-op summary, missing input and replaced upload action.
- **Validation:** exact-head Quality CI [46100377784](https://github.com/maisuradzee/bibmom/actions/runs/46100377784) SUCCESS. A review comment records the remaining requirements: refresh from current Main and obtain independent security review.
- **Limitations:** this is workflow-contract hardening, not proof of production backup encryption, external rollback protection, key custody or clean-host recovery. PR #252 is not merged.

## Run 46 — final Main/deployment state (2026-11-28)

- PR #254 merged as Main commit `0d24667727a8eb90bf420e6c3dc44e4f5185d6d1`; exact-head CI [46100302948](https://github.com/maisuradzee/bibmom/actions/runs/46100302948) SUCCESS; Main Quality CI [46100400210](https://github.com/maisuradzee/bibmom/actions/runs/46100400210) and Pages deployment [46100400232](https://github.com/maisuradzee/bibmom/actions/runs/46100400232) SUCCESS.
- PR #255 merged as Main commit `66bd3bf52c42715039798ff4c82649f859c414bc`; exact-head push CI [46100599299](https://github.com/maisuradzee/bibmom/actions/runs/46100599299) and PR CI [46100604299](https://github.com/maisuradzee/bibmom/actions/runs/46100604299) SUCCESS; Main Quality CI [46100659685](https://github.com/maisuradzee/bibmom/actions/runs/46100659685) and Pages deployment [46100659708](https://github.com/maisuradzee/bibmom/actions/runs/46100659708) SUCCESS.
- Research catalogue remains 3 Preliminary / 0 Published; all four portfolio streams remain active. No independent external review is claimed.


## Run 47 — 2026-11-28: warning-to-action reproduction and AquaSignal registry governance

**Main after portfolio/catalogue sync:** 93d90e36ccd17f712bea457f5704bbc95e639bd5

- **NOEMA-007:** PR [#257](https://github.com/maisuradzee/bibmom/pull/257) merged. Pinned LRF 2025 Wave 4 data independently reproduced selected 2026 report aggregates: warning receipt 80.0%; ability to act among warned 63.8%; 1/2/3 warning channels 37.5/50.5/64.2%; plan/agency groups 26.6/49.5/60.0/83.0%; income groups 48.0/46.9/75.5/70.9%. These are descriptive self-reported associations, not causal effects. Georgia base n=99; no national Georgia effectiveness estimate is inferred.
- **AquaSignal:** PR [#259](https://github.com/maisuradzee/bibmom/pull/259) merged. Decree №424's >20 m, post-2026-09-01 fresh-drinking-groundwater well scope, failed/dry wells, 15/10 working-day deadlines, sensitive annex fields and optional sampling states are mapped in a privacy-safe record. No live registry data, personal identifiers, cadastral codes or exact coordinates were accessed.
- **Portfolio/catalogue:** PR [#260](https://github.com/maisuradzee/bibmom/pull/260) merged. Four active streams remain; NOEMA-2026-008 is a Preliminary research item within AquaSignal. No fifth stream was added.
- **Innovation:** the event-level prototype in noema_core/action_readiness.py remains separate from the WRP cross-country survey context; the two-lane architecture is documented in docs/architecture/noema007-warning-to-action-readiness.md.

### Four-stream review

| Stream | Status | Result / blocker |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active | Decree №424 mapped; no authorized NEA registry data or reuse basis |
| NOEMA-005 | Active | Frozen results still reproduce; no new physical x86-64/ARM64, RSS or DRAM experiment |
| NOEMA-007 | Active | WRP action-enablers reproduced; no design-based CI or privacy-approved Georgian event-level validation |
| INFRA-001 | Active | PR #252 remains Draft and mergeable=false; current-Main refresh and independent security review required |

### CI and deployment

- Main Quality CI [46103231565](https://github.com/maisuradzee/bibmom/actions/runs/46103231565): SUCCESS; 756 Python tests passed, one skipped.
- Main Pages deployment [46103231594](https://github.com/maisuradzee/bibmom/actions/runs/46103231594): SUCCESS.
- Site build: 4 Preliminary, 0 Published, 4 generated research HTML pages.
- PR #257 exact-head Quality CI [46102592907](https://github.com/maisuradzee/bibmom/actions/runs/46102592907) and dedicated WRP reproduction [46102593457](https://github.com/maisuradzee/bibmom/actions/runs/46102593457): SUCCESS.
- PR #259 exact-head Quality CI [46102878341](https://github.com/maisuradzee/bibmom/actions/runs/46102878341): SUCCESS.
- PR #260 exact-head Quality CI [46103172098](https://github.com/maisuradzee/bibmom/actions/runs/46103172098): SUCCESS.
- PR #258 closed as superseded without merge.

### Next priorities

1. AquaSignal: obtain NEA register data dictionary and documented third-party access/reuse basis.
2. NOEMA-007: obtain survey variance/replicate-weight documentation and privacy-approved Georgian warning/after-action aggregates.
3. NOEMA-005: run physical x86-64/ARM64 experiments only when suitable hardware is available; measure RSS and DRAM bandwidth.
4. INFRA-001: refresh PR #252 from current Main 93d90e36ccd17f712bea457f5704bbc95e639bd5, rerun exact-head CI and obtain independent security review.

Catalogue: 4 Preliminary, 0 Published. No raw microdata, personal well records, exact coordinates, cadastral identifiers or secrets were added to the public repository.


## Run 48 — 2026-11-28: official warning-authority crosswalk and backup path-binding audit

### NOEMA-007 — official Georgia warning authority/capability crosswalk

- Primary sources reviewed: NEA agency functions; Hydrology Department responsibilities; Geology Department responsibilities; the 2026-07-14 network expansion notice; and the 2025-12-26 multi-hazard forecasting/early-warning workshop notice.
- NEA reports 278 hydrometeorological stations installed and a target of 298 by the end of 2026. The 298 value remains a target, not an achieved November count.
- The same 2026-07-14 notice reports modern monitoring systems on 28 landslide bodies, including 22 integrated into one server platform. These are distinct infrastructure units and are not converted into one coverage percentage.
- NEA's Hydrology Department page describes hydrological forecasts and warnings; the Geology Department page describes geological monitoring, zoning/GIS and groundwater monitoring. The 2025 workshop documents discussion of proposals, not formal protocol adoption.
- No current station inventory, uptime, calibration, hazard-specific forecast skill, warning delivery, comprehension, feasible-action or after-action dataset was retrieved. Agency-reported capacity figures are not independent performance evidence.
- PR [#262](https://github.com/maisuradzee/bibmom/pull/262) merged. It adds a closed JSON Schema, eight focused tests, a draft research note, portfolio source metadata and CI coverage.

### INFRA-001 — local backup artifact path-binding hardening

- Static review found that the streamed artifact verifier checked the opened descriptor before/after hashing but did not confirm that the caller's final path still named the same inode when verification returned.
- PR [#263](https://github.com/maisuradzee/bibmom/pull/263) adds a no-follow final path stat and device/inode comparison, plus deterministic tests for path replacement during hashing and a mismatched path lookup.
- The architecture document records the residual post-return TOCTOU boundary: a future restore consumer must stage verified bytes into a new owner-only temporary file or consume the same verified descriptor and revalidate. The verifier still does not decrypt, authenticate provider storage, prove retention, prevent rollback or perform a restore.
- Exact-head Quality CI [46107271580](https://github.com/maisuradzee/bibmom/actions/runs/46107271580) succeeded with 766 tests (one skipped). PR #263 merged as `4da99b1ae3eda2b9a6b915cd40a0060e2b9c13a9`.

### AquaSignal — no new dataset; access blocker remains

- Rechecked the Decree №447 annual-plan milestone. As of 2026-11-28, the 2026-12-01 submission deadline had not passed; no non-compliance or missed-deadline claim is made.
- Attempted to retrieve the official Decree №447 DOCX annex and NEA 2021–2025 groundwater RAR through the available web/runtime paths. The DOCX endpoint returned an unsupported `application/msword` payload to the web reader; the RAR endpoint returned unsupported `application/octet-stream`; direct runtime downloads failed. No bytes, archive listing, checksum or annex contents were obtained.
- Existing source-access metadata remains accurate: official links are identified, but payload contents, data dictionary, sample-level granularity and reuse terms are unverified. No water-safety threshold or operational alert was changed.

### NOEMA-005 — frozen-result audit only

- Main Quality CI reproduced existing frozen summation, hosted-thread and runtime/memory artifacts successfully.
- No new physical x86-64/ARM64 device experiment, RSS measurement or DRAM-bandwidth benchmark was run in this cycle. No new performance claim is added.

### Four-stream portfolio review

| Stream | Status | Run 48 result / blocker |
|---|---|---|
| AquaSignal / NOEMA-2026-006 | Active / Preliminary | Legal/source-access audit only; DOCX/RAR bytes and reuse terms remain unavailable; 1 Dec deadline is still upcoming as of this audit |
| NOEMA-005 | Active / Preliminary | Frozen reproductions pass; physical device/runtime-memory experiments remain outstanding |
| NOEMA-007 | Active / Preliminary | Official NEA role/capability crosswalk merged; operational warning-chain effectiveness remains unmeasured |
| INFRA-001 | Active / Engineering | Local path-to-inode guard merged; off-host trust domain, retention, anti-rollback and clean-host restore remain unimplemented |

No fifth stream was added. Four catalogue entries remain Preliminary; zero are Published. No private, person-level, exact-coordinate, raw survey or restricted archive data was added to the public repository. No Supabase project or external database was created or used.

### Next priorities

1. AquaSignal: after 2026-12-01, check whether the annual state water-monitoring plan was submitted/published; obtain the official DOCX/RAR through an authorized alternate transfer route and verify its digest before inspecting content.
2. NOEMA-007: obtain a versioned station inventory, formal protocol approval/version and privacy-approved warning-event aggregates with separate stage denominators.
3. NOEMA-005: run physical x86-64/ARM64 comparisons only when suitable hardware is available; include Pairwise/Exact accumulator, RSS and DRAM bandwidth.
4. INFRA-001: refresh PR #252 to current Main, complete failure-injection and obtain independent security review; separately design an external rollback-resistant high-water authority and clean-host restore drill.



## Run 59 — NOEMA-005 independent x86-64 KVM replication (2026-11-28)

- Starting Main: `6038f43548587a35d8dd725bb0fa7480b1a81167`.
- Reused the exact Run 51 C/OpenMP source SHA `5959f479e7f2b45a298975aeed13f3b919a87a77bff64f2b8d649ba72d35d60b`; GCC 14.2.0; two cancellation layouts; 48 method/worker cells; 2 warm-ups and 20 measured repetitions per cell (960 measured runs).
- Second KVM guest reports AMD EPYC 9V74, x86-64, 5 visible CPU IDs and a 4-CPU cgroup quota. Full Neumaier state was exact 20/20 in every worker cell for both layouts; naive and pairwise were 0/20; long double failed the grouped layout. The correctness matrix matches Run 51's separate Intel KVM guest.
- 4-worker median speedup vs serial Neumaier was 2.991x (triplet) and 3.078x (grouped); 5/8-worker rows are oversubscription diagnostics. Runtime is descriptive, not a general speedup claim. CPU/wall ratios above four are retained as quota-period burst diagnostics; no DRAM hardware counters were available.
- Process peak RSS was 281,984/282,112 KiB including the 288 MB input array; no per-method RSS/native-allocation attribution. No bare-metal or ARM64 replication.
- Raw JSONL, compressed/base64 artifact, source/raw/gzip hashes, closed schema, offline verifier and mutation tests are added under NOEMA-005 Run 59. Research remains Preliminary pending physical x86-64/ARM64 replication and independent numerical-method review.
- Portfolio remains four active streams. AquaSignal's NEA 2021–2025 RAR remains linked but uninspected; NOEMA-007 still lacks authorised Georgian warning-event data; INFRA-001 still needs independent security review and an external trust anchor.


## Run 59 — INFRA-001 independent trust-domain architecture (2026-11-28)

- Added `docs/architecture/infra001-independent-trust-domain-and-clean-host-recovery.md`, a public design-only proposal separating immutable backup data, an independently administered signed monotonic checkpoint, and clean-host recovery.
- The design rejects same-host SQLite/high-water state and same-UID 0700/0600 staging as independent trust boundaries; defines role separation, canonical checkpoint fields, anti-rollback and fail-closed restore gates, and pre-implementation acceptance criteria.
- Sources reviewed: NIST SP 800-34 Rev. 1; NIST SP 800-57 Part 1 Rev. 5 final; Rev. 6 Initial Public Draft (not final guidance); CISA 2025 StopRansomware Guide; CISA/FBI/HHS AA20-302A.
- Design only. No private archive, production backup, provider, signing/encryption key, external high-water service or clean-host restore exists. Independent security review, recovery-owner assignment and owner-approved RPO/RTO/retention remain blockers.
- No secrets, credentials, personal data, production endpoint or private backup bytes are added; no Supabase project or other project's database is used.


## Run 60 — AquaSignal monitoring-frame research and INFRA current-Main CI refresh (2026-11-28)

### Main baseline and portfolio

- Starting Main: `a9b44dd36e7b2a88f86c681bf6f2e0de34e599fe`.
- Final Main after AquaSignal PR #311: `e9c0b8e4dd75aa169e95cdbe81a804c8f1b0b0cb`.
- Final documentation Main after PR #313: `ba38115d99a39490c97487d33c2bf2337b3740d8`.
- Final Run 60 Main after PR #314: `053f6a744600625f3e8af1b669ba7c1c5ba1c051`.
- Four independent active streams remain: AquaSignal, NOEMA-005, NOEMA-007 and INFRA-001. No fifth stream was added.
- Catalogue: **12 Preliminary / 0 Published**. NOEMA-2026-016 is a sub-study within AquaSignal, not a new portfolio stream.

### AquaSignal / NOEMA-2026-006

- PR [#311](https://github.com/maisuradzee/bibmom/pull/311) merged on exact head `38ed29ca921e3c16f27b14839b7d137d1f118d91`; exact-head Quality CI [46153938582](https://github.com/maisuradzee/bibmom/actions/runs/46153938582) succeeded: **925 passed, 1 skipped**.
- NEA 2025 aggregate snapshot records distinct reporting frames: 124 combined points, 74 routine hydrogeological points, 50 field-instrumental points, 74 laboratory-sampling points, 681 reported analysis-group counts, 73 surface-water parameter-coverage points and a separate 50-point nitrate field table (30 springs, 19 boreholes, 1 household well). Unique-site overlap and nitrate concentrations are not published in this snapshot.
- Regional laboratory and nitrate rows are checked against their source-table totals. Raw PDF bytes were not available to this runtime; its SHA-256 is not claimed.
- NOEMA-2026-016 cross-checks:
  - NFA official 2023 release: 624 non-compliances and a rounded 12% across more than 5,000 combined food and drinking-water samples. This is not a water-only rate and the exact denominator is not stated in the release.
  - Public Defender's 2025 report: 520 planned drinking-water samples in 2023 and 850 in 2024 (including packaged water). These are plans, not completed sample counts.
  - The same report describes limits in regional/municipal interpretation of published monitoring compilations and recommends a consolidated information platform and locally appropriate communication. Its 35-village/15-municipality/5-region visits are fact-finding, not a representative national water-quality survey.
  - The NFA 2023 XLSX download remains inaccessible to the current reader; no workbook bytes, row-level contents or SHA-256 were obtained.
- New files: `data/noema-006/georgia-drinking-water-monitoring-frames-2023-2024.json` and schema; `noema_core/monitoring_frames.py`; `tests/test_aquasignal_monitoring_frames.py`; `research/preprints/NOEMA-2026-016-georgia-drinking-water-monitoring-disclosure-gap.md`; catalogue and portfolio metadata.
- The new gate rejects planned allocations, mixed food/water summaries, missing exact integer numerator/denominator, missing sampling frame, missing standard/method and invalid numerator bounds. Passing is only a rate-candidate metadata check, not potability, legal compliance or health-risk assessment.
- Sources: [NFA 2023 release](https://nfa.gov.ge/En/News/Details/489); [Public Defender report](https://ombudsman.ge/res/docs/2025041010211260067.pdf); [JECM secondary analysis](https://doi.org/10.52340/jecm.2025.01.25); [NEA 2025 annual report](https://nea.gov.ge/en/Download/File/1444).

### INFRA-001

- PR [#312](https://github.com/maisuradzee/bibmom/pull/312) remains Draft. Exact-head CI was run against Main base `053f6a744600625f3e8af1b669ba7c1c5ba1c051`, head `1e411f583f577d4b05994b38b6777811f9277b47`.
- Exact-head Quality CI [46154613559](https://github.com/maisuradzee/bibmom/actions/runs/46154613559): **938 passed, 1 skipped**. All 50 named CI step bodies match the contract. Public credential preflight scanned 500 tracked UTF-8 text files, skipped 3 binary/non-UTF-8 files and reported 0 configured findings. Since the subsequent docs-only PR #315 will advance Main, PR #312 must be refreshed again before any merge.
- The scanner is pattern-based, does not scan Git history or binary/non-UTF-8 files, and is not proof that the repository contains no secrets. The workflow, manifest and validator share one repository trust boundary. PR #312 remains Draft pending independent security review; no security certification is claimed.
- PR #307 was closed as superseded; its history remains available.

### NOEMA-005 and NOEMA-007

- NOEMA-005: no new physical hardware experiment in Run 60. Run 59's frozen x86-64 KVM replication remains the latest new CPU-thread evidence; bare-metal x86-64 and ARM64, native per-method memory and DRAM counters remain outstanding.
- NOEMA-007: no new privacy-approved Georgian warning-event or after-action data was obtained. No new delivery, comprehension, action or causal-effect metric is claimed.

### CI and deployment

- Main Quality CI after AquaSignal merge [46154013005](https://github.com/maisuradzee/bibmom/actions/runs/46154013005): SUCCESS.
- Main Quality CI after PR #313 [46154330441](https://github.com/maisuradzee/bibmom/actions/runs/46154330441): SUCCESS; 925 tests passed, one skipped.
- Final Run 60 Main Quality CI after PR #314 [46154593098](https://github.com/maisuradzee/bibmom/actions/runs/46154593098): SUCCESS; 925 tests passed, one skipped.
- Main Pages deployment after AquaSignal merge [46154013054](https://github.com/maisuradzee/bibmom/actions/runs/46154013054): SUCCESS.
- Pages deployment after PR #313 [46154330299](https://github.com/maisuradzee/bibmom/actions/runs/46154330299): SUCCESS.
- Final Run 60 Pages deployment after PR #314 [46154593102](https://github.com/maisuradzee/bibmom/actions/runs/46154593102): SUCCESS.
- PR #311 site build and publication-boundary checks passed as part of exact-head CI.
- No private well coordinates, household records, health records, raw sample rows, credentials, private keys or backup bytes were added. No new Supabase project or other project's database was created or used.

### Next priorities

1. AquaSignal: obtain the official NFA 2023 XLSX and data dictionary through an authorized route; reconcile planned 520/850 allocations with actual collected/valid/tested water samples; after 2026-12-01 check the 2027 plan submission, ministerial approval and annexes separately.
2. AquaSignal: obtain NEA 2021–2025 groundwater RAR bytes and reuse terms; verify digest before inspection; keep sample-level, station and public aggregate schemas separate.
3. INFRA-001: independent security review of PR #312, then consider provider-side push protection and an external rollback-resistant trust anchor; no production restore until owner-approved RPO/RTO and clean-host evidence exist.
4. NOEMA-005: physical x86-64/ARM64 experiments with Pairwise/Binned/Exact accumulators, RSS/native allocation, DRAM counters and uncertainty intervals.
5. NOEMA-007: obtain survey variance/replicate-weight documentation and privacy-approved Georgian warning-event aggregates with stage-specific denominators.



### Source-table correction — 2026-11-28

A second inspection of the NEA 2025 report corrected two errors in the first Run 60 transcription. The nitrate table header on p. 11 is **„საყოფაცხოვრებო ჭა“ (household well)**, not „საკონტროლო ჭა“ (control well). The **73 parameter-coverage points** appear under the **surface-water** section on p. 13, not groundwater. Corrected frames: groundwater **124 = 74 + 50**, with **74** laboratory sampling points; surface water **238 points / 2,571 samples / 73 parameter-coverage points**; nitrate field points **30 springs + 19 boreholes + 1 household well = 50**. The previous cross-matrix comparison is withdrawn. PR #316 carries the corrected JSON, schema, validator, tests and documentation. No concentration or compliance conclusion is changed.


## Post-PR400 verification — 2026-11-29

After the Run81 status synchronization PR #400 merged, the verified Main snapshot was `02df8dc6a6f0bbcbcdf8f606b3dbed5254b10158`. Main Quality CI [#46234628448](https://github.com/maisuradzee/bibmom/actions/runs/46234628448) and GitHub Pages build/deploy [#46234628476](https://github.com/maisuradzee/bibmom/actions/runs/46234628476) both succeeded. The current open-PR count at that verification point was 39 (the earlier Run81 audit snapshot recorded 40 while PR #400 was still open). Main remains unprotected according to the branch API, repository rulesets remain empty, PR #358 is still Draft on an old base, and Issue #362 remains open. This verification did not change protection settings or close/rebase stale PRs.



## Run107 — 2026-11-30 (research PRs in review)

- **Main inspected at run start:** `bd0d6d056bff4689b324bad852d610b00124f183`. Main's README/PROJECT_STATUS still lagged the actual Run105/Run106 repository tree; this PR records the current evidence without claiming it is already merged.
- **AquaSignal / NOEMA-2026-076:** direct review of [MEPA GIS catalogue page 7](https://portal.mepa.gov.ge/Ge/User/data?Links-page=7) found NEA122 groundwater observation-point metadata marked public/free, but its row lists SQL SDE/personal-computer storage and no portal-placement URL. NEA123/124 are separate hydrological/meteo station-location records. No payload, data dictionary, CRS or reuse terms were retrieved. Added a metadata-only snapshot and fail-closed ingestion gate.
- **NOEMA-005 / PR #497:** the previous quality workflow failed because four expected sanitised raw report files were missing from the branch. The four report payloads were reconstructed from the two primary and two repeat Actions artifacts; each decompressed SHA-256 matches the frozen summary before the files were added. The follow-up workflow is pending; no CI pass is claimed until the exact new head completes.
- **NOEMA-007:** no new warning-delivery, accessibility or protective-action event data were obtained; remain active with the existing data blocker.
- **NOEMA-009:** no new compatible Georgia wastewater/fecal-sludge or JMP revision/uncertainty export was obtained; no causal claim is added.
- **INFRA-001:** Main remains unprotected and no repository rulesets are present; PR #429 remains owner/review blocked. No merge, restore or security certification was performed.
- **Portfolio:** five active streams; research catalogue now includes NOEMA-2026-076 as Preliminary. No item was promoted to Published.
- **Safety:** public catalogue metadata and sanitised benchmark artifacts only; no personal contact fields, private water samples, secrets, private backups or external project databases were added.

PRs: [AquaSignal #499](https://github.com/maisuradzee/bibmom/pull/499) (quality and WRP checks passed); [NOEMA-005 #497](https://github.com/maisuradzee/bibmom/pull/497) (quality, native replication and WRP checks passed; awaiting independent review). Main at run start had successful quality and Pages deployment for exact SHA `bd0d6d056bff4689b324bad852d610b00124f183`. Full audit: [Run107](run-audits/2026-11-30-run-107.md).

## Run111 — 2026-11-30

**Main at run start:** `9ba8de1f1714ef641c2d1bade91d9ce529fb130d`. **NOEMA-005 protocol revision 2 merged:** PR #506, merge commit `8ab1338b8599eea36db89869377199ac4dd1884c`. **Current EIA evidence update:** PR #507 merged at `14cade5ca34eb0f0cedf294779c34b4f3aa73016` after exact-head CI; the final checked head was `26797b64d88f933e54649f031068d97b105a1799`.

### NOEMA-005 — source-aligned physical-host benchmark

- A direct source audit found the pinned C executable generates values through `value_at()`, implements only `triplet_order` and `grouped_cancellation`, and does not allocate/scan a resident input array.
- `pairwise_array()` merges worker partial sums; it is not a memory-backed input workload.
- The executable emits one process peak RSS after all cases. It cannot support per-algorithm RSS comparisons or DRAM-bandwidth claims.
- Protocol revision 2 removes `resident_array` from the active workload matrix, reports generated-input throughput, records cache/LLC metadata only as context, and explicitly defers resident-array/DRAM experiments until implemented and isolated.
- Revised matrix: 160 correctness + 160 performance configurations = 320 per host; four qualifying physical hosts; 25,600 measured runs and 6,400 warm-ups.
- PR #506 merged after exact-head Quality CI, native x86-64/ARM64 hosted-runner jobs and WRP reproduction succeeded. Quality CI ran 1,629 tests with one optional skip. Hosted runners remain VM evidence, not independent bare-metal replication. No physical-host benchmark was executed.

### NOEMA-009 / NOEMA-2026-065 — Bakuriani and Didi Mitarbi wastewater EIA

- The NEA notice lists a procedure start date of 2026-11-19, a public hearing on 2026-12-29 at 14:00 in the Bakuriani cinema building, and written comments through 2027-01-20 inclusive.
- The Environmental Assessment Code consolidated version dated 2026-06-24 defines “day” as a working day (Article 3(1)(p)); Article 12(4) provides a 40-working-day comment period, Article 12(5) a 25–30-working-day hearing window and at least 20 working days' hearing notice.
- The NEA “დაწყების თარიღი” is not assumed to be the EI portal publication date. Exact portal and hearing-notice timestamps and an authoritative working-day calendar were not obtained; legal timing is NOT VERIFIABLE, not a breach or compliance finding.
- The EIA report and annexes remain unreviewed. Ten evidence-review topics are recorded as not_reviewed. The IFC Water and Sanitation EHS Guidelines are used only as non-binding technical context.
- PR #507 carries the rebased evidence snapshot, closed schema, frozen summary, fail-closed validator, tests, catalogue/portfolio update and this status audit. It remains open pending CI.

### Other portfolio checkpoints

- **AquaSignal / NOEMA-2026-006:** the 2027 monitoring-plan deadline is 2026-12-01 and had not elapsed at this snapshot. Submission, approval, publication and implementation remain separate evidence milestones. NEA groundwater RAR payload and reuse terms remain unverified.
- **NOEMA-2026-007:** 112 SMS/video contact is kept separate from authority-to-population mass warning; no new service telemetry or user-outcome data were obtained in this run.
- **NOEMA-2026-009:** global WASH/JMP remains separate from local EIA case NOEMA-2026-065; the JMP raw country-year exports and compatible Georgian wastewater series remain blockers.
- **NOEMA-INFRA-001:** current PR #429 read-back: open, mergeable=false, 14 commits, 8 changed files and zero submitted reviews; ahead/behind counts were not returned. Do not rebase or merge as-is. Main protection remains an owner-side blocker. No repository protection settings were changed.

### Verification and publication boundary

- PR #506: Quality CI success (1,629 tests, one optional skip), native x86-64 and ARM64 hosted jobs success, WRP reproduction success; merged at the exact tested head.
- PR #507: Quality CI, native hosted x86-64/ARM64 jobs and WRP reproduction passed at exact head `26797b64d88f933e54649f031068d97b105a1799`; PR merged at `14cade5ca34eb0f0cedf294779c34b4f3aa73016`.
- GitHub Pages deployment after PR #506 was not independently verified in this run; the site is not declared updated from a PR or merge alone.
- All new research remains Preliminary. No record was promoted to Published; no private data, raw EIA personal data, private keys or restricted environmental samples were added.

## Run112 — 2026-11-30: current verified project state

**Research-integrated Main after PR #514:** `250cba887723f6718a339bd2fe9ff83ccf62e45d`. Run112 began from Main `9148d7b4b645dba27c0061fe597a52404de40ac8`. This status snapshot records the research changes; a documentation-only PR follows.

### Portfolio and publication
- Five active streams: AquaSignal / NOEMA-2026-006, NOEMA-005, NOEMA-007, INFRA-001 and NOEMA-009.
- Catalogue: 68 Preliminary / 0 Published. NOEMA-2026-047 updated to v1.2; NOEMA-005 hosted-memory evidence appended to the existing study. No new stream and no Published promotion.
- All five streams retain explicit blockers, next steps and success measures in `data/research-portfolio.json`.

### Run112 research progress
- **NOEMA-005:** two exact-head GitHub-hosted x86-64 memory-backed runs are frozen in canonical JSON records with SHA-256, artifact digest, source SHA and reproducer. Both use 96 MiB and a synthetic cancellation fixture. Naive 0/5 exact; long double and Neumaier 5/5. Runner L3 metadata differs (480 MiB vs 260 MiB), and 4-worker Neumaier speedup differs (6.068× vs 2.147×); effective input throughput is not DRAM bandwidth. No memory-controller counters and no physical-host replication.
- **NOEMA-007:** NOEMA-2026-047 v1.2 adds source-attributed coarse area-time presence context while preserving separate human-receipt, comprehension and action-feasibility denominators. No person-level mobility/disability/migration status, exact coordinates, device IDs or raw device logs. Four-cell fixture and derived output are synthetic only. UNDRR MHEWS 2026 counts (136 reporting countries; 64 with all four pillars) are country capability counts, not population coverage.
- **INFRA-001:** Main remains unprotected; PR #429 remains open, unmerged, mergeable=false, 14 commits, 8 files, zero submitted reviews. Issue #362 records current read-back and owner action.
- **AquaSignal:** 2027 monitoring-plan deadline 2026-12-01 had not elapsed at the 2026-11-30 snapshot. No new public confirmation located in the checked NEA pages; submission, approval, publication and implementation remain separate unverified milestones. NEA122–124 payload access remains blocked.
- **NOEMA-009:** the portal confirms 2023 scoping terminated (11 July), 2023 scoping completed (25 October), 2024 EIA terminated (30 September) and 2026 EIA active (19 November); document 2939 is listed on the 2024 termination date, with causality unverified. UWSCG's 2026-07-22 notice reports 43%, 19.3 km water-supply, 17.3 km sewerage and >GEL 50.6m budget; these are progress statements, not as-built evidence, and scope equivalence to the 2026 EIA is not established. The 2026-12-29 hearing and 2027-01-20 comment deadline remain listed. Exact portal publication timestamp and EIA report were not obtained, so Article 12 timing and environmental findings are not verified. Global JMP/GLAAS and Georgia wastewater data remain blocked.

### NOEMA-007 semantic correction
- Review identified that `movement_constraint_accessibility` conflated an accessibility need with an area-time presence context. PR #515 corrected the category list and changed the synthetic sign-language/video cell to `not_assessed`; its first Quality CI failed because the parent schema still forced every synthetic cell to use `SYNTH-` provenance.
- PR #517 merged with the complete correction and schema fix; PR #518 then corrected the catalogue summary. Both are integrated on Main.

### Integration and governance
- PR #511 corrected two accidental direct-main file additions by deleting exactly those two files through a PR; PR #512 reintroduced the validated NOEMA-005 files through a current-Main PR. The original direct commits remain in history; no force-push or history rewrite was performed.
- PR #513 merged the NOEMA-007 aggregate presence-context extension. PR #514 merged the second hosted NOEMA-005 report/reproducer.
- PR #510 was closed as superseded by #512. PR #87 remains open/unmerged; only a selected memory-benchmark subset was ported, while the remaining 22-file diff was not reviewed or promoted.
- Main branch protection is still `protected=false`; repository rulesets count is 0. Do not merge PR #429 as-is.

### CI and deployment
- PR #512: Quality CI 1,667 passed / 1 optional skip; WRP, native x86-64/ARM64 and memory-backed workflow passed.
- PR #513: Quality CI 1,678 passed / 1 skip; WRP and native x86-64/ARM64 passed.
- PR #514: Quality CI 1,686 passed / 1 skip; both frozen memory/cache-context reproducers passed; WRP and native x86-64/ARM64 passed.
- Main `60566077096a4639d152cad65b08ba818a984a81`: Quality CI 1,689 passed / 1 optional skip; WRP and Pages deployment passed. Main `5680a3c597352cffe772f45378bdbe39c5853f2e`: Quality CI 1,692 passed / 1 optional skip; WRP and Pages deployment passed.
- Full run record: `docs/run-audits/2026-11-30-run-112.md`.

## Run113 — 2026-11-30: current verified project state

**Main at run start:** `b45aa64722b54b750c06917fd6ca35a4a46cb825`. Research-integrated Main progressed through PR #514 (`250cba887723f6718a339bd2fe9ff83ccf62e45d`), PR #517 (`60566077096a4639d152cad65b08ba818a984a81`), PR #518 (`a449b60d5822105d3aaa2d9f47764d45e474e195`) and PR #519 (`5680a3c597352cffe772f45378bdbe39c5853f2e`).

### Portfolio and publication
- Five active streams: AquaSignal / NOEMA-2026-006, NOEMA-005, NOEMA-007, INFRA-001 and NOEMA-009.
- Catalogue: 68 Preliminary / 0 Published. NOEMA-2026-047 v1.2, NOEMA-2026-065 v1.2; NOEMA-005 hosted-memory evidence reconciled into the existing study. No new stream and no Published promotion.
- All five streams retain blockers, next steps and success measures in `data/research-portfolio.json`.

### Run113 work
- **NOEMA-005:** two GitHub-hosted x86-64 reports, 15 cases × 5 measurements each. Serial results: naive 0/5, long double 5/5, Neumaier 5/5. OpenMP across 1/2/4/8 workers: naive partials 0/20, long double 20/20, Neumaier-state 20/20. L3 sizes differ (480 MiB vs 260 MiB); the 96 MiB input is smaller than both, so cache-resident execution is possible, not proven. Four-worker speedups differ 6.068× vs 2.147×. Effective input throughput is not DRAM bandwidth. No bare-metal replication. Legacy PR #87 remains 25 ahead / 1,609 behind, 22 files, diverged and mergeable=false; preserve its history and port only independently validated components.
- **NOEMA-007:** removed the semantically invalid movement-constraint presence category; unassessed context now has an explicit `not_assessed/NOT-` provenance state for synthetic and observed aggregates. Accessibility remains in channel/format. No person-level mobility/disability/migration data.
- **NOEMA-009:** direct EI portal text-view read-back confirms four procedure statuses and a same-date listing of deficiency letter 2939. The letter's contents and causal relationship were not verified. Blank document cells in the extracted text view do not prove attachments are absent. The EIA report and non-technical summary remain unreviewed.
- **INFRA-001:** Main remains unprotected; PR #429 is 14 ahead / 813 behind, 8 files, mergeable=false. Issue #362 records owner action.
- **AquaSignal:** 2027 plan submission deadline is 2026-12-01; as of this 2026-11-30 snapshot it has not elapsed. No non-submission finding is made.

### CI and deployment
- PR #514, #517, #518 and #519 exact-head Quality CI passed; native x86-64/ARM64 checks passed where run; WRP reproduction passed on #519.
- Main post-PR-#519 Quality CI passed (1,692 passed / 1 optional skip); WRP reproduction and Pages deployment passed. PR #521 and #522 then merged; final Main `8d32051487d6619871fbd18280dcca888541b53b` Quality CI passed (1,694 passed / 1 optional skip), WRP and Pages passed.
- No physical-host benchmark, EIA report review, 112 service telemetry, NEA payload ingestion, private restore or independent peer review is claimed.

Full audit: [Run113](run-audits/2026-11-30-run-113.md).


## Run114 — 2026-11-30: current read-backs and three-run NOEMA-005 result

**Final Main:** `1d5df613e0c7bb510a2f2bb701cbd787d4058a79`. Main Quality CI: 1,701 passed / 1 optional skip; WRP reproduction and Pages deployment passed.

### NOEMA-005 — three hosted working-set sweeps

- Experiment NOEMA-2026-005-MEMORY-002 ran 24, 96, 384 and 768 MiB aligned resident arrays; 15 serial/OpenMP cases per size; one warm-up and five measured repetitions (300 measured runs per hosted sweep).
- Three runs used the same C-source, Python-runner and protocol SHA-256 values:
  - Azure-labelled, 32 MiB L3, ratios 0.75/3/12/24; workflow 46359363565; tested head `d1db3b753ff62a5d30aebd8de37a13a787f1a5a2`.
  - AWS-labelled, 480 MiB L3, ratios 0.05/0.2/0.8/1.6; workflow 46360265853; tested head `dd040191784dbaea7973a9e2886e1b25364123b6`.
  - Azure-labelled repeat, 32 MiB L3, ratios 0.75/3/12/24; workflow 46360803405; tested head `6febfb45c72a2e262f83efaf8b6232447facd6b1`.
- All three reproduced the same accuracy: serial naive 0/5, long double/Neumaier 5/5; OpenMP naive partials 0/20, long double/Neumaier-state 20/20.
- Four-worker effective input throughput differed substantially across runner contexts and repeated Azure-labelled runs. Do not pool timings or claim portable speedups. Eight requested workers were oversubscribed on four visible CPUs. Effective input throughput is not DRAM bandwidth.
- The first raw result is frozen in-repository as base64-gzip with manifest and Quality CI reproduction. Second/third raw reports remain in Actions artifacts; compact summaries, digests and a no-pooling comparison file are committed.
- Cache discovery uses Linux sysfs level/type/size/shared_cpu_list/id across every CPU. Only one level-3 Unified instance yields a nominal capacity ratio; multiple instances are not summed. No cache-residency, DRAM or NUMA claim.

### Methodological limitation

The C source reuses one initialized input array across a fixed serial-then-OpenMP case order; there is no cache flush, randomized order or per-method process isolation, and OpenMP state allocation/free is inside the timed call. This confounds cache state and means timings are exploratory composite measurements, not a method ranking or DRAM-bandwidth result. Protocol v2 with counterbalanced order, explicit cold/warm phases and hardware counters remains an UNTESTED IDEA.

### Other active streams

- **AquaSignal / NOEMA-006:** Decree №447 annual monitoring-plan deadline is 2026-12-01; it had not elapsed at this snapshot. NEA data payload and submission/approval/publication evidence remain blocked.
- **NOEMA-007:** UNDRR 2026 reports 136 countries with MHEWS, 64 with all four pillars and 72/136 reporting risk knowledge. Country counts are not population coverage. Georgian warning-event telemetry remains unavailable.
- **NOEMA-009:** NEA public hearing is listed for 2026-12-29; written comments through 2027-01-20. EIA report and exact portal timestamp unavailable; no legal-compliance or environmental-impact conclusion.
- **INFRA-001:** PR #429 is 14 ahead / 843 behind; Main protection metadata reports protected=false and zero rulesets. PR #429 remains unmerged pending owner action and independent restore review.

### Portfolio and limits

Five active streams remain. Catalogue: 68 Preliminary / 0 Published. No Published promotion. No physical-host or ARM64 experiment, memory-controller counters, private restore, live NEA telemetry, Georgian warning-event outcome data or EIA report review is claimed.

Full audit: `docs/run-audits/2026-11-30-run-114.md`.


## Run114 post-merge INFRA-001 read-back — 2026-11-30

PR #527 was merged at Main `27b9b9e6269789197f1309fb024c706739b8252c`. A fresh read-only comparison was then performed against that exact Main SHA.

- PR #429: 14 ahead / 951 behind, 14 commits, 8 files, 0 submitted reviews, diverged. GitHub follow-up read returned `mergeable=false` / `mergeable_state=dirty` (the initial null/unknown response was superseded). Snapshot: `data/infra001/pr429-readback-post-merge-main-2026-11-30.json`.
- PR #87: 25 ahead / 1,747 behind, 31 commits, 22 files, 0 submitted reviews, diverged. GitHub returned `mergeable=null` / `mergeable_state=unknown`; mergeability was not computed. Snapshot: `data/noema005/pr87-readback-post-merge-main-2026-11-30.json`.
- Main metadata still reports `protected=false`, zero repository rulesets; classic branch-protection endpoint returns HTTP 403 to this integration.
- These are Git metadata snapshots only. Neither PR is merged or rebased. PR #429 still needs owner-controlled Main protection, independent restore/security review and clean-host restore/anti-rollback evidence. PR #87 remains a legacy divergent branch and must not be merged or rebased as-is.


## Run115 — 2026-11-30

- Main at audit: `035a0b16be2631e5bd32f9a01dc673ccf7fbb496`; PRs #527, #528 and #530 merged on separate research/status branches with exact-head checks.
- NOEMA-005: four-size working-set sweep merged; hosted VM context only. PR #87 remains open/Draft and diverged, 25 ahead / 1,760 behind; mergeability unknown at the current read-back.
- INFRA-001: PR #429 remains open/unmerged, 14 ahead / 964 behind, diverged, no submitted reviews; Main is unprotected with zero rulesets. Owner action and independent restore review remain required.
- AquaSignal: NEA RAR still not retrieved or hashed; 2027 plan submission deadline 2026-12-01 remains upcoming at this snapshot.
- NOEMA-007 and NOEMA-009: reviewed; no new outcome or raw data evidence was obtained.
- Catalogue remains 68 Preliminary / 0 Published. Main build, reproduction, Quality validate and Pages deploy succeeded for the exact SHA above.

Full audit: `docs/run-audits/2026-11-30-run-115.md`.


## Run118 — 2026-11-30

- **NOEMA-005:** PR #548 merged; exact-head MEMORY-004 full counterbalanced sweep passed with 300 measured case-runs on one GitHub-hosted AWS x86-64 context. Frozen raw artifact and deterministic reproducer added. Correctness counts were consistent across all four sizes; eight-worker cases were oversubscribed on a four-CPU runner. No portable performance or DRAM-bandwidth conclusion.
- **AquaSignal / NOEMA-006:** PR #550 merged; official WIS Georgia landing-page access boundary recorded. No underlying freshwater view/API retrieved. Submission, ministerial approval, public release, implementation and data access remain unverified; 2026-12-01 deadline is upcoming at this snapshot.
- **NOEMA-007:** reviewed; no new warning receipt/action outcome dataset.
- **NOEMA-009:** reviewed; no new JMP/GLAAS or Georgian wastewater input data.
- **INFRA-001:** Main protection remains owner-blocked: branch metadata `protected=false`, rulesets empty, protection endpoint 403. PR #358 is 6 ahead / 1,312 behind; PR #429 is 14 ahead / 1,091 behind. Both have 0 submitted reviews and mergeability currently unknown. Neither was merged or rebased.
- Catalogue: 73 Preliminary / 0 Published. GitHub Pages deployment succeeded for Main 598d460ef537cfa3d972a5151c7613874ecf6e53 (deployment workflow 46381218413). A new deployment for the post-PR551 Main will be checked separately.

Full audit: `docs/run-audits/2026-11-30-run-118.md`.


## Run118 follow-up — 2026-11-30

- Main advanced to `beeddcf1842fc2979aca4f99c25eb4d3996f1a8c` through PR #552, which records a schema-validated INFRA-001 live governance snapshot. Main metadata reports `protected=false`, 0 repository rulesets; classic protection details remain inaccessible to the integration (HTTP 403).
- PR #551 incorporated that Main commit without rewriting history. Its corrected frozen Run118 payload now matches the manifest gzip SHA-256; its catalogue regression test now expects 73 Preliminary records and checks NOEMA-2026-083.
- The first post-correction CI attempts exposed these issues; both were fixed. A fresh exact-head Quality CI, frozen-result reproduction, WRP reproduction, native smoke, site build and publication-boundary run is required before PR #551 can merge.
- PR #429 and #358 remain open/unmerged and require owner-controlled protection and independent restore review.


## Run134 identifier integrity follow-up

A post-merge catalogue read-back found NOEMA-2026-073 already belongs to the existing NEA meteo.gov.ge privacy study. The NOEMA-005 bit-decode draft was moved to the unused NOEMA-2026-134 identifier in corrective PR #588. The existing catalogue record and the 81-item preliminary catalogue were not changed. A new regression test checks draft/catalogue ID uniqueness.
