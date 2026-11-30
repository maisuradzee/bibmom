# NOEMA — კვლევითი და სარედაქციო სტანდარტი

## მიზანი

NOEMA-ს მიზანია შეინახოს არა მხოლოდ საინტერესო პასუხები, არამედ მტკიცებულებების წარმომავლობა, გამოყენებული მეთოდი, გაურკვევლობა და ის პირობებიც, რომლებშიც შედეგი შეიძლება მცდარი აღმოჩნდეს.

## 1. მტკიცებების კლასიფიკაცია

ყოველ კვლევაში მტკიცებები უნდა დაიყოს შემდეგ კატეგორიებად:

- **FACT — დადასტურებული ფაქტი:** პირდაპირ მხარდაჭერილია მითითებული პირველადი წყაროთი, მონაცემით ან დოკუმენტით.
- **REPRODUCED RESULT — ხელახლა მიღებული შედეგი:** გამოთვლილია კონკრეტული მონაცემთა snapshot-იდან და შენახული კოდით; მითითებულია მონაცემთა ვერსია და hash.
- **INFERENCE — დასკვნა:** ლოგიკურად გამომდინარეობს ფაქტებისა და შედეგებისგან, მაგრამ თავად პირდაპირი დაკვირვება არ არის.
- **HYPOTHESIS — ჰიპოთეზა:** შემოწმებადი მოსაზრება, რომელიც შეიძლება უარყოფილი ან შესწორებული იყოს.
- **UNTESTED IDEA — შეუმოწმებელი იდეა:** შესაძლო მიმართულება, რომელსაც ჯერ მტკიცებულება არ ამყარებს.

არ შეიძლება ჰიპოთეზის ან დასკვნის ფაქტად წარმოდგენა.

## 2. წყაროების პრიორიტეტი

1. პირველადი სამეცნიერო სტატია, ოფიციალური მონაცემთა ბაზა, პირველწყარო დოკუმენტი ან ავტორის მიერ გამოქვეყნებული მონაცემი.
2. რეცენზირებული დამოუკიდებელი კვლევა და მეთოდოლოგიური კრიტიკა.
3. უნივერსიტეტის, მუზეუმის, სამეცნიერო ინსტიტუტის ან სახელმწიფო უწყების ოფიციალური მასალა.
4. მაღალი სანდოობის სამეცნიერო/ტექნიკური მიმოხილვა.
5. მეორადი მედია და სხვა არასამეცნიერო წყარო — მხოლოდ კონტექსტისთვის; არა როგორც ერთადერთი საფუძველი მნიშვნელოვანი მტკიცებისთვის.

წყაროს სრული ციტირება, ავტორი/ორგანიზაცია, გამოცემის თარიღი, ვერსია საჭიროების შემთხვევაში, DOI/URL და წვდომის თარიღი უნდა ჩაიწეროს. თუ გამოცემის თარიღი წყაროში მითითებული არ არის, ეს პირდაპირ აღინიშნოს და არ გამოიგონოთ. თუ წყაროები ერთმანეთს ეწინააღმდეგება, ეს განსხვავება ანგარიშში უნდა გამოჩნდეს.

## 3. მონაცემთა წარმომავლობა და გამეორებადობა

თითოეული რაოდენობრივი კვლევა ინახავს:

- მონაცემთა წყაროს და ზუსტ ვერსიას/commit-ს;
- გამოყენებული ფაილების SHA-256 ან Git blob hash-ს;
- მონაცემის ლიცენზიას და შეზღუდვებს;
- დამუშავების წესებს;
- სკრიპტს, პარამეტრებსა და შემთხვევითი seed-ს;
- შედეგების JSON/CSV snapshot-ს;
- დამოუკიდებელი გამეორების სტატუსს.

თუ მონაცემის ნაწილი ხელმისაწვდომი არ არის ან ლიცენზია გამოყენებას ზღუდავს, ეს პირდაპირ უნდა ითქვას. დაუშვებელია დაკარგული ან მიუწვდომელი მონაცემის გამოგონება.

## 4. ექსპერიმენტის მინიმალური წესები

- კვლევის კითხვა და წარმატების კრიტერიუმი განისაზღვროს მონაცემების ნახვამდე, სადაც ეს შესაძლებელია.
- სასწავლო, საკალიბრაციო და სატესტო მონაცემები მკაფიოდ გაიმიჯნოს.
- ჯგუფური მონაცემებისთვის გამოიყენოს ჯგუფის მიხედვით გამიჯვნა, რათა ერთი და იმავე ობიექტის/საიტის ფრაგმენტები ორივე მხარეს არ მოხვდეს.
- შეფასდეს მარტივი baseline; კომპლექსურმა მოდელმა უნდა აჯობოს მას.
- ჩაიწეროს ყველა გამორიცხვა და უცნობი მნიშვნელობა.
- უარყოფითი შედეგიც ჩაითვალოს კვლევის შედეგებად.
- ერთი პოსტ-ჰოკ ზღურბლის/მოდელის შერჩევა არ ჩაითვალოს დამოუკიდებელ პროგნოზულ მტკიცებულებად.

## 5. AI-ის გამოყენების საზღვრები

AI-ს შეუძლია:
- მონაცემების ფორმატის შემოწმება;
- ლექსიკონთან კოდების შედარება;
- განმეორებადი გამოთვლები;
- შესაძლო შეცდომების/გაურკვევლობების მონიშვნა;
- მკაფიოდ განსაზღვრული კლასიფიკაციის ამოცანის შესრულება.

AI-მ არ უნდა:
- მიაწეროს არქეოლოგიურ ნიშანს მნიშვნელობა მტკიცებულების გარეშე;
- საკუთარი გენერირებული პასუხი ჩათვალოს ეტალონურ ეტიკეტად;
- ჩუმად წაშალოს უცნობი სიმბოლო ან მონაცემი;
- წარმოადგინოს მოდელის თავდაჯერებულობა ისტორიული სიზუსტის გარანტიად.

თუ გამოსახულების გამოყენების უფლება, მონაცემის საკმარისი რაოდენობა ან ადამიანის ეტალონური შეფასება არ არსებობს, ვიზუალური მოდელის შედეგი არ უნდა გამოცხადდეს.

## 6. კვლევის სტატუსები

- `draft` — სამუშაო ვერსია; საიტის საჯარო არქივში არ ჩანს.
- `review` — წყაროები და მეთოდი შემოწმებულია, მაგრამ სარედაქციო/დამოუკიდებელი განხილვა ან სხვა მოთხოვნა დარჩენილია; საჯარო გამოქვეყნება ჯერ არ შეიძლება.
- `preliminary` — წინასწარი, საჯარო კვლევითი ანგარიში `research/preprints/`-ში. გვერდზე სავალდებულოა ხილული გაფრთხილება, რომ შედეგი ჯერ არ არის დამოუკიდებლად რეცენზირებული და ყველა შეზღუდვა/დაუსრულებელი შემოწმება უნდა ჩანდეს.
- `published` — გავლილია ყველა გამოქვეყნების კრიტერიუმი, კვლევის ფაილი დევს `research/published/`-ში, ხოლო ინდექსში სწორადაა დამატებული.

მხოლოდ GitHub-ში საჯაროდ არსებული დრაფტი ვებსაიტზე გამოქვეყნებულ კვლევად არ ითვლება.

## 7. გამოქვეყნების საკონტროლო სია

კვლევა შეიძლება გადავიდეს `preliminary` სტატუსში მხოლოდ თუ საკვლევი კითხვა, ძირითადი წყაროები და მეთოდი აღწერილია; მონაცემები და შედეგები არ არის გამოგონილი; შეზღუდვები/გაურკვევლობა თვალსაჩინოა; კონფიდენციალური ან შეუმოწმებელი პირადი მონაცემები არ ქვეყნდება; და CI-ის build/ვალიდაცია წარმატებით სრულდება. `preliminary` არ ნიშნავს peer-reviewed ან საბოლოო შედეგს.

კვლევა შეიძლება გადავიდეს `published` სტატუსში მხოლოდ თუ:

- [ ] საკვლევი კითხვა და მეთოდი აღწერილია;
- [ ] მნიშვნელოვანი მტკიცებები წყაროებითაა მხარდაჭერილი;
- [ ] ფაქტები, დასკვნები, ჰიპოთეზები და შეუმოწმებელი იდეები გამიჯნულია;
- [ ] მონაცემთა ვერსია და წყაროები აღრიცხულია;
- [ ] გამოთვლადი შედეგი ხელახლა მიიღება შენახული კოდით;
- [ ] მინიმუმ ერთი დამოუკიდებელი ან ალტერნატიული შემოწმება შესრულებულია;
- [ ] შეზღუდვები, გაურკვევლობა, ეთიკა და უსაფრთხოება აღწერილია;
- [ ] ლიცენზია და ვიზუალების გამოყენების უფლება შემოწმებულია;
- [ ] CI წარმატებით დასრულდა;
- [ ] შესაბამისი პასუხისმგებელი რეცენზია/სარედაქციო განხილვა დასრულდა.

`preliminary` ჩანაწერი ინახება `research/preprints/`-ში და შეიძლება შევიდეს საჯარო კატალოგში მკაფიო სტატუსით. `draft` და `review` ჩანაწერები არ შედის Pages არტეფაქტში. `published` ჩანაწერი ინახება `research/published/`-ში.

## 8. შეცდომის გასწორება

თუ ახალი მტკიცებულება ძველ დასკვნას ასუსტებს ან უარყოფს:

1. თავდაპირველი ფაილი არ უნდა წაიშალოს ჩუმად;
2. განახლებული ვერსია უნდა მიუთითებდეს, რა შეიცვალა და რატომ;
3. README ან კვლევის ინდექსი უნდა ასახავდეს მიმდინარე სტატუსს;
4. ძველი შედეგის შეცდომა მკაფიოდ უნდა იყოს აღწერილი;
5. ისტორია Git commit-ებში უნდა დარჩეს.

## 9. მიმდინარე პროექტის გადაწყვეტილება

NOEMA-ს პირველი კვლევები ინახება `research/drafts/`-ში. საჯარო GitHub საცავი და GitHub Pages სხვადასხვა ზედაპირია: Pages build იღებს მხოლოდ მთავარ სტატიკურ ფაილებს, `data/research.json`-ს და `research/published/`-ს. დრაფტები საიტის არტეფაქტში არ უნდა მოხვდეს.

## 10. საჯარო წყაროს URL-ების უსაფრთხოება

საჯარო კვლევით ჩანაწერში ჩაწერილი URL შეიძლება GitHub branch-სა და PR-ში საჯაროდ გამოჩნდეს. ამიტომ წყაროს URL-ის მიღებამდე:

- მოითხოვე აბსოლუტური HTTPS URL და ვალიდური hostname/port;
- უარყავი user-info credentials (`user:password@host`);
- უარყავი credential-ის მსგავსი query ან fragment პარამეტრის სახელები (მაგ. token, api_key, secret, password, signature), მათ შორის bounded percent-decoding-ის შემდეგ;
- შეზღუდე URL-ის სიგრძე და query/fragment field-ების რაოდენობა;
- არასოდეს ჩაწერო URL-ში access token, signed URL secret, API key ან სხვა bearer credential.

ეს შემოწმება არის საჯარო metadata-ის ჰიგიენა და არა წყაროს ავთენტიფიკაცია, ხელმოწერის შემოწმება ან SSRF-ისგან დაცვა. URL-ის ვალიდაცია თავისთავად არ ნიშნავს, რომ მისამართი უნდა ჩაიტვირთოს. URL-ების ჩამოტვირთვა/მიღება უნდა იყოს ცალკე, მკაფიოდ ნებადართული და აუდიტირებადი პროცესი; ბინარული ან ავტორიზებული მონაცემი უნდა დარჩეს კერძო არხში, თუ საჯარო ხელახალი გამოყენების უფლება დადასტურებული არ არის.


## 11. მტკიცებულების ეტიკეტების ერთიანი ლექსიკონი

ყველა კვლევით ჩანაწერსა და კატალოგში მნიშვნელოვანი მტკიცებები უნდა გაიმიჯნოს შემდეგი ეტიკეტებით:

- **FACT** — მტკიცება, რომელიც პირდაპირ მხარდაჭერილია იდენტიფიცირებადი პირველადი წყაროთი, ოფიციალური მონაცემით ან რეცენზირებული ნაშრომით. მიუთითეთ წყაროს ვერსია/თარიღი, ფარგლები და შეზღუდვა. პრესრელიზი ან მეორადი მიმოხილვა არ აქცევს მის ყველა ინტერპრეტაციას ფაქტად.
- **REPRODUCED RESULT** — შედეგი, რომელიც ხელახლა იქნა მიღებული აღწერილი კოდითა და გაყინული შეყვანით. აუცილებელია კოდის commit, ბრძანება, runtime/არქიტექტურა, input/output digest, repetitions და tolerance. თუ სხვა გუნდი/მოწყობილობა დამოუკიდებლად არ იმეორებს, არ გამოიყენოთ ტერმინი independent replication.
- **INFERENCE** — ლოგიკური ინტერპრეტაცია FACT-ებიდან ან REPRODUCED RESULT-ებიდან. ჩამოთვალეთ დაშვებები, გაურკვევლობა და მინიმუმ ერთი კონკურენტი ახსნა.
- **HYPOTHESIS** — შემოწმებადი და უარყოფადი მტკიცება, რომლისთვისაც საჭირო ტესტი ჯერ არ დასრულებულა.
- **UNTESTED IDEA** — შესაძლო გადაწყვეტა ან ექსპერიმენტი, რომლის განხორციელებადობა/ეფექტი ჯერ არ შემოწმებულა.

წესები:
1. ერთი წინადადება ერთ ძირითად მტკიცებას უნდა შეიცავდეს; შერეული ფაქტი/ვარაუდი დაყავით ცალკე წინადადებებად.
2. REPRODUCED RESULT არ მიენიჭოს მხოლოდ იმიტომ, რომ workflow წარმატებით დასრულდა. უნდა არსებობდეს გაყინული input/result, მეთოდი და ხელახლა გაშვებადი reproduction.
3. CPU/wall concurrency არ არის wall-time speedup; correlation არ არის causation; planned sample count არ არის collected sample count; historical aggregate არ არის current population exposure.
4. უცნობი მნიშვნელი, თარიღი, ერთეული, detection limit ან reuse right მკაფიოდ აღინიშნოს როგორც უცნობი.
5. preliminary მოითხოვს აღწერილ მეთოდს, წყაროებსა და შეზღუდვებს. published მოითხოვს დამოუკიდებელ რეცენზიას/სარედაქციო განხილვასა და publication checklist-ის ყველა პუნქტს.


## Open survey data, derived aggregates and small-cell controls

- Record the exact source repository, dataset wave/version, file path, Git blob SHA-1 or SHA-256, byte count, publication date, licence and required attribution before using an external dataset.
- Do not copy raw respondent-level microdata into the public repository unless the licence, privacy basis and publication boundary have been explicitly reviewed. Prefer aggregate-only outputs and preserve share-alike/attribution obligations where the source licence requires them.
- Preserve the publisher's question universe, skip logic, weights, missing-value treatment and denominator. A planned, non-asked or DK/refused response must not silently become a measured zero.
- For public country-level survey tables, record the unweighted base and suppress low-base estimates. A minimum base is a disclosure/precision guard, not proof of statistical reliability; do not imply confidence intervals when they were not computed.
- Self-reported harm is not a laboratory measurement, regulatory compliance result, clinical diagnosis or operational hazard signal. Keep these evidence types separate in schemas, reports and user-facing claims.


## Warning reach, mobility context and denominator integrity

For early-warning research, preserve the full evidence chain as distinct stages:

1. authority issues a warning;
2. a channel transmits it;
3. an endpoint reports delivery;
4. a person confirms receipt;
5. the person understands the message;
6. the recommended protective action is feasible;
7. the person reports taking action;
8. an action or protective outcome is independently verified.

Endpoint delivery is not human receipt. Human receipt is not comprehension. Comprehension is not action feasibility, and reported action is not independently verified protection. Never collapse these stages into one "coverage" or "effectiveness" score.

Keep numerator, denominator, unit, period, area and denominator basis explicit for every metric. Do not pool cells that differ by channel, language, format, area-time presence context, measurement period, unit or denominator basis. Unknown and not-assessed values remain explicit; do not impute them as zero or as resident population.

When mobility matters, use only coarse, source-attributed area-time presence contexts (for example usual resident presence, temporary presence, transit/service hub, work/school, not assessed). These are aggregate settings, not person-level mobility, disability, migration, health or legal status. Do not collect exact GPS, device IDs, raw device logs, movement histories or raw message content for this purpose.

Observed aggregates require a named source reference, data-controller approval, independent privacy review, a documented denominator and period, and review of repeated-release/auxiliary-data disclosure risk. Small-cell suppression is a control, not a legal safe harbor. A minimum cell-size threshold does not by itself guarantee anonymity. Synthetic fixtures must remain labelled synthetic and must never be presented as observed population or event data.

Country-level MHEWS capability counts, app downloads, device-delivery logs and national policy existence are not population-level warning reach or warning-to-action outcomes. State the analysis unit and evidence class explicitly; causal claims require a separate identification strategy and suitable data.


## 11. Portal metadata versus document payload

A portal record, a procedure-status row, a publication timestamp and the underlying report bytes are distinct evidence objects.

- Record the **procedure start/status date**, **portal publication timestamp**, **document issue date** and **accessed-at date** in separate fields. Never promote one date into another because it is the only date visible.
- Use an explicit retrieval state such as `metadata_only` when the portal record is inspected but the document payload is not obtained. A metadata-only read-back does not mean the report was retrieved, reviewed, hashed or accepted.
- Blank attachment/document cells in a text-rendered portal view are observations about that view only. They do not prove that a document is absent or unavailable through interactive, authenticated or alternate routes.
- Compute SHA-256 only from the exact bytes actually retrieved. Do not create placeholder hashes or infer a file's contents from a title, notice or related-document row.
- Keep procedure events separate. A same-date related-document entry is not proof of causation unless the document text or an authoritative decision establishes the link.
- Missing public evidence does not prove non-submission, legal breach, server outage or non-compliance. Record the exact missing item and keep the claim unverified.
- For accessibility studies, keep area-time presence context separate from message channel and format. Do not encode or infer a person's mobility, disability or migration status from a presence-context category.

## 12. Dynamic GitHub read-back snapshots

- Every PR or branch-divergence snapshot must pin the exact Main SHA, PR head SHA, PR base SHA, compare result, retrieval date, commit/file/review counts, and the observed mergeability value.
- Treat `mergeable=null` as **not computed**, not as false or true. Do not infer mergeability from a successful compare request.
- A compare count is valid only for the exact Main/head pair recorded. Once Main advances, the previous ahead/behind numbers become historical; do not present them as current.
- Record branch protection and repository rulesets separately from PR mergeability. A branch marked `protected=false` and an empty rulesets list must not be described as protected.
- These snapshots are metadata evidence only. They do not validate backup integrity, signatures, restore safety, anti-rollback behavior, or private-data custody.


## 13. Full research-catalogue schema enforcement

- Every public update to `data/research.json` must pass `scripts/validate_research.py`, which validates the complete catalogue against `data/research.schema.json` using Draft 2020-12 JSON Schema and format checks.
- Source annotations use the schema field `publication_note`; do not introduce unrecognised aliases such as `note`, `publisher` or other ad-hoc source keys. Preserve source organisations in the `authors` array when the contract requires it.
- Catalogue records, source metadata and public file paths must all validate before a research PR is mergeable. A successful manual required-field scan is not a substitute for full schema validation.
- The portfolio file `data/research-portfolio.json` must also validate against its closed schema and retain 3–5 active streams with the required question, human-benefit, hypothesis, methodology, source, data, risk, blocker, next-step and success fields.
- Preliminary status is not upgraded to Published by schema validation or CI; independent review remains a separate requirement.
