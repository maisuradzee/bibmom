#define _GNU_SOURCE
#include <omp.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <sys/resource.h>

#define MAX_THREADS 128

typedef struct { double sum, correction; } KahanState;
typedef struct { double sum, compensation; } NeumaierState;

static double seconds(struct timespec a, struct timespec b) {
    return (double)(b.tv_sec - a.tv_sec) + (double)(b.tv_nsec - a.tv_nsec) / 1e9;
}
static void kahan_add(KahanState *s, double x) {
    double y = x - s->correction;
    double t = s->sum + y;
    s->correction = (t - s->sum) - y;
    s->sum = t;
}
static void neumaier_add(NeumaierState *s, double x) {
    double t = s->sum + x;
    if (fabs(s->sum) >= fabs(x)) s->compensation += (s->sum - t) + x;
    else s->compensation += (x - t) + s->sum;
    s->sum = t;
}
static long peak_rss_kib(void) {
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage) != 0) return -1;
    return usage.ru_maxrss;
}

static void run_method(const double *values, long long n, int requested, int repetition,
                       const char *algorithm, double expected) {
    int actual = 0;
    double result = 0.0;
    struct timespec wall0, wall1, cpu0, cpu1;
    clock_gettime(CLOCK_MONOTONIC_RAW, &wall0);
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &cpu0);

    if (algorithm[0] == 'n' && algorithm[1] == 'a') {
        double partial[MAX_THREADS] = {0.0};
        #pragma omp parallel num_threads(requested) shared(actual, partial)
        {
            int tid = omp_get_thread_num();
            #pragma omp single
            actual = omp_get_num_threads();
            #pragma omp for schedule(static)
            for (long long i = 0; i < n; ++i) partial[tid] += values[i];
        }
        for (int i = 0; i < actual; ++i) result += partial[i];
    } else if (algorithm[0] == 'k') {
        KahanState partial[MAX_THREADS] = {{0.0, 0.0}};
        #pragma omp parallel num_threads(requested) shared(actual, partial)
        {
            int tid = omp_get_thread_num();
            KahanState local = {0.0, 0.0};
            #pragma omp single
            actual = omp_get_num_threads();
            #pragma omp for schedule(static)
            for (long long i = 0; i < n; ++i) kahan_add(&local, values[i]);
            partial[tid] = local;
        }
        KahanState total = {0.0, 0.0};
        for (int i = 0; i < actual; ++i) kahan_add(&total, partial[i].sum);
        result = total.sum;
    } else {
        NeumaierState partial[MAX_THREADS] = {{0.0, 0.0}};
        #pragma omp parallel num_threads(requested) shared(actual, partial)
        {
            int tid = omp_get_thread_num();
            NeumaierState local = {0.0, 0.0};
            #pragma omp single
            actual = omp_get_num_threads();
            #pragma omp for schedule(static)
            for (long long i = 0; i < n; ++i) neumaier_add(&local, values[i]);
            partial[tid] = local;
        }
        NeumaierState total = {0.0, 0.0};
        for (int i = 0; i < actual; ++i) {
            neumaier_add(&total, partial[i].sum);
            neumaier_add(&total, partial[i].compensation);
        }
        result = total.sum + total.compensation;
    }

    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &cpu1);
    clock_gettime(CLOCK_MONOTONIC_RAW, &wall1);
    printf("%s,%d,%d,%d,%.9f,%.9f,%.17g,%d,%ld\n",
           algorithm, requested, actual, repetition,
           seconds(wall0, wall1), seconds(cpu0, cpu1), result,
           result == expected ? 1 : 0, peak_rss_kib());
}

int main(int argc, char **argv) {
    if (argc != 5) {
        fprintf(stderr, "usage: %s INPUT.bin GROUPS REQUESTED_WORKERS REPETITIONS\n", argv[0]);
        return 2;
    }
    const char *path = argv[1];
    long long groups = atoll(argv[2]);
    int requested = atoi(argv[3]);
    int repetitions = atoi(argv[4]);
    if (groups <= 0 || requested < 1 || requested > MAX_THREADS || repetitions < 1) return 2;
    FILE *file = fopen(path, "rb");
    if (!file) { perror("fopen"); return 3; }
    long long n = 3 * groups;
    double *values = (double *)malloc((size_t)n * sizeof(double));
    if (!values) { perror("malloc"); fclose(file); return 4; }
    size_t read_count = fread(values, sizeof(double), (size_t)n, file);
    int extra = fgetc(file);
    fclose(file);
    if (read_count != (size_t)n || extra != EOF) {
        fprintf(stderr, "input length mismatch: expected %lld doubles\n", n);
        free(values); return 5;
    }
    omp_set_dynamic(0);
    omp_set_max_active_levels(1);
    printf("algorithm,requested_workers,actual_workers,repetition,wall_seconds,process_cpu_seconds,result,exact_match,peak_rss_kib\n");
    const char *algorithms[] = {"naive", "kahan", "neumaier_state"};
    for (int a = 0; a < 3; ++a) {
        run_methoi(values, n, requested, 0, algorithms[a], (double)groups); /* warm-up */
        for (int r = 1; r <= repetitions; ++r)
            run_methoi(values, n, requested, r, algorithms[a], (double)groups);
    }
    free(values);
    return 0;
}
