/* Versioned counterbalanced native runner.
 * Reuses the exact reduction kernels from the legacy benchmark source while
 * changing only the warm-up and measurement schedule.
 */
#define main noema005_legacy_main
#include "noema005_memory_bandwidth_benchmark.c"
#undef main

#define CASE_COUNT 15
#define ROUND_COUNT 5

static void case_definition(int index, method_t *method, int *workers) {
    if (index < 3) {
        *method = serial_methods[index];
        *workers = 1;
        return;
    }
    int parallel_index = index - 3;
    int worker_index = parallel_index / 3;
    int method_index = parallel_index % 3;
    *method = parallel_methods[method_index];
    *workers = worker_values[worker_index];
}

static int parse_case_id(const char *token) {
    for (int index = 0; index < CASE_COUNT; ++index) {
        method_t method;
        int workers;
        char expected[96];
        case_definition(index, &method, &workers);
        (void)snprintf(expected, sizeof(expected), "%s@%d", name_of(method), workers);
        if (strcmp(token, expected) == 0) return index;
    }
    return -1;
}

static int parse_order(const char *csv, int order[CASE_COUNT]) {
    char copy[2048];
    if (!csv || strlen(csv) >= sizeof(copy)) return 0;
    (void)strcpy(copy, csv);
    int seen[CASE_COUNT] = {0};
    int count = 0;
    char *save = NULL;
    for (char *token = strtok_r(copy, ",", &save); token; token = strtok_r(NULL, ",", &save)) {
        int index = parse_case_id(token);
        if (index < 0 || seen[index] || count >= CASE_COUNT) return 0;
        seen[index] = 1;
        order[count++] = index;
    }
    return count == CASE_COUNT;
}

static int parse_offsets(const char *csv, int offsets[ROUND_COUNT]) {
    char copy[256];
    if (!csv || strlen(csv) >= sizeof(copy)) return 0;
    (void)strcpy(copy, csv);
    int seen[CASE_COUNT] = {0};
    int count = 0;
    char *save = NULL;
    for (char *token = strtok_r(copy, ",", &save); token; token = strtok_r(NULL, ",", &save)) {
        char *end = NULL;
        errno = 0;
        long value = strtol(token, &end, 10);
        if (errno || !end || *end || value < 0 || value >= CASE_COUNT || seen[value] || count >= ROUND_COUNT) return 0;
        seen[value] = 1;
        offsets[count++] = (int)value;
    }
    return count == ROUND_COUNT;
}

static void print_case_id(int index) {
    method_t method;
    int workers;
    case_definition(index, &method, &workers);
    printf("\"%s@%d\"", name_of(method), workers);
}

static void print_index_array(const int *values, int count) {
    printf("[");
    for (int i = 0; i < count; ++i) {
        if (i) printf(",");
        print_case_id(values[i]);
    }
    printf("]");
}

static void print_case_precise(const result_t *r, int first) {
    printf("%s{\"method\":\"%s\",\"requested_workers\":%d,\"actual_threads_min\":%d,\"actual_threads_max\":%d,\"correct_runs\":%d,\"runs\":%d,\"median_wall_ns\":%.9f,\"median_process_cpu_ns\":%.9f,\"speedup_vs_matching_serial\":%.12f,\"effective_read_gb_s\":%.12f,\"bytes_read_per_run\":%zu,\"wall_samples_ns\":[",
        first ? "" : ",", r->name, r->workers, r->actual_min, r->actual_max,
        r->correct, REP, r->mw, r->mc, r->speedup, r->throughput, r->bytes);
    for (int i = 0; i < REP; ++i) printf("%s%.9f", i ? "," : "", r->wall[i]);
    printf("],\"process_cpu_samples_ns\":[");
    for (int i = 0; i < REP; ++i) printf("%s%.9f", i ? "," : "", r->cpu[i]);
    int worker_clock_all=1;for(int i=0;i<REP;++i)if(!r->worker_cpu_available[i])worker_clock_all=0;
#if defined(CLOCK_THREAD_CPUTIME_ID)
    const char *worker_clock_name="CLOCK_THREAD_CPUTIME_ID";
#else
    const char *worker_clock_name="unavailable";
#endif
    printf("],\"worker_cpu_clock\":\"%s\",\"worker_cpu_clock_available\":%s,\"worker_cpu_scope\":\"serial reduction loop or per-thread OpenMP loop body; excludes team creation, end barrier and serial merge\",\"worker_cpu_sum_samples_ns\":[",worker_clock_name,worker_clock_all?"true":"false");
    for (int i = 0; i < REP; ++i) { if (i) printf(","); if (worker_clock_all) printf("%.9f", r->worker_cpu_sum[i]); else printf("null"); }
    printf("],\"worker_cpu_min_samples_ns\":[");
    for (int i = 0; i < REP; ++i) { if (i) printf(","); if (worker_clock_all) printf("%.9f", r->worker_cpu_min[i]); else printf("null"); }
    printf("],\"worker_cpu_max_samples_ns\":[");
    for (int i = 0; i < REP; ++i) { if (i) printf(","); if (worker_clock_all) printf("%.9f", r->worker_cpu_max[i]); else printf("null"); }
    printf("]}");
}

int main(int argc, char **argv) {
    if (argc != 6 || strcmp(argv[2], "--base-order") != 0 || strcmp(argv[4], "--round-offsets") != 0) {
        fprintf(stderr, "Usage: %s <repeat-count> --base-order <15-case-csv> --round-offsets <5-offset-csv>\n", argv[0]);
        return 2;
    }

    char *end = NULL;
    errno = 0;
    long long repeat = strtoll(argv[1], &end, 10);
    if (errno || !end || *end || repeat < 8 || repeat % 8 || repeat > 9007199254740992LL ||
        repeat > LLONG_MAX / 3 || repeat > (long long)(SIZE_MAX / (3 * sizeof(double)))) {
        fprintf(stderr, "repeat-count must be >=8, divisible by 8, <=2^53 and fit address space\n");
        return 2;
    }

    int base_order[CASE_COUNT];
    int offsets[ROUND_COUNT];
    if (!parse_order(argv[3], base_order) || !parse_offsets(argv[5], offsets)) {
        fprintf(stderr, "invalid or duplicate counterbalanced schedule entry\n");
        return 2;
    }

    long long n = 3 * repeat;
    size_t bytes = (size_t)n * sizeof(double);
    double *values = NULL;
    if (posix_memalign((void **)&values, 64, bytes) != 0 || !values) {
        fprintf(stderr, "input allocation failed for %zu bytes\n", bytes);
        return 2;
    }
    const double large = 9007199254740992.0;
    for (long long i = 0; i < n; ++i) values[i] = (i % 3 == 0) ? large : (i % 3 == 1) ? 1.0 : -large;

    method_t methods[CASE_COUNT];
    int requested[CASE_COUNT];
    result_t results[CASE_COUNT];
    memset(results, 0, sizeof(results));
    for (int i = 0; i < CASE_COUNT; ++i) {
        case_definition(i, &methods[i], &requested[i]);
        results[i].name = name_of(methods[i]);
        results[i].workers = requested[i];
        results[i].bytes = bytes;
        results[i].actual_min = INT_MAX;
        results[i].actual_max = 0;
    }

    omp_set_dynamic(0);

    /* One untimed warm-up per case, in reverse base order. */
    for (int position = CASE_COUNT - 1; position >= 0; --position) {
        int index = base_order[position];
        int actual = 1;
        double ignored = run_once(values, n, methods[index], requested[index], &actual, NULL);
        (void)ignored;
    }

    /* Five interleaved rounds; every case appears exactly once per round. */
    for (int round = 0; round < ROUND_COUNT; ++round) {
        for (int position = 0; position < CASE_COUNT; ++position) {
            int index = base_order[(position + offsets[round]) % CASE_COUNT];
            int actual = 1;
            double wall_start = now_ns(CLOCK_MONOTONIC);
            double cpu_start = now_ns(CLOCK_PROCESS_CPUTIME_ID);
            thread_cpu_metrics_t worker_cpu = {0};
            double value = run_once(values, n, methods[index], requested[index], &actual, &worker_cpu);
            double cpu = now_ns(CLOCK_PROCESS_CPUTIME_ID) - cpu_start;
            double wall = now_ns(CLOCK_MONOTONIC) - wall_start;

            result_t *result = &results[index];
            result->worker_cpu_available[round] = worker_cpu.available;
            result->worker_cpu_sum[round] = worker_cpu.sum_ns;
            result->worker_cpu_min[round] = worker_cpu.min_ns;
            result->worker_cpu_max[round] = worker_cpu.max_ns;
            result->wall[round] = wall;
            result->cpu[round] = cpu;
            result->correct += (value == (double)repeat);
            if (actual < result->actual_min) result->actual_min = actual;
            if (actual > result->actual_max) result->actual_max = actual;
        }
    }

    for (int i = 0; i < CASE_COUNT; ++i) {
        results[i].mw = median(results[i].wall);
        results[i].mc = median(results[i].cpu);
        results[i].speedup = 1.0;
        results[i].throughput = (double)bytes / results[i].mw;
    }
    for (int worker_index = 0; worker_index < NW; ++worker_index) {
        for (int method_index = 0; method_index < 3; ++method_index) {
            int index = 3 + worker_index * 3 + method_index;
            results[index].speedup = results[method_index].mw / results[index].mw;
        }
    }

    struct rusage usage;
    long rss = -1;
    if (getrusage(RUSAGE_SELF, &usage) == 0) rss = usage.ru_maxrss;

    printf("{\"study_id\":\"NOEMA-2026-005\",\"experiment_id\":\"NOEMA-2026-005-MEMORY-003\",\"status\":\"synthetic_memory_backed_reduction\",");
    printf("\"process_cpu_clock\":\"CLOCK_PROCESS_CPUTIME_ID\",\"process_cpu_window_relation\":\"nested_inside_wall_window\",");
    printf("\"methodology\":\"One aligned binary64 array is allocated once and reused. A reverse-order warm-up and five interleaved rounds follow the pinned schedule. The process CPU interval is sampled inside the wall interval and remains process-wide, not worker-loop-only. Effective throughput is not hardware DRAM bandwidth.\",");
    printf("\"environment\":{\"openmp_version\":%d,\"processors\":%d,\"double_mant_dig\":%d,\"long_double_mant_dig\":%d,\"sizeof_double\":%zu,\"sizeof_long_double\":%zu},",
#ifdef _OPENMP
        _OPENMP,
#else
        0,
#endif
        omp_get_num_procs(), DBL_MANT_DIG, LDBL_MANT_DIG, sizeof(double), sizeof(long double));
    printf("\"input\":{\"pattern\":[\"2^53\",\"1\",\"-2^53\"],\"repeat_count\":%lld,\"elements\":%lld,\"bytes\":%zu,\"exact_sum\":%lld,\"alignment_bytes\":64},",
        repeat, n, bytes, repeat);
    printf("\"workers\":[1,2,4,8],\"warmups\":1,\"repetitions\":%d,\"cases_expected\":%d,\"process_peak_rss_platform_units\":%ld,",
        REP, CASE_COUNT, rss);

    printf("\"measurement_order\":{\"mode\":\"counterbalanced\",\"warmup_order\":\"reverse_base_order\",\"warmup_case_ids\":[");
    for (int position = CASE_COUNT - 1; position >= 0; --position) {
        if (position != CASE_COUNT - 1) printf(",");
        print_case_id(base_order[position]);
    }
    printf("],\"base_order\":");
    print_index_array(base_order, CASE_COUNT);
    printf(",\"round_offsets\":[");
    for (int i = 0; i < ROUND_COUNT; ++i) {
        if (i) printf(",");
        printf("%d", offsets[i]);
    }
    printf("],\"rounds\":[");
    for (int round = 0; round < ROUND_COUNT; ++round) {
        if (round) printf(",");
        printf("{\"round\":%d,\"offset\":%d,\"order\":[", round + 1, offsets[round]);
        for (int position = 0; position < CASE_COUNT; ++position) {
            if (position) printf(",");
            print_case_id(base_order[(position + offsets[round]) % CASE_COUNT]);
        }
        printf("]}");
    }
    printf("]},\"cases\":[");
    for (int i = 0; i < CASE_COUNT; ++i) print_case_precise(&results[i], i == 0);
    printf("]}\n");

    free(values);
    return 0;
}
