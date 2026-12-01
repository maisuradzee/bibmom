# NOEMA backend deployment — ოპერაციული ინსტრუქცია

## მდგომარეობა

ეს არის backend-ის განთავსების პროცედურა PR #597-ის კოდისთვის. PR ჯერ Draft-ია. Production სერვერზე კოდის გადატანა დაიწყეთ მხოლოდ მას შემდეგ, რაც მფლობელი შეამოწმებს და დაამტკიცებს PR-ს, PR გაერთიანდება და განთავსდება ზუსტად შემოწმებული Main commit.

ეს ინსტრუქცია არ ნიშნავს, რომ სერვერი უკვე განთავსებულია. საჭიროა Linux ჰოსტი, DNS/API დომენი, HTTPS reverse proxy და სერვერზე კონფიგურირებული საიდუმლო გასაღებები.

## არქიტექტურა

- NOEMA worker: systemd ერთეული noema.service.
- ავტორიზებული API: systemd ერთეული noema-upload-api.service; მხოლოდ 127.0.0.1:8766-ზე უსმენს.
- Worker და API იყენებენ ერთ SQLite ბაზას: /var/lib/noema/noema-jobs.sqlite3.
- პირადი ფაილები და ანგარიშები ინახება: /var/lib/noema/intake.
- Caddy იღებს HTTPS მოთხოვნებს და მხოლოდ /api/* გზას გადაამისამართებს loopback API-ზე.
- OpenAI გასაღები ინახება მხოლოდ /etc/noema/noema-upload.env ფაილში.

## 1. ჰოსტის მომზადება

საჭიროა Linux სისტემა systemd-ით, Python 3.10 ან უფრო ახალი, Python venv მოდული, Git, curl და Caddy. NOEMA API/worker-ის ძირითადი მოდულები Python Standard Library-ს იყენებს; ვებსაიტის build-ისა და კვლევითი ანალიზის პაკეტები backend runtime-ს არ სჭირდება.

განთავსების დირექტორია უნდა შეიცავდეს PR-ის დამტკიცებულ კოდს. ქვემოთ მოყვანილი ბრძანებები მაგალითია იმ ჰოსტისთვის, სადაც საცავი უკვე განთავსებულია /opt/noema-ში:

    sudo useradd --system --home /opt/noema --shell /usr/sbin/nologin noema
    sudo install -d -o root -g noema -m 0750 /opt/noema
    sudo install -d -o root -g root -m 0750 /etc/noema
    sudo install -d -o noema -g noema -m 0750 /var/lib/noema
    sudo python3 -m venv /opt/noema/.venv

თუ noema მომხმარებელი უკვე არსებობს, useradd ბრძანება აღარ გაუშვათ. კოდი უნდა იყოს noema მომხმარებლისთვის წაკითხვადი, ხოლო მხოლოდ /var/lib/noema უნდა იყოს მისთვის ჩაწერადი.

## 2. სერვერის საიდუმლო კონფიგურაცია

    sudo install -o root -g root -m 0600 /opt/noema/deploy/noema-upload.env.example /etc/noema/noema-upload.env
    sudoedit /etc/noema/noema-upload.env

შეცვალეთ ყველა placeholder:

- NOEMA_UPLOAD_TOKEN — გენერაცია: openssl rand -hex 32.
- NOEMA_CORS_ORIGINS — NOEMA frontend-ის ზუსტი HTTPS origin, მაგალითად https://your-site.netlify.app. მიუთითეთ მხოლოდ origin და არა გვერდის გზა.
- OPENAI_API_KEY — შექმენით OpenAI პროექტის API key და ჩაწერეთ მხოლოდ ამ სერვერის ფაილში.
- OPENAI_MODEL — ნაგულისხმევად gpt-6.2-sol.
- OPENAI_TIMEOUT_SECONDS — ნაგულისხმევად 45.

ფაილის უფლებები უნდა დარჩეს root:root და 0600. გასაღებები არ ჩაწეროთ GitHub-ში, HTML-ში, Netlify frontend-ის გარემოს ცვლადებში ან საჯარო ჩატში. NOEMA_UPLOAD_TOKEN ერთმომხმარებლიანი მფლობელის bearer გასაღებია; მისი გადაცემა საიტის სტუმრებისთვის დაუშვებელია.

## 3. systemd სერვისების დაყენება

    sudo install -o root -g root -m 0644 /opt/noema/deploy/systemd/noema.service /etc/systemd/system/noema.service
    sudo install -o root -g root -m 0644 /opt/noema/deploy/systemd/noema-upload-api.service /etc/systemd/system/noema-upload-api.service
    sudo systemctl daemon-reload
    sudo systemctl enable --now noema.service
    sudo systemctl enable --now noema-upload-api.service

შემოწმება:

    sudo systemctl --no-pager --full status noema.service
    sudo systemctl --no-pager --full status noema-upload-api.service
    sudo journalctl -u noema.service -n 100 --no-pager
    sudo journalctl -u noema-upload-api.service -n 100 --no-pager

ჟურნალში არ უნდა ჩანდეს Authorization header, API key, bearer token ან შეტყობინების ტექსტი. გაუმართაობისას არ გამოაქვეყნოთ სრული environment file.

## 4. HTTPS reverse proxy

დააყენეთ Caddy და გადაიტანეთ deploy/Caddyfile.example-ის შიგთავსი Caddy-ის კონფიგურაციაში. შეცვალეთ NOEMA_API_DOMAIN რეალური API hostname-ით, მაგალითად api.example.com.

DNS A/AAAA ჩანაწერი უნდა მიუთითებდეს ამ სერვერზე; firewall-მა უნდა დაუშვას inbound TCP 80 და 443. შეამოწმეთ და გადატვირთეთ Caddy:

    sudo caddy validate --config /etc/caddy/Caddyfile
    sudo systemctl reload caddy

Caddy-ის მაგალითი მხოლოდ /api/* გზას გადასცემს API-ს. /health საჯაროდ 404-ს აბრუნებს; შიდა health შემოწმება loopback-ზე რჩება.

## 5. backend-ის smoke test

საცავის დირექტორიიდან გაუშვით:

    sudo python3 deploy/verify-noema-backend.py

შემოწმება ადასტურებს, რომ:
- environment ფაილი არსებობს, root-ს ეკუთვნის და აქვს 0600 ან 0400 უფლება;
- bearer token, OpenAI API key და ზუსტი HTTPS CORS origin შევსებულია;
- worker და API systemd სერვისები აქტიურია;
- loopback API /health აბრუნებს healthy=true-ს.

სკრიპტი არ ბეჭდავს საიდუმლო მნიშვნელობებს. წარმატება არ ადასტურებს OpenAI-ის რეალურ პასუხს; შემდეგი ნაბიჯია საიტიდან ქართული სატესტო შეტყობინება.

## 6. frontend-ის დაკავშირება

Netlify-ში ატვირთული frontend-ის NOEMA server connection ველში მფლობელმა უნდა მიუთითოს:

- API Base URL: https://რეალური-api-დომენი
- Owner bearer token: სერვერის NOEMA_UPLOAD_TOKEN-ის მნიშვნელობა.

ეს ველი გამოიყენება მხოლოდ მფლობელის browser session-ში. საჯარო ვიზიტორებს ეს token არ გაუზიაროთ. ამ გამოშვებაში ჩატი owner-only არის; საჯარო მრავალმომხმარებლიანი ჩატი საჭიროებს ცალკე მომხმარებლის ავტორიზაციას, სესიებს, თითო მომხმარებელზე ლიმიტებსა და abuse protection-ს.

## 7. განახლება და rollback

განახლება გააკეთეთ მხოლოდ შემოწმებული Main commit-იდან. შეინახეთ გამოყენებული commit SHA და წინა გაშვებული ვერსია. განახლების შემდეგ გადატვირთეთ worker/API და ხელახლა გაუშვით smoke test.

Rollback-ისას დააბრუნეთ წინა კოდის commit და ხელახლა გაუშვით სერვისები. არ წაშალოთ /var/lib/noema — აქ არის job database და კერძო ატვირთვები. მონაცემთა ბაზის აღდგენა/მიგრაცია ცალკე backup/restore პროცედურით უნდა შესრულდეს.

## შეჩერებული პირობები

არ გააგრძელოთ production განთავსება, თუ:
- PR #597 ჯერ არ არის მფლობელის მიერ განხილული და გაერთიანებული;
- API არ არის loopback-ზე მიბმული;
- TLS/HTTPS არ მუშაობს;
- CORS origin არ ემთხვევა ზუსტად frontend origin-ს;
- environment file readable არის სხვა მომხმარებლებისთვის;
- public UI-ში bearer token ფიქსირებულადაა ჩაწერილი.

ეს პროცედურა არ ქმნის OpenAI API key-ს, არ აქვეყნებს საიტს Netlify-ზე და არ ცვლის Supabase-ს.
