# NOEMA-2026-028 — warning receipt, impact-window and lead-time evidence contract

- **ID:** NOEMA-2026-028
- **Date / last updated:** 2026-11-29
- **სტატუსი:** preliminary
- **მტკიცებულების სტატუსი:** FACT / REPRODUCED RESULT (synthetic fixture) / INFERENCE / HYPOTHESIS / UNTESTED IDEA
- **თარიღი / ბოლო განახლება:** 2026-11-29
- **სფერო / გეოგრაფიული ფარგლები:** event-level early-warning timing; synthetic fixture only, no geographic inference
- **ავტორი / მომზადების სისტემა:** NOEMA Research
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION

## საკვლევი კითხვა

How can an event-level warning evaluation distinguish warning issuance, device delivery, human receipt, predicted impact windows and observed hazard onset without treating any one timestamp as proof of the others?

## ადამიანური სარგებელი და პრიორიტეტი

- **ვის ეხმარება:** emergency-management agencies, meteorological/hydrological services, warning-system evaluators and communities exposed to sudden-onset hazards.
- **სავარაუდო მასშტაბი:** potentially multi-hazard and international; no population or loss estimate is made by this contract.
- **გადაუდებლობა:** medium-high for measurement quality because a false claim of usable lead time can hide last-mile and response constraints.
- **სარგებლის მექანიზმი:** separating issuance, delivery, human receipt and impact timing helps identify where warning chains lose usable time, while preventing endpoint telemetry from being reported as people reached.
- **Success measure:** exact synthetic reproduction of interval-bounded issuance/receipt-to-impact metrics; device delivery never becomes human receipt; unknown or unsynchronized timing fails closed.

## მოკლე შეჯამება

UNDRR and CIMA Research Foundation's 2024 risk-knowledge handbook, hosted on the WMO website treats hazard speed of onset and the time window between warning and impact as inputs to defining an opportunity for early action. UNDRR defines early warning as enabling timely action in advance of hazardous events. A peer-reviewed 2021 flood-warning study distinguishes alert lead time from emergency-warning lead time using the time between warning issuance and predicted impact. These sources support tracking the timing chain, but do not establish that a positive lead-time interval guarantees action.

NOEMA adds a synthetic-only contract with separate timestamps and explicit evidence bases. It computes conservative lead-time bounds from timestamp intervals and clock uncertainty. Device-delivery evidence is labelled as device delivery, not human receipt. Forecast impact windows remain distinct from observed onset intervals. No real Georgian or other event data were used.

## მტკიცებულების ეტიკეტები

- **FACT:** The 2024 Handbook on the use of Risk Knowledge for Multi-Hazard Early Warning Systems is credited to UNDRR and CIMA Research Foundation and hosted on WMO's website describes hazard temporal characterization, including speed of onset and the time lag between precursor signs and impact; it says the potential window between warning and impact informs early-action planning.
- **FACT:** UNDRR defines an early warning system as an integrated system that enables people and institutions to take timely action before hazardous events; it identifies risk knowledge, detection/forecasting, warning dissemination and preparedness/response as interrelated elements.
- **FACT:** Kuller et al. (2021) distinguish flood alerts and emergency warnings partly by lead time between warning issuance and predicted impact.
- **REPRODUCED RESULT:** the committed synthetic fixture reproduces exact lower/upper lead-time bounds. The fixture's device-delivery receipt remains labelled device delivery, not human receipt; actionability and population inference are disabled.
- **INFERENCE:** a single issue timestamp is insufficient to claim a person received a warning; a device endpoint delivery record is also insufficient to prove a person read or understood it.
- **HYPOTHESIS:** event-level, privacy-preserving timing records with clock uncertainty and receipt-basis metadata can improve diagnosis of last-mile warning delays.
- **UNTESTED IDEA:** apply the contract to authorised, aggregated Georgian warning-event records with synchronized clocks, documented forecast windows, observed-onset evidence and independent privacy/survey review.

## წყაროები და არსებული ცოდნა

1. **Official guidance:** United Nations Office for Disaster Risk Reduction and CIMA Research Foundation (2024). Handbook on the Use of Risk Knowledge for Multi-Hazard Early Warning Systems. WMO-hosted publication page dated 2024-09-17. https://public.wmo.int/files/handbook-use-of-risk-knowledge-multi-hazard-early-warning-systems
2. **Official definition:** UNDRR, Definition: Early warning system. https://www.undrr.org/terminology/early-warning-system
3. **Peer-reviewed:** Kuller, M., Schoenholzer, K., & Lienert, J. (2021). Creating effective flood warnings: A framework from a critical review. Journal of Hydrology, 602, 126708. https://doi.org/10.1016/j.jhydrol.2021.126708

The WMO handbook states that hazard temporal characterization and the window of opportunity between warning and impact are relevant to early-action planning. The UNDRR definition describes the end-to-end, people-centred system. Kuller et al. support the distinction between warning issuance and predicted impact. None of these sources licenses NOEMA to infer actual human receipt or protective action from a delivery timestamp.

## მონაცემთა წარმოშობა და საჭიროებები

- **Current input:** deterministic synthetic fixture only; no live warning feed or private records.
- **Public artifact:** data/noema-007/warning-timing-synthetic.json; no respondent, device, phone, address, exact household location or raw message fields.
- **Schema:** strict JSON Schema Draft 2020-12; unknown fields are rejected.
- **Source digest:** no hash is claimed for live source pages; repository Git blob SHA identifies the committed fixture after merge.
- **Needed for real evaluation:** authority issue timestamp, delivery evidence with precise semantics, optional human acknowledgement or respondent-recall basis, forecast impact interval or observed-onset interval, clock synchronization evidence, hazard/event reference, privacy approval and small-cell suppression.
- **License:** only public source metadata and synthetic values are included; no third-party dataset is redistributed.

## ჰიპოთეზა და კონკურენტი ახსნები

**Hypothesis:** separating the timestamp chain will reveal whether low usable lead time arises before issuance, during delivery, at human receipt, or from a short hazard-onset window.

**Alternative explanations:** timestamp gaps may reflect clock drift, logging delays, forecast revisions, post-event data entry or inconsistent definitions rather than operational warning delay. A long interval may still be unusable because of mobility, accessibility, shelter, transport, trust or resource constraints.

**Discriminating evidence:** synchronized authority/device clocks, documented message semantics, forecast-version history, observed-onset intervals and independently assessed action feasibility.

## კონკურენტი ახსნები და დამოუკიდებელი გამეორება

Clock drift, delayed logging, forecast revisions and retrospective data entry can create apparent timing gaps. A longer warning interval can still be unusable because of mobility, accessibility, transport, shelter, trust or resource constraints. No independent event or device replication has been performed; the only reproduced result is the deterministic synthetic fixture.

## შემოწმების მეთოდი

- **Protocol:** validate a closed aggregate record; calculate lower and upper bounds for issue-to-impact and receipt-to-impact; preserve receipt basis and impact basis.
- **Code:** noema_core/warning_timing.py; scripts/reproduce_noema007_warning_timing.py.
- **Tests:** tests/test_noema007_warning_timing.py.
- **Environment:** deterministic Python datetime arithmetic; JSON Schema Draft 2020-12.
- **Synthetic fixture:** issue 10:00:00 UTC ±2 seconds; device delivery 10:05:00 UTC ±30 seconds; forecast impact window 10:30:00–10:45:00 UTC; clocks marked verified.
- **Expected issue-to-impact interval:** 1,798–2,702 seconds.
- **Expected device-delivery-to-impact interval:** 1,470–2,430 seconds.
- **No random seed:** fixture is fixed and contains no real event observations.
- **Uncertainty:** interval arithmetic propagates the declared timestamp uncertainty; it does not estimate unknown clock drift or forecast error.
- **Failure cases:** missing receipt, unknown impact, unverified clocks, interval crossing zero, negative lead time, inconsistent basis/timestamp pairing, raw log or identifier fields.

## შედეგები და ინტერპრეტაცია

The synthetic fixture returns a positive interval for both issue-to-impact and device-delivery-to-impact. The receipt metric is explicitly labelled as device delivery and sets human_receipt_established=false. If receipt is missing, only issue-to-impact remains. If clock synchronization is unverified or impact time is unknown, the timing estimate is null. A caller-declared verified clock is not independently authenticated by this prototype. A negative interval is preserved as negative; it is never clamped to zero.

The synthetic record marks clock synchronization as verified by the caller, but the contract reports that this assertion is not independently authenticated. A direct human-acknowledgement basis is likewise a record claim, not an authenticated identity or message receipt.

These are software-contract results only. They are not observations about any real flood, warning authority or population.

## ინოვაცია / პრაქტიკული გადაწყვეტა

- **Prototype:** a strict, event-level timing contract that keeps issue, receipt and impact intervals separate.
- **Human benefit:** prevents false assurance from message-delivery counts and exposes where lead time may be lost.
- **Feasibility:** deterministic and low-cost; can be integrated with aggregate after-action review after data-controller and privacy approval.
- **Safety:** no automatic alert, evacuation recommendation, potability decision, causal effect or population estimate.
- **Failure modes:** clock drift, inaccurate forecast windows, retrospective timestamps, device delivery mistaken for human receipt, and small-cell disclosure.
- **Rollback:** remove the timing adapter without changing existing survey or event records.
- **Next test:** independently review the receipt semantics and apply only to an authorised, aggregated event dataset with documented clock synchronization.

## შეზღუდვები და გაურკვევლობები

- The fixture is synthetic; no real warning, delivery, receipt or impact data were used.
- A positive lead-time interval does not prove comprehension, action feasibility or protective action.
- Device delivery is not human receipt. Receipt-basis and clock-synchronization flags are caller-declared, not independently authenticated.
- Respondent recall is self-reported and is not equivalent to a synchronized operational timestamp.
- Forecast impact windows are not observed onset times.
- Uncertainty intervals only propagate declared timestamp uncertainty; they do not model all sources of clock drift or forecast error.
- No design-based survey estimate, causal effect, warning-system ranking or national performance conclusion is produced.
- Independent emergency-management, hydrometeorological, privacy and survey-methodology review remains outstanding.

## დასკვნა

We know that early-warning guidance treats the time window between warning and impact as relevant to early action. We reproduced a deterministic synthetic timing contract that keeps issuance, receipt basis and impact interval distinct. We infer that device delivery alone cannot establish human receipt. Whether this contract improves real warning operations remains a hypothesis requiring authorised event data and independent review.

## შემდეგი ნაბიჯები

1. Obtain independent emergency-management and hydrometeorological review of receipt-basis definitions.
2. Obtain an authorised aggregate Georgian warning-event dataset with documented clock synchronization and forecast/observed impact intervals.
3. Validate timestamp uncertainty and forecast-version provenance before any operational metric is reported.
4. Keep device delivery, direct acknowledgement, respondent recall and protective action as separate measures.

## შემოწმების სტატუსი

The frozen synthetic fixture and its expected bounds are checked by the dedicated reproduction script and regression tests. PR exact-head CI, site build and publication-boundary results must be read from the current PR checks; no post-merge deployment is claimed by this research note.

## წყაროები

- UNDRR and CIMA Research Foundation (2024; WMO-hosted page dated 2024-09-17): https://public.wmo.int/files/handbook-use-of-risk-knowledge-multi-hazard-early-warning-systems
- UNDRR, Early warning system: https://www.undrr.org/terminology/early-warning-system
- Kuller et al. (2021), Journal of Hydrology 602, 126708: https://doi.org/10.1016/j.jhydrol.2021.126708

## ცვლილებების ისტორია

- 2026-11-29: initial Preliminary timing-contract prototype, strict schema, synthetic frozen fixture and regression tests.
