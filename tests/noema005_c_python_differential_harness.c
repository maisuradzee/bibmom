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

int main(void) {
    char *line = NULL;
    size_t capacity = 0;
    ssize_t length;

    while ((length = getline(&line, &capacity, stdin)) >= 0) {
        (void)length;
        char *save = NULL;
        char *token = strtok_r(line, " \t\r\n", &save);
        unsigned long long shard_count_value = 0;
        unsigned long long item_count_value = 0;
        if (!token || !parse_uint(token, &shard_count_value, 10) ||
            !(token = strtok_r(NULL, " \t\r\n", &save)) ||
            !parse_uint(token, &item_count_value, 10) ||
            shard_count_value < 1 || shard_count_value > 8 ||
            item_count_value > 256) {
            free(line);
            return 2;
        }

        int shard_count = (int)shard_count_value;
        size_t item_count = (size_t)item_count_value;
        exact_accum_t serial = {{0}};
        exact_accum_t shards[8] = {{{0}}};

        for (size_t i = 0; i < item_count; ++i) {
            token = strtok_r(NULL, " \t\r\n", &save);
            unsigned long long raw_bits = 0;
            if (!token || strlen(token) != 16 || !parse_uint(token, &raw_bits, 16)) {
                free(line);
                return 2;
            }
            uint64_t bits = (uint64_t)raw_bits;
            double value = 0.0;
            memcpy(&value, &bits, sizeof(value));
            if (!exact_add_double_checked(&serial, value) ||
                !exact_add_double_checked(&shards[i % (size_t)shard_count], value)) {
                free(line);
                return 3;
            }
        }
        if (strtok_r(NULL, " \t\r\n", &save) != NULL) {
            free(line);
            return 2;
        }

        exact_accum_t forward = {{0}};
        exact_accum_t reverse = {{0}};
        for (int i = 0; i < shard_count; ++i) {
            if (!exact_merge_checked(&forward, &shards[i])) {
                free(line);
                return 4;
            }
        }
        for (int i = shard_count - 1; i >= 0; --i) {
            if (!exact_merge_checked(&reverse, &shards[i])) {
                free(line);
                return 4;
            }
        }

        exact_accum_t work[8];
        memcpy(work, shards, sizeof(work));
        int active = shard_count;
        while (active > 1) {
            int output = 0;
            int input = 0;
            while (input + 1 < active) {
                if (!exact_merge_checked(&work[input], &work[input + 1])) {
                    free(line);
                    return 4;
                }
                work[output++] = work[input];
                input += 2;
            }
            if (input < active) {
                work[output++] = work[input];
            }
            active = output;
        }
        exact_accum_t balanced = work[0];

        printf("%d\t%zu\t", shard_count, item_count);
        print_state(&serial);
        putchar('\t');
        print_state(&forward);
        putchar('\t');
        print_state(&reverse);
        putchar('\t');
        print_state(&balanced);
        printf("\t%016" PRIx64 "\t%016" PRIx64 "\t%016" PRIx64 "\t%016" PRIx64 "\n",
               double_bits(exact_to_binary64(&serial)),
               double_bits(exact_to_binary64(&forward)),
               double_bits(exact_to_binary64(&reverse)),
               double_bits(exact_to_binary64(&balanced)));
    }

    int failed = ferror(stdin);
    free(line);
    return failed ? 5 : 0;
}
