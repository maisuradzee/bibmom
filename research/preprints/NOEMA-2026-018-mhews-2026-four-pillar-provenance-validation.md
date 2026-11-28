# NOEMA-2026-018 — MHEWS 2026: four-pillar completeness and source-snapshot validation

- **ID:** NOEMA-2026-018
- **სტატუსი:** preliminary
- **მტკიცებულების სტატუსი:** FACT / REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA
- **თარიღი / ბოლო განახლება:** 2026-11-28
- **სფერო / გეოგრაფიული ფარგლები:** გლობალური ქვეყნების დონის MHEWS ანგარიშგება
- **ავტორი / მომზადების სისტემა:** NOEMA

## საკვლევი კითხვა

როგორ უნდა შეინარჩუნოს NOEMA-007-მა 2026 წლის გლობალური მრავალსაფრთხიანი ადრეული გაფრთხილების სისტემების (MHEWS) ოთხი საყრდენის მონაცემთა წარმომავლობა ისე, რომ ქვეყნების შესაძლებლობების აგრეგატები არ გადაიქცეს მოსახლეობის დაფარვის ან რეალური მოქმედების მაჩვენებლად?

## ადამიანური სარგებელი და პრიორიტეტი

- **ვის ეხმარება:** კატასტროფის რისკის შემცირების უწყებებს, ადგილობრივ თემებს, ჰუმანიტარულ ორგანიზაციებსა და ადრეული გაფრთხილების სისტემების შემფასებლებს.
- **სავარაუდო მასშტაბი:** 2026 წლის ანგარიშში 136 ქვეყანა აცხადებს MHEWS-ის არსებობას; მხოლოდ 64 აღწერს ოთხივე საყრდენის შესაძლებლობას.
- **გადაუდებლობა:** მაღალი, რადგან 2027 წლის Early Warnings for All მიზანი ახლოვდება და ანგარიშში მნიშვნელოვანი end-to-end ხარვეზებია.
- **ზიანის/სარგებლის შესაძლო მექანიზმი:** რისკის ცოდნის, მონიტორინგის, გაფრთხილების გავრცელებისა და მზადყოფნის ერთიან ჯაჭვში შეფასება.
- **წარმატების საზომი:** source snapshot-ის დახურული schema validation; ყველა წარმოებული პროცენტის და denominator-ის გაყინულ snapshot-თან გამეორება; მოსახლეობის დაფარვისა და ქცევითი შედეგების არასწორი ინტერპრეტაციის თავიდან აცილება.

## მოკლე შეჯამება

UNDRR/WMO-ის 2026 წლის ანგარიში მიუთითებს, რომ 136 ქვეყანა აცხადებს MHEWS-ს, მაგრამ მხოლოდ 64-ს აქვს ანგარიშში ოთხივე საყრდენის შესაძლებლობა. რისკის ცოდნა ყველაზე სუსტი საყრდენია. არსებული source snapshot-ს ადრე არ ჰქონდა ცალკე JSON Schema, ხოლო reproducer ამოწმებდა ზოგიერთ ველს, მაგრამ არა მთელ source-provenance ობიექტს. დაემატა დახურული schema და verifier, რომელიც არითმეტიკამდე ამოწმებს წყაროს, თარიღებსა და ველების ზუსტ სტრუქტურას.

## მტკიცებულების ეტიკეტები

**FACT:** UNDRR/WMO-ის 2026 წლის ანგარიშის ოფიციალური გვერდი გამოქვეყნდა 2026-11-11. მონაცემთა reference cutoff არის 2026 წლის აგვისტო. ანგარიშის გვერდზე მითითებულია 136 ქვეყანა MHEWS-ით; 64 ოთხივე საყრდენით; რისკის ცოდნა 72 ქვეყანაში; detection/monitoring/forecasting 102-ში; warning dissemination 123-ში; preparedness to respond 111-ში.

**REPRODUCED RESULT:** გაყინული source snapshot-იდან გამოთვლილი ოთხი წილის შედეგებია: risk knowledge 52.9412%; detection/monitoring/forecasting 75.0000%; warning dissemination 90.4412%; preparedness 81.6176%; ოთხივე საყრდენი 47.0588%. Preparedness average score 2022 წლის 0.74-დან 2026 წლის 0.70-მდე შემცირდა, ანუ -0.04 absolute change. ეს არის snapshot arithmetic, არა ახალი ქვეყნების მონაცემების დამოუკიდებელი შეგროვება.

**FACT:** UNDRR-ის გვერდი რისკის ცოდნას ოთხიდან ყველაზე სუსტ საყრდენად აღწერს. WMO-ს ოფიციალური პრესრელიზი იუწყება, რომ უფრო სრულყოფილი MHEWS შესაძლებლობის მქონე ქვეყნებში disaster-related mortality დაახლოებით ექვსჯერ დაბალია; ეს არის cross-country association და არა მიზეზობრივი შეფასება. ამ ჩანაწერში დაზარალებული ადამიანების რაოდენობის ზუსტი შეფარდება არ გამოიყენება.

**INFERENCE:** 64/136 = 47.0588% აჩვენებს, რომ ანგარიშგების მქონე ქვეყნების ნახევარზე ნაკლები აღწერს ოთხივე საყრდენს. ეს არ არის მოსახლეობის 47.1%-ის დაცვა ან დაუცველობა. ოთხი საყრდენის მარგინალური რაოდენობები არ გვიჩვენებს თითოეული ქვეყნის გადაფარვას; მხოლოდ გამოქვეყნებული all-four მაჩვენებელი იძლევა intersection-ის რაოდენობას.

**HYPOTHESIS:** რისკის ცოდნისა და მზადყოფნის ცალკეული, source-versioned ინდიკატორები უფრო სასარგებლო იქნება NOEMA-007-ის action-readiness კვლევისთვის, ვიდრე ერთი საერთო MHEWS coverage score.

**UNTESTED IDEA:** ქვეყნების დონის ანგარიშგების დაკავშირება უფლებამოსილ, privacy-safe subnational warning-event და after-action მონაცემებთან ისე, რომ ქვეყნის შესაძლებლობა არ ჩაანაცვლოს ადამიანის მიერ გაფრთხილების მიღება, გაგება ან მოქმედება.

## არსებული ცოდნა და წყაროები

1. UNDRR. *Global Status of Multi-Hazard Early Warning Systems 2026*. გამოქვეყნდა 2026-11-11; წყარო: Sendai Framework Monitor (2026). https://www.undrr.org/reports/global-status-mhews-2026. წვდომა: 2026-11-28.
2. WMO. *Global Status of Multi-Hazard Early Warning Systems 2026*. Publication page, 2026-11-11. https://public.wmo.int/resources/publication-series/global-status-of-multi-hazard-early-warning-systems/gsmhews-2026. წვდომა: 2026-11-28.
3. WMO. *Escalating hazards demand escalated action*. 2026-11-12 (official page updated with the 2026 report). https://wmo.int/media/news/escalating-hazards-demand-escalated-action. წვდომა: 2026-11-28.

## მონაცემთა წარმოშობა და საჭიროებები

- **მონაცემთა წყარო / მფლობელი:** UNDRR/WMO-ის საჯარო ანგარიშის გვერდი; ქვემდებარე წყარო მითითებულია როგორც Sendai Framework Monitor (2026).
- **ვერსია / პერიოდი / გეოგრაფიული დაფარვა:** Global Status of MHEWS 2026; 136 reporting countries; source page says data as of August 2026.
- **მიღების თარიღი:** 2026-11-26 source snapshot; source page rechecked 2026-11-28.
- **ფაილის SHA-256:** snapshot is committed JSON; original report PDF bytes are not copied into this change and no PDF digest is claimed.
- **ერთეულები და მნიშვნელი:** ყველა pillar count იყოფა 136 reporting countries-ზე; არ არის population denominator.
- **ჯერ კიდევ საჭირო მონაცემები:** Appendix C-ის სრული country mapping-ის გადამოწმება, underlying Sendai Framework Monitor export/version, და საქართველოს უფლებამოსილი subnational warning-event/after-action aggregates.

## შემოწმების მეთოდი

- კოდი: `scripts/reproduce_noema007_mhews_snapshot.py`.
- Schema: `data/noema-007/mhews-2026-source-snapshot.schema.json`.
- ტესტი: `tests/test_noema007_mhews_snapshot_schema.py`.
- Method: strict Draft 2020-12 schema validation before arithmetic, followed by existing denominator, range and intersection-bound checks.
- Mutation tests: boolean count, unknown source field, invalid date and missing interpretation boundary.
- შეზღუდვა: schema validation confirms shape and declared provenance fields, not publisher authenticity, source PDF byte identity or accuracy of manually transcribed source counts.

## შედეგები და ინტერპრეტაცია

**REPRODUCED RESULT:** schema validation and existing frozen arithmetic are exercised in PR CI. This verifies the committed snapshot structure and deterministic derived values only.

**INFERENCE:** a closed source schema reduces accidental drift and prevents unreviewed fields from entering the derived calculation; it cannot prove that a source transcription is correct.

## ინოვაცია / პრაქტიკული გადაწყვეტა

- **პროტოტიპი:** source snapshot is now validated against a closed schema before any percentage calculation.
- **ადამიანური სარგებელი:** country-level capability indicators are less likely to be silently reinterpreted as population protection or operational action.
- **განხორციელებადობა:** small Python validator using the project's existing jsonschema dependency.
- **უსაფრთხოება:** no respondent-level, household, geolocation or private warning-event data are stored.
- **შემდეგი ტესტი:** compare source snapshot with the official Appendix C country mapping and independently reviewed Sendai Monitor metadata.

## შეზღუდვები და გაურკვევლობები

- The underlying report PDF and Sendai Monitor export were not downloaded or hashed in this run.
- Source values remain a manually transcribed public-page snapshot; schema validation does not authenticate them.
- Marginal pillar counts do not identify country-level overlaps beyond the source-published all-four total.
- The reported mortality and affected-person differences are associations, not causal effects.
- Country-level capability counts are not individual warning receipt, comprehension, feasible action or avoided loss.
- No Georgia-specific operational effectiveness estimate is made.

## დასკვნა

ვიცით, რომ 136 ქვეყანა აცხადებს MHEWS-ს და 64 ოთხივე საყრდენის შესაძლებლობას. Frozen snapshot-ის არითმეტიკა ხელახლა მიიღება. რისკის ცოდნა ანგარიშში ყველაზე სუსტი საყრდენია, მაგრამ ქვეყნების დონის შესაძლებლობები არ ზომავს მოსახლეობის რეალურ დაცვას. ახალი schema აძლიერებს snapshot-ის სტრუქტურულ სანდოობას, თუმცა წყაროს ავთენტურობის ან დამოუკიდებელი შეფასების შემცვლელი არ არის.

## წყაროები

- https://www.undrr.org/reports/global-status-mhews-2026
- https://public.wmo.int/resources/publication-series/global-status-of-multi-hazard-early-warning-systems/gsmhews-2026
- https://wmo.int/media/news/escalating-hazards-demand-escalated-action

## ცვლილებების ისტორია

- 2026-11-28 — source snapshot schema validation and frozen arithmetic audit.
