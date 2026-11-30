# NOEMA-2026-007 — WRP 2025: warning receipt and ability to act, independent aggregate reproduction

- **ID:** NOEMA-2026-007-WRP2025-WARNING-ACTION-REPRO-001
- **სტატუსი:** preliminary
- **თარიღი:** 2026-11-27
- **სფერო:** ადრეული გაფრთხილება, გამოკითხვის მეთოდოლოგია და სტატისტიკური გამეორება
- **ავტორი/მომზადების სისტემა:** NOEMA

## საკვლევი კითხვა

შეუძლია თუ არა NOEMA-ს დამოუკიდებლად გაიმეოროს Lloyd's Register Foundation-ის World Risk Poll 2025-ის გლობალური მაჩვენებლები გაფრთხილების მიღებისა და გაფრთხილების შემდეგ მოქმედების შესაძლებლობის შესახებ, ზუსტი მნიშვნელების, შეწონვისა და საქართველოს ნიმუშის ზღვრის შენარჩუნებით?

## მოკლე შეჯამება

NOEMA-მ GitHub Actions-ის ცალკე workflow-ში ჩამოტვირთა LRF-ის საჯარო WRP 2025 Parquet მონაცემთა ნაკრები, გადაამოწმა ფაილის Git blob SHA-1, byte length და ადგილობრივი SHA-256, შემდეგ დამოუკიდებლად გამოთვალა რვა გაფრთხილების არხის აგრეგატები PROJWT წონით.

მიღებული მაჩვენებლები დაემთხვა გამომცემლის ერთ ათწილადამდე დამრგვალებულ შედეგებს: გაფრთხილება მიიღო 80.0%-მა; გაფრთხილების მიმღებთა შორის მოქმედების შესაძლებლობა ჰქონდა 63.8%-ს, მოქმედება ვერ შეძლო 35.8%-მა, ხოლო 0.5%-მა უპასუხა „არ ვიცი/უარი“. საქართველოს გაფრთხილების კითხვების ბაზა იყო 99, რაც გამომცემლის ქვეყნის რეიტინგის n>=100 ზღვარს ჩამორჩება.

## მტკიცებულებები

**FACT:** LRF-ის საჯარო Wave 4 მონაცემთა ნაკრები შეიცავს 143,459 რესპონდენტს და 140 ქვეყანასა/ტერიტორიას. მონაცემთა ლექსიკონი განსაზღვრავს PROJWT-ს, WP24181–WP24188 გაფრთხილების არხებს, WP24213-ს და WP24215-ს.

**REPRODUCED RESULT:** 2026-11-27-ის GitHub Actions workflow-მა ზუსტად დაადასტურა წყაროს pinned Git blob SHA-1 3e785688e067ded5fdfbe9b50721023ecea87826, ფაილის ზომა 7,070,416 bytes და ადგილობრივი SHA-256 07b4632826e13ec1975ec977b0e057b528547c6f7805c0838abc1586b78da56b. დამოუკიდებელმა გამოთვლამ დააბრუნა:
- warning-question base: 24,249;
- at least one warning: 16,996;
- weighted warning receipt: 80.011542% (publisher-rounded: 80.0%);
- warned/action base: 16,996;
- able: 9,479 (weighted 63.779158%, publisher-rounded 63.8%);
- unable: 7,383 (weighted 35.759146%, publisher-rounded 35.8%);
- don't know/refused: 134 (weighted 0.461696%, publisher-rounded 0.5%);
- Georgia impacted base: 101; warning-question base: 99.

**INFERENCE:** საქართველოს 99-კაციანი warning-question base ვერ აკმაყოფილებს ამ ანგარიშის n>=100 ქვეყნის რეიტინგის წესს. ეს არ ნიშნავს, რომ საქართველოს გაფრთხილების სისტემა ეფექტიანია ან არაეფექტიანია; ამ კონკრეტული გამოკითხვის საფუძველი არასაკმარისია ამ რეიტინგისთვის.

## რატომ არის ეს კითხვა მნიშვნელოვანი?

გაფრთხილების მიღება, მისი გაგება, მოქმედების შესაძლებლობა და ფაქტობრივი დამცავი მოქმედება სხვადასხვა შედეგია. მაღალი მიღების მაჩვენებელი თავისთავად არ ამტკიცებს, რომ ადამიანები დროულად გაფრთხილდნენ ან შეძლეს უსაფრთხო ადგილას გადასვლა. NOEMA-007 ამ ცვლადებს ცალ-ცალკე ინახავს, რათა ტექნიკური მიწოდება და ადამიანის რეალური შესაძლებლობა ერთ მაჩვენებლად არ გაერთიანდეს.

## მეთოდი ან ექსპერიმენტის გეგმა

- წყარო: LRF World Risk Poll 2025, pinned repository commit f2b810c3c4333de6347ad2c9eade3c48ae17be4c, ფაილი WRP_2025/WRP_2025.parquet.
- Source Git blob SHA-1: 3e785688e067ded5fdfbe9b50721023ecea87826; expected byte length 7,070,416; computed SHA-256 07b4632826e13ec1975ec977b0e057b528547c6f7805c0838abc1586b78da56b.
- წონა: PROJWT.
- გაფრთხილების ბაზა: WP24181 არ არის null; რვა არხიდან ნებისმიერი კოდი 1 ნიშნავს გაფრთხილების მიღებას. კოდები 2, 97, 98 და 99 რჩება კითხვაში ჩართული მნიშვნელის ნაწილად და არ ითვლება გაფრთხილებად.
- მოქმედების ბაზა: გაფრთხილების მიმღები 16,996 რესპონდენტი; WP24215-ის 1, 2, 98 და 99 კოდები მნიშვნელში შენარჩუნებულია.
- საქართველო: COUNTRY_ISO3=GEO; ზიანის გამოცდილების ბაზა (WP24213=1) და გაფრთხილების კითხვების ბაზა ცალკე დაითვალა.
- შეწონილი პროცენტი გამოითვალა როგორც შერჩეული პასუხის მქონე რესპონდენტთა PROJWT ჯამი გაყოფილი შესაბამისი სრული კითხვითი ბაზის PROJWT ჯამზე.
- Parquet ჩამოიტვირთა მხოლოდ დროებით GitHub Actions runner-ზე. საცავში ჩაიწერა მხოლოდ aggregate JSON; artifact-იც შეიცავს მხოლოდ aggregate JSON-ს და არა მიკრომონაცემებს.

## შედეგები და ინტერპრეტაცია

| საზომი | დამოუკიდებელი შედეგი | გამომცემლის დამრგვალებული შედეგი |
|---|---:|---:|
| გაფრთხილება მიიღო | 80.011542% | 80.0% |
| გაფრთხილებულთაგან მოქმედება შეეძლო | 63.779158% | 63.8% |
| გაფრთხილებულთაგან მოქმედება ვერ შეძლო | 35.759146% | 35.8% |
| არ ვიცი/უარი | 0.461696% | 0.5% |

შეწონილი წილების ჯამი 100%-ს იძლევა. შედეგი გამეორებულია მხოლოდ მითითებულ მონაცემთა ვერსიასა და მეთოდზე.

## კონკურენტი ახსნები

მოქმედების შეუძლებლობა შეიძლება უკავშირდებოდეს გაფრთხილების დაგვიანებას, ინფორმაციის გაუგებრობას, გადაადგილების შეზღუდვას, რესურსების ნაკლებობას, შეზღუდულ შესაძლებლობას ან სხვა კონტექსტურ ფაქტორს. ეს გამოკითხვა ამ მიზეზებს ერთმანეთისგან მიზეზობრივად ვერ არჩევს.

## ჰიპოთეზა

გაფრთხილების სისტემის ადამიანზე ორიენტირებული ხარისხი უკეთ შეფასდება, თუ მიწოდების გარდა ცალკე გაიზომება მიღება, გაგება, მოქმედების შესაძლებლობა და დამოუკიდებლად გადამოწმებული დამცავი მოქმედება. ეს ჰიპოთეზა საქართველოსთვის ჯერ არ შემოწმებულა.

## შეზღუდვები და გაურკვევლობები

- ეს არის გამომცემლის საჯარო მიკრომონაცემებზე დამოუკიდებელი არითმეტიკული გამეორება და არა დამოუკიდებელი გამოკითხვა.
- თვითრეპორტირებული გაფრთხილების მიღება არ ადასტურებს შეტყობინების timestamp-ს, მიწოდების წარმატებას ან გაგებას.
- „მოქმედება შეეძლო“ არ უდრის დადასტურებულ ევაკუაციას, თავშესაფარში გადასვლას ან ზიანის თავიდან აცილებას.
- გლობალური შეწონილი მაჩვენებლები საქართველოს შეფასებად არ უნდა იქნას წარმოდგენილი.
- საქართველოს 99-კაციანი ბაზა ქვემოთაა ანგარიშის 100-კაციან ზღვარზე.
- მონაცემთა ნაკრები ლიცენზირებულია CC BY-SA 4.0-ით; ამ ჩანაწერში მოცემულია წყაროს ატრიბუცია. ნედლი რესპონდენტების ჩანაწერები საცავში არ ინახება.

## დასკვნა

გამომცემლის warning-receipt და ability-to-act აგრეგატები დამოუკიდებლად გამეორდა ზუსტად განსაზღვრული მნიშვნელებითა და PROJWT შეწონვით. ეს ამყარებს გლობალური survey finding-ის რიცხვით სანდოობას, მაგრამ არ იძლევა მიზეზობრივ ან საქართველოს ოპერაციული ეფექტიანობის დასკვნას.

## წყაროები

1. Lloyd's Register Foundation. From alert to agency: What turns warnings into action? World Risk Poll 2026, გამოქვეყნდა 2026-10-13. DOI: https://doi.org/10.60743/yx1k-t541
2. Lloyd's Register Foundation. World Risk Poll 2025, Wave 4 public data release. Pinned commit: https://github.com/lrfoundation/world_risk_poll_data/tree/f2b810c3c4333de6347ad2c9eade3c48ae17be4c
3. Lloyd's Register Foundation. WRP 2025 data dictionary. https://github.com/lrfoundation/world_risk_poll_data/blob/f2b810c3c4333de6347ad2c9eade3c48ae17be4c/WRP_2025/WRP_2025_data_dictionary.csv
4. Lloyd's Register Foundation. From alert to agency — reproduction method notes. https://github.com/lrfoundation/world_risk_poll_data/blob/f2b810c3c4333de6347ad2c9eade3c48ae17be4c/reports/WRP_2025/core_from_alert_to_agency/README.md
5. Creative Commons. Attribution-ShareAlike 4.0 International. https://creativecommons.org/licenses/by-sa/4.0/


## დამატებითი გამეორება — WRP 2026 ანგარიშის action-enablers შედეგები (2026-11-28)

**კვლევითი კითხვა:** გაფრთხილების არხების რაოდენობა, household disaster plan და personal agency როგორ არის დაკავშირებული გაფრთხილებულ რესპონდენტთა თვითრეპორტირებულ მოქმედების შესაძლებლობასთან?

**FACT:** Lloyd's Register Foundation-ის From alert to agency ანგარიში გამოქვეყნდა 2026-10-13, მაგრამ ეფუძნება 2025 წლის Wave 4 გამოკითხვას. ოფიციალური public dataset შეიცავს 143,459 რესპონდენტს 140 ქვეყანასა და ტერიტორიაზე; მონაცემთა ნაკრები ხელმისაწვდომია CC BY-SA 4.0 ლიცენზიით.

**REPRODUCED RESULT:** NOEMA-ს ცალკე გამეორების workflow ამოწმებს იმავე pinned Parquet ფაილის Git blob SHA-1-ს, ზომასა და SHA-256-ს და დამოუკიდებლად ითვლის:
- გაფრთხილებულთა შორის მოქმედების შესაძლებლობა არხების რაოდენობით: 1 არხი — 37.5%; 2 — 50.5%; 3 — 64.2%.
- household plan/personal agency ჯგუფები: არცერთი — 26.6%; მხოლოდ გეგმა — 49.5%; მხოლოდ agency — 60.0%; ორივე — 83.0%.
- მოქმედების შესაძლებლობა ქვეყნის შემოსავლის ჯგუფებით: დაბალი — 48.0%; ქვედა-საშუალო — 46.9%; ზედა-საშუალო — 75.5%; მაღალი — 70.9%.

**მნიშვნელოვანი ერთეულის დაზუსტება:** WRP-ის მონაცემთა ლექსიკონი განსაზღვრავს `CountryIncomeLevel`-ს როგორც ქვეყნის შემოსავლის ჯგუფს საველე სამუშაოს დროს (World Bank FY2024-25). ეს არის **ქვეყნის დონის კლასიფიკაცია და არა რესპონდენტის პირადი/ოჯახის შემოსავალი**. შესაბამისად, ზემოთ მოცემული შედარება არ არის ინდივიდუალური შემოსავლის უთანასწორობის შეფასება.

**REPRODUCED DERIVED CONTRASTS:** გაყინული PROJWT-შეწონილი წერტილოვანი შეფასებებიდან სხვაობები არის: 3 და 1 გაფრთხილების არხს შორის — **26.7 პროცენტული პუნქტი**; ორივე household plan + personal agency ჯგუფსა და არცერთის მქონე ჯგუფს შორის — **56.4 პპ**; upper-middle და low country-income ჯგუფებს შორის — **27.5 პპ**; high და lower-middle country-income ჯგუფებს შორის — **24.0 პპ**. ეს სხვაობები არ არის რისკზე/დიზაინზე მორგებული ეფექტები: ამ გამეორებაში არ გამოთვლილა დიზაინზე დაფუძნებული confidence interval-ები ან subgroup-ის ეფექტური ნიმუშის ზომები. ისინი მხოლოდ აღწერითი სიგნალებია და მიზეზობრიობას არ ამტკიცებს.
- საერთო warning receipt — 80.0%; გაფრთხილებულთა შორის ability-to-act — 63.8%.

ეს მნიშვნელობები ემთხვევა LRF-ის publisher reproduction-ის ერთ ათწილადამდე გამოთვლებს; ანგარიშში გამოქვეყნებული მთელი პროცენტები ცალკე ინახება. 2026 წლის ანგარიში 2025 წლის მონაცემების ანგარიშგებაა და არა 2026 წლის საველე კვლევა.

**INFERENCE:** შედეგები აჩვენებს, რომ გაფრთხილების მრავალარხიანობა და საყოფაცხოვრებო მზადყოფნა/agency უფრო მაღალ თვითრეპორტირებულ მოქმედების შესაძლებლობასთან არის დაკავშირებული. ეს ასოციაცია არ ამტკიცებს, რომ არხების დამატება ან გეგმის არსებობა თავისთავად იწვევს მოქმედებას; ჯგუფები შეიძლება განსხვავდებოდეს საფრთხის სიმძიმით, რესურსებით, საცხოვრებელი პირობებითა და სხვა ფაქტორებით.

**მეთოდოლოგია:** PROJWT population-projection weights; warning base — WP24181 არ არის null და რვავე არხის პასუხი ერთობლივად არის ხელმისაწვდომი; warned — რვა არხიდან მინიმუმ ერთზე code 1; action base — მხოლოდ warned respondents, WP24215-ის DK/refused მნიშვნელები შენარჩუნებულია. Plan/agency შედარებაში შედის მხოლოდ ორივე ცვლადზე yes/no პასუხის მქონე გაფრთხილებული რესპონდენტები; “it depends”, DK და refused ამ subgroup-ის კლასიფიკაციიდან გამორიცხულია. Income comparison იყენებს CountryIncomeLevel 1–4-ს; code 9 გამორიცხულია.

**შეზღუდვები:** ეს არის გამომცემლის საჯარო მიკრომონაცემების დამოუკიდებელი არითმეტიკული გამეორება და არა დამოუკიდებელი გამოკითხვა. მონაცემები თვითრეპორტირებულია და რეტროსპექტიული; არ ზომავს გაფრთხილების რეალურ timestamp-ს, მიწოდებას, გაგებას, ფაქტობრივ ევაკუაციას ან თავიდან აცილებულ ზიანს. ამ ციკლში დიზაინზე დაფუძნებული confidence interval-ები არ გამოთვლილა. საქართველოს warning-question base კვლავ 99-ია, ანგარიშის n>=100 ქვეყნის რეიტინგის ზღვარზე ნაკლები; საქართველოსთვის ეროვნული ეფექტიანობის მაჩვენებელი არ გამოგვაქვს.

**ინოვაციური შედეგი:** NOEMA-007-ის პროტოტიპს დაემატა ცალკე, reproducible action-enablers კონტრაქტი, რომელიც warning receipt-ს, channel count-ს, action ability-ს, household plan-ს, personal agency-სა და income group-ს ცალ-ცალკე ინახავს. Raw microdata runner-ზე მუშავდება; საცავში ინახება მხოლოდ აგრეგირებული შედეგები.


## შემდეგი ნაბიჯები

1. იმავე pinned მონაცემთა ნაკრებიდან ცალკე AquaSignal კვლევაში გაიმეოროს WP22443-ის drinking-water harm მაჩვენებელი და გამომცემლის rounding rule.
2. მოიძებნოს უფლებამოსილი ქართული warning-event და after-action აგრეგირებული ჩანაწერები, შესაბამისი მონაცემთა კონტროლერის თანხმობით.
3. წინასწარ განისაზღვროს event-level მნიშვნელი: issued, delivered, received, understood, feasible, actioned და independently verified protective action.
4. მოითხოვოს დამოუკიდებელი სტატისტიკური/DRR რეცენზია; კვლევა published სტატუსში არ გადავიდეს მანამდე.

## შემოწმების სტატუსი

- Dedicated workflow: run 46041436183, job 140649865106 — SUCCESS.
- Source Parquet Git blob SHA-1, byte length და SHA-256 შემოწმებულია.
- Aggregate-only artifact ID 15219814678; ZIP SHA-256 1da128c3b32fcf6898867ac77b7d6197322483836a527bde69c0c8f6dea25e15; JSON SHA-256 4e52e493a213b88346abae58871763842bd075672e5ae9878b21e1bd535fb1c4.
- პირველი PR-ის dedicated data workflow წარმატებული იყო, მაგრამ main Quality CI დრაფტის ფორმატირების მოთხოვნებზე შეჩერდა. ეს ჩანაწერი განახლებულია შაბლონის სავალდებულო ქართული სათაურებით; განახლებული PR-ის exact-head CI და Parquet workflow კვლავ აუცილებელია.
- სტატუსი: preliminary; დამოუკიდებელი გარე რეცენზია დასრულებული არ არის.


## 2026-11-30 — WMO/UNDRR 2026 system-level context (kept separate from WRP microdata)

**FACT (source-reported, not independently reproduced):** The WMO/UNDRR *Global Status of Multi-Hazard Early Warning Systems 2026*, published 11 November 2026, reports that 136 countries had some multi-hazard early-warning capability as of August 2026 (70% of countries; +17 since March 2025). Fewer than half of reporting countries demonstrated capability across all four pillars. The accompanying WMO/UNDRR press release reports that countries with substantial-to-comprehensive capabilities had 6.1 times lower disaster-related mortality and 3.2 times fewer people affected than countries with limited-to-moderate systems. These are reported associations, not causal effects.

The same press release reports that active anticipatory-action frameworks increased from 154 to 262 in 2025, spanning 75 countries; 146 activations in 54 countries directly reached 9.6 million people and were backed by US$119.9 million in pre-arranged financing. These are distinct administrative/action indicators, not household warning-receipt rates.

**Evidence boundary:** The WMO/UNDRR figures are country/system-level and refer to an August 2026 reporting snapshot; the WRP results above are individual respondent-level, survey-weighted estimates from the 2025 Wave 4 survey. They have different units, reference periods, denominators and collection methods. No country-level join, composite readiness score, causal estimate or Georgia operational rating is produced.

**INFERENCE:** The two sources point to complementary but non-interchangeable bottlenecks: system capability across four pillars and the household's ability to act after receiving a warning. A useful evidence product should preserve both layers and their provenance instead of collapsing them into one index.

**HYPOTHESIS:** A privacy-preserving warning-to-action evidence ledger can make the system-level readiness gap and individual-level action-enabler gap visible separately, then connect them only where country, reference period, geography and denominator are compatible.

**UNTESTED IDEA:** Add an inclusive last-mile channel matrix (cell broadcast, SMS, radio, local authorities, disability-accessible formats and community relay) with explicit reach, delivery confirmation, comprehension, protective action and financing fields. Do not treat the existence of a channel as evidence that people received or acted on a warning.

**Sources:** [WMO Global Status of MHEWS 2026](https://public.wmo.int/resources/publication-series/global-status-of-multi-hazard-early-warning-systems/gsmhews-2026) (11 November 2026); [WMO/UNDRR press release](https://public.wmo.int/news/media-centre/early-warning-protection-expands-worldwide) (11 November 2026). The full report link was opened but the PDF/data annex was not extracted in this run.
