# NOEMA-2026-034 — AquaSignal: distinguish perceived risk, experienced harm and measured water safety

- **თარიღი:** 2026-11-29
- **სტატუსი:** draft
- **მიმართულება:** NOEMA DISCOVERY / RESEARCH / INNOVATION
- **Evidence classes:** FACT / SOURCE-REPORTED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## საკვლევი კითხვა

როგორ უნდა გააერთიანოს AquaSignal-მა მოსახლეობის მიერ აღწერილი წყლის შიში და გამოცდილება, ლაბორატორიული გაზომვები და მარეგულირებელი შესაბამისობის მონაცემები ისე, რომ ერთი ტიპის მტკიცებულება მეორის მტკიცებულებად არ გამოცხადდეს?

## ადამიანური სარგებელი

საზოგადოებრივი ჯანმრთელობისა და წყლის მართვის გადაწყვეტილებები უფრო სანდო გახდება, თუ მოქალაქის გამოცდილება ხილული იქნება, მაგრამ ის არ ჩაანაცვლებს ლაბორატორიულ ან მარეგულირებელ მტკიცებულებას. ეს ამცირებს როგორც ცრუ განგაშის, ისე რეალური პრობლემის დამალვის რისკს.

## წყაროებზე დაფუძნებული ფაქტები

1. **FACT — perceived risk.** Miller et al.-ის რეცენზირებული Nature Communications კვლევა იყენებს 2019 წლის World Risk Poll-ს: 148,585 რესპონდენტი 141 ქვეყანაში. ავტორები აცხადებენ, რომ გამოკითხულთა 52.3% ელოდა, რომ მომდევნო ორ წელიწადში სასმელი წყალი სერიოზულ ზიანს მიაყენებდა. ეს არის მოსალოდნელი ზიანის თვითშეფასება და არა წყლის ნიმუშის ქიმიური ან მიკრობიოლოგიური ანალიზი.
2. **FACT — experienced harm.** LRF-ის 2025 World Risk Poll-ის WP22443 კითხვა ეხება ბოლო ორ წელიწადში სასმელი წყლით გამოწვეულ სერიოზულ ზიანს. NOEMA-ს არსებული reproduction იყენებს PROJWT-ს, ინარჩუნებს DK/refused პასუხებს მნიშვნელში და გამომცემლის 13%-იან მაჩვენებელს იღებს კოდების 1 და 3 ცალ-ცალკე დამრგვალებული პროცენტების შეკრებით (7% + 6%). ეს არის რესპონდენტის მიერ აღწერილი გამოცდილება და არა დაბინძურების ლაბორატორიული დადასტურება.
3. **FACT — experiential water insecurity.** Miller et al.-ის 2025 წლის PLOS Water კვლევამ Nepal-ისა და Sierra Leone-ის WASH პროგრამების შეფასებაში შეადარა რესურსზე დაფუძნებული სერვისის მაჩვენებლები და Household Water Insecurity Experiences Scale (HWISE). ავტორები ასკვნიან, რომ გამოცდილებაზე დაფუძნებული ზომები ავსებს წყაროსა და ხელმისაწვდომობის ტრადიციულ მაჩვენებლებს. კვლევაში საჭირო წყლის ხარისხის მონაცემები არ შეგროვებულა, ამიტომ მომსახურების უმაღლესი კლასიფიკაცია იყო მხოლოდ „at-least basic“ და არა „safely managed“. Nepal HWISE ქვეჯგუფში 83-ს ჰქონდა სრული baseline მონაცემი, 75-ს endline score და 71-ს ორივე დროის წერტილის შესადარებელი score; Sierra Leone-ის საბოლოო matched sample იყო 981. Sierra Leone-ის მონაწილეთა მონაცემები საჯაროდ არ ქვეყნდება, რადგან შესაძლოა მონაწილეთა იდენტიფიცირება გახდეს შესაძლებელი; NOEMA მათ არ ითხოვს და არ ინახავს.

## მნიშვნელოვანი არათანაბრობა

2019 წლის 52.3% და 2025 წლის 13% **არ არის ერთი ინდიკატორის დროითი ცვლილება**:
- პირველი ზომავს მოსალოდნელ ზიანს მომავალ ორ წელიწადში;
- მეორე ზომავს წარსულ ორ წელიწადში თვითშეფასებულ გამოცდილ ზიანს;
- კითხვები, კვლევის ტალღები და პასუხის კოდების აგრეგაცია განსხვავებულია.

ამ ორი პროცენტის გამოკლება, შეფარდება ან trend-ად წარმოდგენა მეთოდოლოგიურად დაუშვებელია.

## მეთოდი და გამეორებადობა

ამ გაშვებაში ჩატარდა პირველადი წყაროების, რეცენზირებული სტატიის, WRP-ის codebook-ისა და გამომცემლის reproduction კოდის დოკუმენტური შემოწმება. WRP 2025-ის არსებული გაყინული NOEMA შედეგი არ შეცვლილა და ახალი ნედლი მიკრომონაცემი არ ჩამოტვირთულა.

შეიქმნა მანქანურად წაკითხვადი evidence ontology და claim validator:
- `perceived_risk` → მხოლოდ perceived safety concern;
- `experienced_harm` → მხოლოდ self-reported experienced harm;
- `experiential_water_insecurity` → household access/reliability/adequacy experience;
- `laboratory_measurement` → analyte concentration with matrix, unit, method, sample frame and period;
- `regulatory_compliance` → parameter-specific assessment with standard version and denominator;
- `service_access` → service access/reliability, not water quality.

ვალიდატორი უარყოფს survey-only contamination claims-ს, service-access-only quality claims-ს და ყველა ავტომატურ overall potability verdict-ს. ის არ არის ლაბორატორიული მონაცემის სისწორის შემმოწმებელი ან ოფიციალური სასმელად ვარგისობის გადაწყვეტილება.

## მტკიცებულების კლასიფიკაცია

- **FACT:** ზემოთ მითითებული კვლევების დიზაინი, ნიმუშები და ავტორების მიერ გამოქვეყნებული შედეგები.
- **SOURCE-REPORTED RESULT:** WRP 2025-ის 13%-იანი გამოცემის მაჩვენებელი; NOEMA-ს არსებული გაყინული reproduction ცალკე ინახავს.
- **INFERENCE:** სხვადასხვა evidence class-ის გაერთიანება ერთ რიცხვში ან ერთი წყაროდან potability-ის დასკვნა ქმნის კატეგორიულ შეცდომას.
- **HYPOTHESIS:** typed evidence class და claim gate შეამცირებს AquaSignal-ის ცრუ დადებით და ცრუ უარყოფით ინტერპრეტაციებს.
- **UNTESTED IDEA:** საქართველოში ავტორიზებული, ანონიმიზებული HWISE-4/HWISE მონაცემების შეთავსება ოფიციალურ სერვისისა და ლაბორატორიულ მონაცემებთან.

## შეზღუდვები

- Nature Communications-ის 2019 WRP კვლევა და WRP 2025-ის WP22443 სხვადასხვა კითხვას ზომავს; მათ შორის პირდაპირი ტენდენცია არ არის დადგენილი.
- გლობალური WRP შედეგები საქართველოს მოსახლეობის გავრცელების შეფასებად არ გამოიყენება.
- HWISE-ის ორი WASH case study საქართველოსთვის წარმომადგენლობითი არ არის.
- PLOS-ის Nepal/Sierra Leone კვლევაში საჭირო წყლის ხარისხის მონაცემები არ შეგროვებულა; „at-least basic“ არ უნდა გადაითარგმნოს როგორც „safely managed“ ან სასმელად უსაფრთხო.
- Sierra Leone-ის მონაწილეთა მონაცემები ხელმისაწვდომი არ არის; კონფიდენციალურობის პოლიტიკის გამო მათზე წვდომა არ არის მოთხოვნილი.
- ამ გაშვებაში ახალი survey ან laboratory experiment არ ჩატარებულა.
- საბოლოო overall potability verdict საჭიროებს უფლებამოსილი ორგანოს შეფასებას და შესაბამისი პარამეტრების სრულ კომპლექტს.

## შემოწმების სტატუსი

- [x] პირველადი წყაროების და publisher codebook/reproduction კოდის დოკუმენტური შემოწმება
- [x] რეცენზირებული Nature Communications და PLOS Water კვლევების გადამოწმება
- [x] სხვადასხვა survey construct-ის დროითი შედარების აკრძალვის დაფიქსირება
- [x] ontology schema და claim-scope unit tests დამატებულია
- [ ] დამოუკიდებელი წყლის ხარისხის ექსპერტის რეცენზია
- [ ] საქართველოსთვის ავტორიზებული და ანონიმიზებული experiential-water მონაცემების მოპოვება

## წყაროები

1. Miller, J. D., Staddon, C., Salzberg, A., Lucks, J. B., Bruine de Bruin, W., & Young, S. L. (2024). *Self-reported anticipated harm from drinking water across 141 countries*. Nature Communications, 15. https://doi.org/10.1038/s41467-024-51528-x
2. Miller, J. D., Vonk, J., Brogan, J., Barstow, C., Miller, S. M., Staddon, C., et al. (2025). *The utility of experiential water insecurity measures for monitoring and evaluating WASH programs: Case studies from Nepal and Sierra Leone*. PLOS Water, 4(7), e0000395. https://doi.org/10.1371/journal.pwat.0000395
3. Lloyd's Register Foundation. (2026). *World Risk Poll 2025 data and reproduction materials*. https://github.com/lrfoundation/world_risk_poll_data/tree/main/WRP_2025
4. Lloyd's Register Foundation. (2026). *The Quiet Hazards: Everyday Harm*. World Risk Poll 2026 report. https://github.com/lrfoundation/world_risk_poll_data/tree/main/reports/WRP_2025/core_the_quiet_hazards

## შემდეგი ნაბიჯები

1. Obtain authorised Georgian household-experience aggregates or design an ethically reviewed local survey; do not infer them from global WRP.
2. Keep laboratory and regulatory observations separate, with explicit matrix, method, sampling frame, denominator and standard version.
3. Have an independent water-quality and survey-methodology reviewer assess the ontology before any publication status change.
