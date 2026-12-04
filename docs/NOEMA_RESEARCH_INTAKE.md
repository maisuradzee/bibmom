# NOEMA — ახალი კვლევის დამატება

1. გახსენი [ახალი NOEMA კვლევა](https://github.com/maisuradzee/bibmom/issues/new?template=noema-research.yml).
2. შეავსე სავალდებულო ველები: **Research topic**, **Main research question**, **Desired direction**.
3. სურვილისამებრ მიუთითე დროითი/გეოგრაფიული ფარგლები, სასურველი შედეგი, წყაროები და შეზღუდვები.
4. დააჭირე **Submit new issue**. GitHub Actions ავტომატურად დაიწყებს საწყისი კვლევითი დოსიეს შექმნას.

## ერთჯერადი კონფიგურაცია

საჭიროა GitHub Actions repository secret სახელით \`OPENAI_API_KEY\`.

გზა: **Settings → Secrets and variables → Actions → New repository secret**. მნიშვნელობად შეიყვანე შენი OpenAI API key. გასაღები არასოდეს ჩაწერო Issue-ში ან კოდში.

სურვილისამებრ, repository variable \`NOEMA_OPENAI_MODEL\`-ით შეიძლება მოდელის შეცვლა. თუ ცვლადი არ არსებობს, გამოიყენება workflow-ის ნაგულისხმევი მოდელი.

თუ გასაღები ჯერ არ არის დამატებული, workflow Issue-ზე გამოაჩენს ინსტრუქციას. კონფიგურაციის შემდეგ იმავე Issue-ში დაწერე ზუსტად \`/noema-run\`.

## რა იქმნება ავტომატურად

- AI-ით მომზადებული საწყისი კვლევითი დოსიე \`research/intake/\` საქაღალდეში.
- ხელმისაწვდომი წყაროების ბმულებისა და ციტირების რეესტრი.
- ცალკე Draft Pull Request განხილვისა და შესწორებისთვის.
- კომენტარი თავდაპირველ Issue-ში კვლევის შედეგის ბმულით ან შეფერხების მიზეზით.

## ხარისხისა და გამოქვეყნების საზღვრები

- კვლევა მიჰყვება \`docs/RESEARCH_STANDARD.md\`-ს.
- მტკიცებები განასხვავებს FACT, REPRODUCED RESULT, INFERENCE, HYPOTHESIS და UNTESTED IDEA კატეგორიებს.
- ვებ-ძიება და AI-ის ანგარიში თავისთავად არ არის ექსპერიმენტის გამეორება ან დამოუკიდებელი რეცენზია.
- დოსიე რჩება \`research/intake/\`-ში და PR — Draft მდგომარეობაში.
- \`data/research.json\`, არსებული კვლევის სტატუსები და საჯარო საიტი ავტომატურად არ იცვლება.
- საჯარო კატალოგში დამატება ან preliminary/published სტატუსზე გადასვლა მოითხოვს ადამიანურ განხილვას და არსებულ ვალიდაციას.

15-წუთიანი \`noema-automation.yml\` მონიტორინგის workflow დამოუკიდებლად რჩება.
