# NOEMA-2026-091 — სრული finite-exponent differential ტესტი C/Python exact binary64 accumulator-ისთვის

- **თარიღი:** 2026-11-30
- **სტატუსი:** preliminary
- **ვერსია:** 1.0
- **კვლევითი ნაკადი:** NOEMA-2026-005
- **შემოწმების საფუძველი:** exact-head Quality CI და hosted x86-64/ARM64 native replication
- **დამოუკიდებელი რეცენზია:** არ ჩატარებულა; Published სტატუსი არ გამოიყენება

## საკვლევი კითხვა

ემთხვევა თუ არა native 40-limb C/OpenMP accumulator-ის ზუსტი signed state და საბოლოო binary64 bit pattern Python-ის exact fixed-point/Fraction reference-ს ყველა finite binary64 exponent field-ის, სხვადასხვა input grouping-ის, static/cyclic partition-ისა და forward/reverse/balanced shard merge-ის პირობებში?

## ადამიანური სარგებელი

რიცხვითი შედეგების გამეორებადობა მნიშვნელოვანია სამეცნიერო მოდელირებაში, საინჟინრო სიმულაციებში და იმ სისტემებში, სადაც მცირე rounding error-მა შეიძლება downstream გადაწყვეტილება შეცვალოს. ეს ტესტი ამოწმებს მხოლოდ კონკრეტულ accumulator implementation-ებს; ის არ ადასტურებს ყველა სამეცნიერო workload-ის სიზუსტეს.

## მეთოდი ან ექსპერიმენტის გეგმა

- შენარჩუნდა 10 არსებული edge fixture: cancellation, minimum subnormal, signed zero, overflow-to-infinity და სხვა საზღვრული შემთხვევები.
- შეიქმნა 2,047 deterministic binary64 pattern — თითოეული finite exponent field-ისთვის 0-დან 2,046-მდე ერთი sign/mantissa pattern.
- 2,047 pattern დაიყო 8 input group-ად: 7 ჯგუფი 256 ელემენტით და ბოლო 255 ელემენტით.
- დაემატა 128 seeded mixed-exponent array, თითოეული 1–96 ელემენტით.
- სულ: 146 input array.
- თითოეულ array-ზე მოითხოვა OpenMP worker-ების რაოდენობა 1, 2, 4 და 8; შესრულდა ორი განაწილება: schedule(static) და schedule(static,1).
- თითოეულ partition-ზე შედარდა serial exact reference და C-ის forward, reverse და balanced merge states.
- შედარდა exact signed accumulator integer state და საბოლოო binary64 bit pattern.
- Python reference იყენებს Fraction arithmetic-ს; C implementation — signed 2,560-bit two's-complement accumulator-ს.
- თითო architecture-ზე შესრულდა 146 × 4 × 2 = 1,168 partition execution.

## შედეგები

<badge>REPRODUCED RESULT</badge>

- 2,047/2,047 finite exponent field წარმოდგენილია ტესტის corpus-ში.
- 146/146 input array-მა გაიარა C/Python differential test.
- 1,168 partition execution თითო hosted architecture-ზე.
- exact accumulator state mismatch: 0.
- final binary64 bit mismatch: 0.
- forward/reverse/balanced merge states ერთმანეთს დაემთხვა.
- ორივე hosted architecture-ზე actual OpenMP team sizes დაფიქსირდა როგორც 1, 2, 4 და 8 ორივე schedule-ისთვის.
- x86-64: GitHub Actions run 46448171669, job 141951097599 — success.
- ARM64: GitHub Actions run 46448171669, job 141951098299 — success.
- Quality CI: run 46448171667, job 141951176848 — 1,954 tests passed, 1 skipped; draft validation, research-index validation, site build და publication-boundary checks წარმატებულია.
- compiler: GCC 13.3.0 ორივე hosted runner-ზე.

ეს არის hosted cross-architecture correctness reproduction და არა დამოუკიდებელი bare-metal hardware replication.

## მტკიცებულების კლასიფიკაცია

- **FACT:** IEEE Std 754-2019 განსაზღვრავს floating-point interchange/arithmetic formats-სა და rounding/exception semantics-ს.
- **REPRODUCED RESULT:** exact C/Python accumulator state და final binary64 bits დაემთხვა აღწერილ 146-array corpus-ზე ორივე hosted architecture-ზე.
- **INFERENCE:** შემოწმებულ corpus-ში partition და merge order არ იწვევს C/Python შედეგის განსხვავებას.
- **HYPOTHESIS:** უფრო ფართო mantissa sampling, alternate compiler/runtime და adversarial tie-adjacent input-ები შეიძლება გამოავლენდეს ახალ edge-case-ს.
- **UNTESTED IDEA:** იგივე frozen corpus-ის გამეორება Clang/libomp-ზე და დამოუკიდებლად ადმინისტრირებულ ფიზიკურ x86-64/ARM64 მოწყობილობებზე.

## წყაროები

1. IEEE Standards Association, IEEE Std 754-2019, *IEEE Standard for Floating-Point Arithmetic* (2019). https://standards.ieee.org/ieee/754/6210/
2. Nicholas J. Higham (1993), “The Accuracy of Floating Point Summation,” *SIAM Journal on Scientific Computing*, 14(4), 783–799. DOI: 10.1137/0914050. https://epubs.siam.org/doi/abs/10.1137/0914050
3. NOEMA exact Python reference: https://github.com/maisuradzee/bibmom/blob/d6f4573747bffb418bf5113985650d96496ed6a5/noema_core/exact_binary64_sum.py
4. NOEMA C/OpenMP implementation: https://github.com/maisuradzee/bibmom/blob/d6f4573747bffb418bf5113985650d96496ed6a5/scripts/noema005_native_accumulator_benchmark.c
5. NOEMA C/Python differential harness: https://github.com/maisuradzee/bibmom/blob/d6f4573747bffb418bf5113985650d96496ed6a5/tests/noema005_c_python_differential_harness.c

## შეზღუდვები

- თითო exponent field-ზე გამოყენებულია მხოლოდ ერთი sign/mantissa pattern; 52-bit fraction space სრულად არ შემოწმებულა.
- 128 mixed-exponent array seeded synthetic მონაცემია და არ წარმოადგენს production scientific workload-ს.
- GitHub-hosted Ubuntu runner-ები არ არის დამოუკიდებლად ადმინისტრირებული bare-metal მოწყობილობები.
- გამოყენებულია მხოლოდ GCC 13.3.0; Clang/libomp და სხვა runtime არ შემოწმებულა.
- ტესტი correctness-ს ამოწმებს და არ იძლევა speedup, DRAM bandwidth, cache residency ან peak RSS დასკვნას.
- დამოუკიდებელი numerical-method review არ ჩატარებულა.

## შემდეგი ნაბიჯები

1. თითო exponent field-ზე მრავალი mantissa/sign pattern და tie-adjacent boundary შემთხვევების დამატება.
2. იგივე frozen corpus-ის გამეორება alternate compiler/runtime-ზე.
3. ორი დამოუკიდებელი ფიზიკური x86-64 და ორი ARM64 მოწყობილობის მოპოვება.
4. performance/memory benchmark-ის ცალკე პროტოკოლით ჩატარება; correctness და performance მტკიცებები ერთმანეთისგან გამიჯნული დარჩეს.
5. დამოუკიდებელი რეცენზიის მიღება.

## შემოწმების სტატუსი

Exact-head Quality CI, x86-64 native replication და ARM64 native replication წარმატებულია. Frozen result reproducer ამოწმებს წყაროების Git blob SHA-ებსა და corpus arithmetic-ს. სტატია რჩება Preliminary; Published სტატუსი არ გამოიყენება დამოუკიდებელი რეცენზიის გარეშე.
