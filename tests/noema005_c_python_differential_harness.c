#define main noema_native_benchmark_main
#include "../scripts/noema005_native_accumulator_benchmark.c"
#undef main

static void print_state(const exact_accum_t *value) {
    for (int i = EXACT_LIMBS - 1; i >= 0; --i) {
        printf("%016" PRIx64, value->limb[i]);
    }
}

static uint64_t double_bits(double value) {
    uint64_t bits = 0;
    memcpy(&bits, &value, sizeof(bits));
    return bits;
}

static int parse_uint(const char *text, unsigned long long *value, int base) {
    char *end = NULL;
    errno = 0;
    unsigned long long parsed = strtoull(text, &end, base);
    if (errno || !end || *end) return 0;
    *value = parsed;
    return 1;
}

typedef struct {
    int actual_threads;
    exact_accum_t forward;
    exact_accum_t reverse;
    exact_accum_t balanced;
} merge_result_t;

static int merge_shards(const exact_accum_t shards[8], int count, merge_result_t *result) {
    exact_accum_t forward = {{0}};
    exact_accum_t reverse = {{0}};
    for (int i = 0; i < count; ++i) {
        if (!exact_merge_checked(&forward, &shards[i])) return 0;
    }
    for (int i = count - 1; i >= 0; --i) {
        if (!exact_merge_checked(&reverse, &shards[i])) return 0;
    }

    exact_accum_t work[8];
    memcpy(work, shards, (size_t)count * sizeof(work[0]));
    int active = count;
    while (active > 1) {
        int output = 0;
        int input = 0;
        while (input + 1 < active) {
            if (!exact_merge_checked(&work[input], &work[input + 1])) return 0;
            work[output++] = work[input];
            input += 2;
        }
        if (input < active) work[output++] = work[input];
        active = output;
    }

    result->forward = forward;
    result->reverse = reverse;
    result->balanced = work[0];
    return 1;
}

static int run_openmp_partition(
    const double *values,
    size_t item_count,
    int requested_threads,
    int cyclic,
    merge_result_t *result
) {
    exact_accum_t shards[8];
    memset(shards, 0, sizeof(shards));
    int actual_threads = 0;
    int failed = 0;

    if (cyclic) {
        #pragma omp parallel num_threads(requested_threads) shared(actual_threads, failed, shards)
        {
            int thread_id = omp_get_thread_num();
            #pragma omp single
            actual_threads = omp_get_num_threads();

            #pragma omp for schedule(static, 1)
            for (long long i = 0; i < (long long)item_count; ++i) {
                if (!exact_add_double_checked(&shards[thread_id], values[i])) {
                    #pragma omp atomic write
                    failed = 1;
                }
            }
        }
    } else {
        #pragma omp parallel num_threads(requested_threads) shared(actual_threads, failed, shards)
        {
            int thread_id = omp_get_thread_num();
            #pragma omp single
            actual_threads = omp_get_num_threads();

            #pragma omp for schedule(static)
            for (long long i = 0; i < (long long)item_count; ++i) {
                if (!exact_add_double_checked(&shards[thread_id], values[i])) {
                    #pragma omp atomic write
                    failed = 1;
                }
            }
        }
    }

    if (failed || actual_threads < 1 || actual_threads > requested_threads) return 0;
    result->actual_threads = actual_threads;
    return merge_shards(shards, actual_threads, result);
}

int main(void) {
    char *line = NULL;
    size_t capacity = 0;
    ssize_t length;
    omp_set_dynamic(0);

    while ((length = getline(&line, &capacity, stdin)) >= 0) {
        (void)length;
        char *save = NULL;
        char *token = strtok_r(line, " \t\r\n", &save);
        unsigned long long requested_value = 0;
        unsigned long long item_count_value = 0;
        if (!token || !parse_uint(token, &requested_value, 10) ||
            !(token = strtok_r(NULL, " \t\r\n", &save)) ||
            !parse_uint(token, &item_count_value, 10) ||
            requested_value < 1 || requested_value > 8 ||
            item_count_value > 256) {
            free(line);
            return 2;
        }

        int requested_threads = (int)requested_value;
        size_t item_count = (size_t)item_count_value;
        double values[256];
        exact_accum_t serial = {{0}};

        for (size_t i = 0; i < item_count; ++i) {
            token = strtok_r(NULL, " \t\r\n", &save);
            unsigned long long raw_bits = 0;
            if (!token || strlen(token) != 16 || !parse_uint(token, &raw_bits, 16)) {
                free(line);
                return 2;
            }
            uint64_t bits = (uint64_t)raw_bits;
            memcpy(&values[i], &bits, sizeof(values[i]));
            if (!exact_add_double_checked(&serial, values[i])) {
                free(line);
                return 3;
            }
        }
        if (strtok_r(NULL, " \t\r\n", &save) != NULL) {
            free(line);
            return 2;
        }

        for (int cyclic = 0; cyclic <= 1; ++cyclic) {
            merge_result_t result;
            memset(&result, 0, sizeof(result));
            if (!run_openmp_partition(values, item_count, requested_threads, cyclic, &result)) {
                free(line);
                return 4;
            }

            printf("%d\t%d\t%d\t%zu\t", cyclic, requested_threads,
                   result.actual_threads, item_count);
            print_state(&serial);
            putchar('\t');
            print_state(&result.forward);
            putchar('\t');
            print_state(&result.reverse);
            putchar('\t');
            print_state(&result.balanced);
            printf("\t%016" PRIx64 "\t%016" PRIx64 "\t%016" PRIx64 "\t%016" PRIx64 "\n",
                   double_bits(exact_to_binary64(&serial)),
                   double_bits(exact_to_binary64(&result.forward)),
                   double_bits(exact_to_binary64(&result.reverse)),
                   double_bits(exact_to_binary64(&result.balanced)));
        }
    }

    int failed = ferror(stdin);
    free(line);
    return failed ? 5 : 0;
}
