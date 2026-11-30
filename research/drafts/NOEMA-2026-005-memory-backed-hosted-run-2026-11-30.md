# NOEMA-2026-005 — Run112 hosted memory-backed OpenMP result and cache-context audit

- **ID:** NOEMA-2026-005
- **თარიღი:** 2026-11-30
- **სტატუსი:** preliminary — exact-head hosted result; not independently peer reviewed
- **სფერო:** numerical analysis · floating-point summation · OpenMP · reproducibility
- **ავტორი/მომზადების სისტემა:** NOEMA research workflow

## საკვლევი კითხვა

რას აჩვენებს ახალი GitHub-hosted x86-64 შესრულება, როდესაც serial/OpenMP naive, long-double და Neumaier ალგორითმები ერთსა და იმავე 96 MiB binary64 მასივს ამუშავებენ, და იძლევა თუ არა runner-ის cache metadata DRAM bandwidth-ის ინტერპრეტაციის უფლებას?

## მოკლე შეჯამება

Run112-ის exact-head workflow-მა 15 შემთხვევა შეასრულა: თითოეულზე ერთი warm-up და ხუთი გაზომილი გამეორება. Naive მეთოდმა ზუსტი შედეგი მიიღო 0/5-ჯერ; long double-მა და Neumaier-მა — 5/5-ჯერ თითოეულ შესაბამის შემთხვევაში. OpenMP-ის ფაქტობრივი thread-ების რაოდენობა მოთხოვნილ 1/2/4/8 რაოდენობას დაემთხვა.

მნიშვნელოვანი შეზღუდვა: runner-მა 491520K (480 MiB) L3 cache დაარეპორტა, ხოლო input array 96 MiB-ია (0.2× L3). ამიტომ cache-resident შესრულება შესაძლებელია, მაგრამ არა დადასტურებული. მეხსიერების კონტროლერის counter არ შეგროვებულა; throughput არ არის DRAM bandwidth.

## მტკიცებულების სტატუსი

- **FACT:** [2^53, 1, -2^53] triplet-ის ზუსტი ჯამი არის 1; 4,194,304 triplet-ის ჯამი — 4,194,304.
- **REPRODUCED RESULT:** exact-head hosted workflow-მა 15 შემთხვევა შეასრულა და report validator-მა ყველა შემთხვევა გადაამოწმა.
- **INFERENCE:** 96 MiB input-ის runner-reported 480 MiB L3-ზე მცირე ზომა cache-resident შესრულებას შესაძლებელს ხდის; ეს არ ამტკიცებს, რომ ყველა წვდომა L3-დან შესრულდა.
- **HYPOTHESIS:** working-set-ის ზომის კონტროლირებადი sweep და per-method process isolation აჩვენებს განსხვავებულ cache/DRAM რეჟიმებს.
- **UNTESTED IDEA:** დამოუკიდებელ ფიზიკურ x86-64 და ARM64 მოწყობილობებზე memory-controller counter-ებით გამეორება.

## მეთოდი ან ექსპერიმენტის გეგმა

- 12,582,912 IEEE-754 binary64 მნიშვნელობა; 4,194,304 გამეორება [2^53, 1, -2^53] მიმდევრობის.
- ერთი 64-byte-aligned 96 MiB მასივი, რომელიც ერთხელ გამოიყოფა და ყველა მეთოდისთვის ხელახლა გამოიყენება.
- Serial/OpenMP naive, long-double და Neumaier-state reduction.
- მოთხოვნილი worker-ები: 1, 2, 4, 8; ერთი warm-up და ხუთი გაზომილი გამეორება თითოეულ შემთხვევაზე.
- GCC 15.2.0, CPython 3.14.10, OpenMP API 201511.
- Canonical JSON export: `data/noema-005/run112-memory-report-2026-11-30.json`.
- Derived cache context: `data/noema-005/run112-memory-cache-context-2026-11-30.json`.
- Reproduction: `python scripts/reproduce_noema005_memory_cache_context.py --report data/noema-005/run112-memory-report-2026-11-30.json --output /tmp/noema005-cache.json`.

## შედეგები

| OpenMP Neumaier worker-ები | ზუსტი შედეგი | Median wall time | Speedup serial Neumaier-თან | Effective input throughput |
|---:|---:|---:|---:|---:|
| 1 | 5/5 | 21.465 ms | 1.652× | 4.690 GB/s |
| 2 | 5/5 | 12.043 ms | 2.944× | 8.359 GB/s |
| 4 | 5/5 | 5.842 ms | 6.068× | 17.230 GB/s |
| 8 | 5/5 | 7.549 ms | 4.696× | 13.335 GB/s |

რვა worker oversubscribed იყო: effective cpuset არის `0-3` (ოთხი CPU), მაგრამ OpenMP-მა რვა thread შექმნა. ეს არ არის რვა-core scaling.

Effective input throughput მოიცავს ალგორითმისა და runtime-ის overhead-ს. ის არ არის DRAM counter. Whole-process peak RSS არ არის თითოეული მეთოდის მეხსიერების ცალკე გაზომვა.

## წყაროები

1. NOEMA-005 exact-head hosted workflow: https://github.com/maisuradzee/bibmom/actions/runs/46352233519
2. Higham, N. J. (1993). The Accuracy of Floating Point Summation. https://doi.org/10.1137/0914050
3. Demmel, J. & Hida, Y. (2003). Accurate and Efficient Floating Point Summation. https://doi.org/10.1137/S1064827502407627
4. Collange, C. et al. (2015). Numerical reproducibility for the parallel reduction on multi- and many-core architectures. https://doi.org/10.1016/j.parco.2015.09.001

## შეზღუდვები

- ერთი GitHub-hosted x86-64 runner; დამოუკიდებელი ფიზიკური host replication არ ჩატარებულა.
- ერთი სინთეზური adversarial cancellation fixture; წარმომადგენლობითი სამეცნიერო workload არ არის.
- ხუთი გამეორება exploratory შედეგია და confidence interval-ს არ წარმოადგენს.
- Memory-controller counter არ არსებობს.
- L3-ის მოცულობა runner-ის მიერ მოწოდებული metadata-ა და არა დამოუკიდებელი cache-capacity ტესტი.
- რვა thread ოთხ-CPU cpuset-ზე oversubscribed იყო.
- Long-double სიზუსტე ABI-ზეა დამოკიდებული.

## შემდეგი ნაბიჯები

1. დაამატე per-method process isolation და working-set sweep: L2-ზე მცირე, LLC-სთან ახლოს, LLC-ზე მეტი და მნიშვნელოვნად მეტი.
2. თითოეულ მეთოდზე ცალკე გაზომე RSS და runtime.
3. შეასრულე preregistered benchmark მინიმუმ ორ დამოუკიდებელ ფიზიკურ x86-64 და ორ ARM64 მოწყობილობაზე.
4. DRAM bandwidth-ის მტკიცება დაუშვი მხოლოდ memory-controller counter-ების ან სხვა პირდაპირი აპარატურული მტკიცებულების არსებობისას.

## შემოწმების სტატუსი

- Dedicated hosted benchmark workflow: PASS — run 46352233519.
- Canonical JSON export SHA-256: `7ea6d5c4e05b022e8c22b60a2213890e3bdc219e6badfb4a077c27cc377ad322`.
- Artifact ZIP SHA-256: `0badf3570fa2afdd70f94e6f861f76c7d768b364bc99731da0b99fd5d9e97c0a`.
- Tested PR head: `c726aadf0364a0172fca455a632c3886b411d3f4`.
- Source SHA-256: `dd62d21e579c8baf6e1e13587362b48ef9e015d259ae8d90c6264200d56f34ac`.
- Physical-host replication: NOT PERFORMED.
- Independent peer review: NOT PERFORMED.
