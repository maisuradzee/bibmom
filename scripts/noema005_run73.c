#define _GNU_SOURCE
#include <math.h>
#include <omp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <time.h>

#define MAX_THREADS 32
#define PAIRWISE_LEAF 256

static double *values;
static size_t value_count;
static double partial_sum[MAX_THREADS];
static double partial_comp[MAX_THREADS];
static long double partial_long_double[MAX_THREADS];

static uint64_t monotonic_raw_ns(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &ts) != 0) {
        perror("clock_gettime");
        exit(2);
    }
    return (uint64_t)ts.tv_sec * UINT64_C(1000000000) + (uint64_t)ts.tv_nsec;
}

static void neumaier_add(double x, double *sum, double *comp) {
    const double next = *sum + x;
    if (fabs(*sum) >= fabs(x)) {
        *comp += (*sum - next) + x;
    } else {
        *comp += (x - next) + *sum;
    }
    *sum = next;
}

static double pairwise_sum(const double *x, size_t n) {
    if (n == 0) return 0.0;
    if (n <= PAIRWISE_LEAF) {
        double sum = 0.0;
        for (size_t i = 0; i < n; ++i) sum += x[i];
        return sum;
    }
    const size_t middle = n / 2;
    return pairwise_sum(x, middle) + pairwise_sum(x + middle, n - middle);
}

static void fill_values(const char *layout) {
    const size_t quarter = value_count / 4;
    if (strcmp(layout, "interleaved") == 0) {
        for (size_t i = 0; i < value_count; i += 4) {
            values[i] = 1.0e16;
            values[i + 1] = 1.0;
            values[i + 2] = -1.0e16;
            values[i + 3] = 1.0;
        }
    } else if (strcmp(layout, "grouped") == 0) {
        for (size_t i = 0; i < quarter; ++i) values[i] = 1.0e16;
        for (size_t i = quarter; i < 2 * quarter; ++i) values[i] = 1.0;
        for (size_t i = 2 * quarter; i < 3 * quarter; ++i) values[i] = -1.0e16;
        for (size_t i = 3 * quarter; i < value_count; ++i) values[i] = 1.0;
    } else {
        fprintf(stderr, "unknown layout: %s\n", layout);
        exit(2);
    }
}

static double reduce_once(const char *method, int requested_threads, int *actual_threads) {
    memset(partial_sum, 0, sizeof(partial_sum));
    memset(partial_comp, 0, sizeof(partial_comp));
    memset(partial_long_double, 0, sizeof(partial_long_double));

    omp_set_dynamic(0);
    omp_set_num_threads(requested_threads);
#pragma omp parallel num_threads(requested_threads)
    {
        const int tid = omp_get_thread_num();
        const int team = omp_get_num_threads();
        const size_t begin = (value_count * (size_t)tid) / (size_t)team;
        const size_t end = (value_count * (size_t)(tid + 1)) / (size_t)team;
        if (tid == 0) *actual_threads = team;

        if (strcmp(method, "naive") == 0) {
            double sum = 0.0;
            for (size_t i = begin; i < end; ++i) sum += values[i];
            partial_sum[tid] = sum;
        } else if (strcmp(method, "kahan") == 0) {
            double sum = 0.0;
            double correction = 0.0;
            for (size_t i = begin; i < end; ++i) {
                const double y = values[i] - correction;
                const double next = sum + y;
                correction = (next - sum) - y;
                sum = next;
            }
            partial_sum[tid] = sum;
        } else if (strcmp(method, "neumaier") == 0) {
            double sum = 0.0;
            double correction = 0.0;
            for (size_t i = begin; i < end; ++i) neumaier_add(values[i], &sum, &correction);
            partial_sum[tid] = sum;
            partial_comp[tid] = correction;
        } else if (strcmp(method, "long_double") == 0) {
            long double sum = 0.0L;
            for (size_t i = begin; i < end; ++i) sum += (long double)values[i];
            partial_long_double[tid] = sum;
        } else if (strcmp(method, "pairwise") == 0) {
            partial_sum[tid] = pairwise_sum(values + begin, end - begin);
        } else {
            if (tid == 0) fprintf(stderr, "unknown method: %s\n", method);
        }
    }

    double result = 0.0;
    if (strcmp(method, "naive") == 0) {
        for (int i = 0; i < *actual_threads; ++i) result += partial_sum[i];
    } else if (strcmp(method, "kahan") == 0) {
        double sum = 0.0;
        double correction = 0.0;
        for (int i = 0; i < *actual_threads; ++i) {
            const double y = partial_sum[i] - correction;
            const double next = sum + y;
            correction = (next - sum) - y;
            sum = next;
        }
        result = sum;
    } else if (strcmp(method, "neumaier") == 0) {
        double sum = 0.0;
        double correction = 0.0;
        for (int i = 0; i < *actual_threads; ++i) {
            neumaier_add(partial_sum[i], &sum, &correction);
            neumaier_add(partial_comp[i], &sum, &correction);
        }
        result = sum + correction;
    } else if (strcmp(method, "long_double") == 0) {
        long double sum = 0.0L;
        for (int i = 0; i < *actual_threads; ++i) sum += partial_long_double[i];
        result = (double)sum;
    } else if (strcmp(method, "pairwise") == 0) {
        result = pairwise_sum(partial_sum, (size_t)*actual_threads);
    }
    return result;
}

static long max_rss_kib(void) {
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage) != 0) return -1;
    return usage.ru_maxrss;
}

int main(int argc, char **argv) {
    if (argc != 6) {
        fprintf(stderr, "usage: %s METHOD LAYOUT THREADS N REPETITIONS\n", argv[0]);
        return 2;
    }
    const char *method = argv[1];
    const char *layout = argv[2];
    const int threads = atoi(argv[3]);
    value_count = (size_t)strtoull(argv[4], NULL, 10);
    const int repetitions = atoi(argv[5]);
    if (threads < 1 || threads > MAX_THREADS || value_count < 4 || value_count % 4 != 0 || repetitions < 1) {
        fprintf(stderr, "invalid benchmark dimensions\n");
        return 2;
    }
    if (posix_memalign((void **)&values, 64, value_count * sizeof(double)) != 0) {
        perror("posix_memalign");
        return 2;
    }
    fill_values(layout);

    const long double exact = (long double)(value_count / 2);
    const int warmups = 2;
    for (int i = 0; i < warmups; ++i) {
        int actual = 0;
        (void)reduce_once(method, threads, &actual);
        if (actual != threads) {
            fprintf(stderr, "requested %d threads but OpenMP created %d\n", threads, actual);
            free(values);
            return 3;
        }
    }

    int actual = 0;
    uint64_t sample_times[1000];
    double sample_results[1000];
    printf("{\"method\":\"%s\",\"layout\":\"%s\",\"requested_threads\":%d,\"actual_threads\":%d,\"n\":%zu,\"exact_reference\":%.0Lf,\"samples_wall_ns\":[", method, layout, threads, threads, value_count, exact);
    for (int i = 0; i < repetitions; ++i) {
        const uint64_t start = monotonic_raw_ns();
        sample_results[i] = reduce_once(method, threads, &actual);
        sample_times[i] = monotonic_raw_ns() - start;
        if (actual != threads) {
            fprintf(stderr, "requested %d threads but OpenMP created %d\n", threads, actual);
            free(values);
            return 3;
        }
        if (i) putchar(',');
        printf("%llu", (unsigned long long)sample_times[i]);
    }
    printf("],\"sample_results\":[");
    for (int i = 0; i < repetitions; ++i) {
        if (i) putchar(',');
        printf("%.17g", sample_results[i]);
    }
    const double final_result = sample_results[repetitions - 1];
    printf("],\"absolute_error\":%.17g,\"max_rss_kib\":%ld}\n", fabs(final_result - (double)exact), max_rss_kib());
    free(values);
    return 0;
}
