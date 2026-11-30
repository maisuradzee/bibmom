#define _POSIX_C_SOURCE 200809L
#include <omp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double clock_ns(clockid_t id) {
    struct timespec ts;
    if (clock_gettime(id, &ts) != 0) {
        perror("clock_gettime");
        exit(2);
    }
    return (double)ts.tv_sec * 1e9 + (double)ts.tv_nsec;
}

int main(void) {
    int actual_team = 0;
    uint64_t parallel_sum = 0;
    volatile uint64_t serial_sum = 0;
    const char *policy = getenv("OMP_WAIT_POLICY");
    omp_set_dynamic(0);

#pragma omp parallel num_threads(4) reduction(+:parallel_sum) shared(actual_team)
    {
#pragma omp single
        actual_team = omp_get_num_threads();
        for (uint64_t i = 0; i < 1000000; ++i) {
            parallel_sum += i;
        }
    }

    double wall_start = clock_ns(CLOCK_MONOTONIC);
    double process_start = clock_ns(CLOCK_PROCESS_CPUTIME_ID);
    double thread_start = clock_ns(CLOCK_THREAD_CPUTIME_ID);
    for (uint64_t i = 0; i < 50000000; ++i) {
        serial_sum += i;
    }
    double thread_cpu = clock_ns(CLOCK_THREAD_CPUTIME_ID) - thread_start;
    double process_cpu = clock_ns(CLOCK_PROCESS_CPUTIME_ID) - process_start;
    double wall = clock_ns(CLOCK_MONOTONIC) - wall_start;

    printf("{\"policy\":\"%s\",\"actual_team_size\":%d,\"openmp_macro\":%d,"
           "\"wall_ns\":%.0f,\"process_cpu_ns\":%.0f,\"main_thread_cpu_ns\":%.0f,"
           "\"process_wall_ratio\":%.8f,\"main_thread_wall_ratio\":%.8f,\"checksum\":%llu}\n",
           policy ? policy : "unset", actual_team,
#ifdef _OPENMP
           _OPENMP,
#else
           0,
#endif
           wall, process_cpu, thread_cpu, process_cpu / wall, thread_cpu / wall,
           (unsigned long long)(serial_sum + parallel_sum));
    return 0;
}
