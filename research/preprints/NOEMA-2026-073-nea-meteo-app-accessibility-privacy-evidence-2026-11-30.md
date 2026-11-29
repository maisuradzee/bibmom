# NOEMA-2026-073 — NEA meteo.gov.ge app: public availability, privacy disclosures and warning effectiveness

- **ID:** NOEMA-2026-073
- **Date:** 2026-11-30
- **Status:** Preliminary; no independent accessibility, privacy or operational review
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY / RESEARCH / INNOVATION

## Research question

What can current public evidence establish about the official National Environmental Agency's meteo.gov.ge app, and what remains unknown about privacy, accessibility, warning delivery and protective action?

## Human benefit and priority

Official weather and hydrometeorological warnings can reduce harm only if people can access, receive, understand and act on them. A public app listing is a useful delivery channel, but it is not proof that a warning reaches people at risk, is accessible to them, or leads to feasible protective action. The research therefore focuses on the evidence gap between app availability and end-to-end warning effectiveness.

## FACT — official app and announcement

- NEA's 16 November 2026 COP31 announcement says the Agency-developed **meteo.gov.ge** mobile app provides meteorological and hydrological information and early warnings to the public, state agencies and decision-makers.
- The Google Play listing identifies package `ge.gov.nea.mobileweather`, the National Environmental Agency as developer, a last-update date of 17 September 2026 and a **1K+** download band. The listing describes forecasts, maps and official weather warnings.
- The Apple App Store listing identifies the same app name and Agency provider, version 1.1.1 dated 21 September 2026, English and Georgian languages, and four ratings. It describes forecasts, maps and official warnings.
- The undated UNDP Georgia project page still describes the **SartMet** and **SmartAlert** applications as nearing completion. The reviewed sources do not establish whether those names are the same product, separate applications or components related to meteo.gov.ge. They are not silently equated.

## FACT — privacy disclosures and their limits

The NEA Weather Application Privacy Notice says the app does not require registration or a user account. It says the app may use a user-selected location, current location only when the user grants permission, device IP address, request date/time and technical logs. It says the app does not collect names, surnames, personal numbers, email addresses, phone numbers, passwords or profile data; it also says data are not sold or shared with advertisers and access may be limited to authorised NEA employees.

The same notice does **not** state specific transport/storage encryption details, a numeric retention period, a third-party processor inventory or explicit device-identifier handling.

The Google Play Data safety declaration says location and device/other IDs may be collected and that data are not encrypted; it says data are not shared with third parties. Google notes that Data safety information is provided by the developer and may change.

The Apple App Privacy label says the developer indicates **data not collected**. Apple states that this privacy information is developer-provided and has not been verified by Apple. The App Store page does not indicate accessibility features; this is missing disclosure, not proof that accessibility support is absent.

These platform declarations and the NEA privacy notice differ in scope and wording. The difference warrants a clarification from the Agency; it is not proof of unlawful processing, a vulnerability or an observed incident.

## Peer-reviewed evidence and external-validity boundary

Villarreal, MacPherson-Krutsky and Painter's formally refereed 2025 review synthesizes barriers to inclusive emergency alerts, including agency capacity, delayed or missing multilingual information, inaccessible channels, inaccurate translation and trust. Its recommendations include multiple channels, plain language, meaning-preserving translation and community partnership. The review is U.S.-focused; it informs the design of a Georgian accessibility assessment but does not estimate the prevalence of any barrier in Georgia.

## FACT — global early-warning context

The UNDRR/WMO *Global Status of Multi-Hazard Early Warning Systems 2026* (11 November 2026) reports 136 countries with some MHEWS capability and 64 reporting capabilities across all four pillars. The four pillars are disaster-risk knowledge; detection/monitoring/forecasting; warning dissemination/communication; and preparedness to respond.

## REPRODUCED RESULT

- `64 / 136 × 100 = 47.0588%` of countries reporting some MHEWS capability also report all four pillars.
- `136 - 64 = 72` countries are not reported as having all four pillars in this source snapshot.

The 72 figure means **not reporting all four pillars**, not proven absence of every capability. These are country-level capability reports, not population coverage or the proportion of people who receive and act on alerts.

The repository reproducer is:

```bash
python scripts/reproduce_noema007_meteo_app_evidence.py --check
python -m unittest discover -s tests -p 'test_noema007_nea_meteo_app_evidence.py' -v
```

## INFERENCE

- The official app is publicly listed and promoted by NEA, but public listing/download metadata does not measure active users, unique people, at-risk population coverage, alert delivery, human receipt, comprehension or protective action.
- The Android/iOS privacy declarations and the Agency notice need a versioned, platform-specific reconciliation. The current evidence cannot determine which categories are transmitted, stored or retained on each platform.
- The App Store's lack of indicated accessibility features is an information gap; it does not establish that the app is inaccessible.
- A mobile app is one dissemination channel within a four-pillar warning system. It cannot replace risk knowledge, reliable hazard monitoring/forecasting, preparedness or non-mobile channels.

## HYPOTHESIS

A versioned public alert interface with stable event identifiers, channel/language/format metadata and privacy-preserving aggregate delivery diagnostics could make it easier to test whether official warnings are reaching intended audiences without building person-level movement or disability profiles.

## UNTESTED IDEA — innovation

Create an opt-in, privacy-reviewed evaluation layer that reports aggregate counts separately for:
1. alert generated by the authorised warning source;
2. notification submitted to each platform;
3. platform delivery acknowledgement, where available;
4. human receipt survey;
5. comprehension;
6. action feasibility;
7. self-reported and independently verified protective action.

Do not pool these denominators. Do not collect precise location histories, device identifiers, disability or migration profiles in the public research dataset. Keep official warning issuance and content under the competent authority's control.

## Method and safety

The review used only public official agency pages and public app-store metadata. No app binary was installed, no user location was collected, no network traffic was intercepted and no private operational or user data was accessed. The derived assessment is deterministic and preserves the source-specific declarations without attempting to adjudicate them.

## Reproducibility and validation boundary

The repository CI validates the closed JSON Schema, recomputes the derived country-count arithmetic from the pinned source snapshot, and tests the privacy-disclosure and non-inference guards. Passing those checks establishes internal consistency of the captured public metadata only; it does not substitute for an independent app, privacy, accessibility or field-effectiveness audit.

## Limitations and blockers

- No dynamic Android/iOS testing, source-code review, SDK inventory or network capture was performed.
- No independent TLS, at-rest encryption, retention or third-party processor audit was performed.
- No assistive-technology or representative-user accessibility test was performed.
- No push-notification delivery, human receipt, comprehension, action-feasibility or protective-outcome dataset was available.
- Google Play's 1K+ band and Apple's four ratings are not population-reach or representative outcome measures.
- The relationship between the UNDP page's SartMet/SmartAlert names and meteo.gov.ge remains unresolved.
- Global MHEWS country-level figures do not provide Georgia-specific app effectiveness.

## Next steps

1. Request an Agency clarification mapping meteo.gov.ge to SartMet/SmartAlert and identifying the current Android/iOS versions.
2. Reconcile the store privacy labels with the Agency notice: location permission, IP/device identifiers, third-party processors, encryption in transit/at rest and retention periods.
3. Conduct an independent accessibility review in Georgian and English with representative users and assistive technologies.
4. Test notification delivery and expiry in an authorised sandbox using synthetic alerts; keep platform submission, delivery acknowledgement and human receipt separate.
5. Only after privacy and ethics review, run a small opt-in pilot with aggregate channel/language/format receipt, comprehension and action-feasibility measures.

## Sources

1. National Environmental Agency of Georgia. (2026-11-16). *The National Environmental Agency presented climate adaptation and early-warning results at COP31*. https://nea.gov.ge/En/News/3457
2. National Environmental Agency of Georgia. (undated). *Weather Application Privacy Notice*. https://nea.gov.ge/En/weather-app-privacy-notice
3. Google Play. (last updated 2026-09-17; accessed 2026-11-30). *meteo.gov.ge*. https://play.google.com/store/apps/details?id=ge.gov.nea.mobileweather
4. Apple App Store. (version 1.1.1 dated 2026-09-21; accessed 2026-11-30). *meteo.gov.ge*. https://apps.apple.com/ge/app/meteo-gov-ge/id6760638680
5. United Nations Development Programme, Georgia. (undated; accessed 2026-11-30). *Scaling-up Multi-Hazard Early Warning System and the Use of Climate Information in Georgia*. https://www.undp.org/georgia/projects/early-warning-climate-information
6. UNDRR and WMO. (2026-11-11). *Global Status of Multi-Hazard Early Warning Systems 2026*. https://www.undrr.org/reports/global-status-mhews-2026
7. Villarreal, M., MacPherson-Krutsky, C., & Painter, M. A. (2025-07). *Barriers and best practices for inclusive emergency alerts and warnings*. International Journal of Disaster Risk Reduction, 125, 105581. https://doi.org/10.1016/j.ijdrr.2025.105581

## Publication decision

Preliminary only. The source snapshot and arithmetic are reproducible, but privacy reconciliation, accessibility, notification delivery and warning-to-action effectiveness require independent technical and field validation. No operational or population-level effectiveness claim is made.
