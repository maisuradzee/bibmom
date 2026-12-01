# NOEMA — Render-ზე backend-ის განთავსება

## მიმდინარე მდგომარეობა

ეს ინსტრუქცია აღწერს Render-ისთვის მომზადებულ კონფიგურაციას PR #597-ის branch-ში. Backend ჯერ production-ში არ არის გაშვებული.

Render Blueprint: `NOEMA backend` (`exs-dc77j5e8bjmc73fb05o0`).

პირველი Blueprint planning შეჩერდა Render-ის ანგარიშზე გადახდის მეთოდის არქონის გამო (`need_payment_info`). ეს არ ქმნის სერვისს ან დისკს. Render Dashboard-ში billing-ის დაყენების შემდეგ საჭიროა Blueprint-ის ხელახლა დაგეგმვა და შემოთავაზებული რესურსების შემოწმება.

## არქიტექტურა

ერთი Render Web Service / ერთი კონტეინერი:

- NOEMA worker — უწყვეტი დავალებების დამუშავება და თვითშემოწმება.
- NOEMA API — მხოლოდ loopback მისამართზე `127.0.0.1:8766`.
- Caddy — Render-ის შიდა service port-ზე იღებს მოთხოვნებს და მხოლოდ `/api/*` გზას გადასცემს API-ს.
- Render TLS — საჯარო HTTPS სრულდება Render-ის edge-ზე.
- Persistent Disk — 10 GB, mount path `/var/lib/noema`; აქ ინახება SQLite queue, ფაილები, ანგარიშები და Caddy-ის ადგილობრივი მდგომარეობა.

Worker და API ერთსა და იმავე SQLite ფაილსა და intake დირექტორიას იყენებენ. ამიტომ ისინი ერთ კონტეინერში/ჰოსტზეა მოთავსებული და სხვადასხვა დამოუკიდებელ დისკზე არ იყოფა.

## აუცილებელი Render პარამეტრები

`render.yaml` განსაზღვრავს:

- Region: Frankfurt.
- Plan: Starter (Persistent Disk-ისთვის ფასიანი სერვისია საჭირო).
- Disk: 10 GB.
- Health check: `/healthz`.
- Auto deploy: გამორთული.
- DB: `/var/lib/noema/noema-jobs.sqlite3`.
- Intake: `/var/lib/noema/intake`.

რესურსების ფასები Render-ის ანგარიშის/მიმდინარე ტარიფის მიხედვით უნდა გადამოწმდეს Dashboard-ში; ამ კონფიგურაციით თანხა ავტომატურად არ ჩამოგეჭრებათ, სანამ Blueprint-ის ცვლილებებს არ დაამტკიცებთ.

## Environment variables

Render Service-ის Environment გვერდზე მფლობელმა თავად უნდა შეავსოს:

- `NOEMA_UPLOAD_TOKEN` — შემთხვევითი მინიმუმ 32 სიმბოლო; სასურველია `openssl rand -hex 32`-ით გენერირებული.
- `NOEMA_CORS_ORIGINS` — ზუსტად საიტის HTTPS origin, მაგალითად `https://your-site.netlify.app` (ბოლო slash-ისა და path-ის გარეშე).
- `OPENAI_API_KEY` — OpenAI API key, მხოლოდ backend-ში.

კონფიგურაციაში ნაგულისხმევადაა `OPENAI_MODEL=gpt-6.2-sol`, `OPENAI_TIMEOUT_SECONDS=45` და ატვირთვის მაქსიმუმი 50 MiB.

საიდუმლო მნიშვნელობები არ უნდა მოხვდეს GitHub-ში, HTML-ში, Netlify-ის საჯარო frontend-ში ან PR კომენტარებში. NOEMA_UPLOAD_TOKEN ამ გამოშვებაში მფლობელის პირადი bearer credential-ია და არ უნდა გადაეცეს საიტის სტუმრებს.

## შემოწმება გაშვებამდე და შემდეგ

CI უნდა:
1. გაუშვას Python deployment asset tests;
2. ააგოს Docker image;
3. გაუშვას worker, API და Caddy;
4. შეამოწმოს `/healthz`;
5. გადაამოწმოს, რომ API ავტორიზაციის გარეშე აბრუნებს 401-ს;
6. გადაამოწმოს, რომ შიდა `/health` საჯაროდ 404-ია.

Production smoke test-ის შემდეგ საჭიროა საიტიდან ქართული ჩატის შეტყობინება და ფაილის სატესტო ატვირთვა/ანგარიშის შემოწმება.

## უსაფრთხოების ფარგლები

- ამ release-ში ჩატი owner-only რჩება.
- Public multi-user chat-ისთვის ჯერ საჭიროა ცალკე მომხმარებლის ავტორიზაცია, სესიები, თითო მომხმარებლის ლიმიტები და abuse protection.
- საიტის frontend-ში bearer token ფიქსირებულად არ ჩაიწეროს.
- Render Blueprint-ის შექმნა/დაგეგმვა რესურსებს არ ამოქმედებს. რესურსების შექმნას სჭირდება ცალკე განხილვა და explicit approval.
- PR #597 ჯერ Draft-ია; production deploy-მდე საჭიროა PR review, CI წარმატება და merge.
