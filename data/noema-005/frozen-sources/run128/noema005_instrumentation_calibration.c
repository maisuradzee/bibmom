#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <math.h>
#include <omp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifndef INSTRUMENTED
#define INSTRUMENTED 0
#endif
#if INSTRUMENTED
#define SHARED_DIAG ,worker_ns,clock_ok
#else
#define SHARED_DIAG
#endif
#define CAL_N 2000
static uint64_t ns_now(clockid_t id) {
    struct timespec ts;
    if (clock_gettime(id, &ts) != 0) { perror("clock_gettime"); exit(2); }
    return (uint64_t)ts.tv_sec * 1000000000ULL + (uint64_t)ts.tv_nsec;
}
static int cmp_u64(const void *a, const void *b) {
    uint64_t x=*(const uint64_t*)a, y=*(const uint64_t*)b;
    return (x>y)-(x<y);
}
static uint64_t quantile(uint64_t *v, int n, double q) {
    qsort(v, (size_t)n, sizeof(*v), cmp_u64);
    int i=(int)((n-1)*q);
    return v[i];
}
static void neumaier(double x, double *s, double *c) {
    double t=*s+x;
    if (fabs(*s)>=fabs(x)) *c += (*s-t)+x;
    else *c += (x-t)+*s;
    *s=t;
}
static int calibrate(int threads) {
    uint64_t *samples=calloc((size_t)threads*CAL_N,sizeof(*samples));
    if(!samples) return 2;
    int actual=0;
#pragma omp parallel num_threads(threads) shared(actual,samples)
    {
        int tid=omp_get_thread_num();
#pragma omp single
        actual=omp_get_num_threads();
#pragma omp barrier
        for(int i=0;i<CAL_N;i++) {
            uint64_t a=ns_now(CLOCK_THREAD_CPUTIME_ID);
            uint64_t b=ns_now(CLOCK_THREAD_CPUTIME_ID);
            samples[(size_t)tid*CAL_N+i]=b-a;
        }
    }
    printf("{\"mode\":\"clock_pair_calibration\",\"requested_threads\":%d,\"actual_threads\":%d,\"pairs_per_thread\":%d,\"workers\":[",threads,actual,CAL_N);
    for(int t=0;t<actual;t++) {
        uint64_t *v=malloc(CAL_N*sizeof(*v));
        memcpy(v,&samples[(size_t)t*CAL_N],CAL_N*sizeof(*v));
        uint64_t med=quantile(v,CAL_N,0.50);
        memcpy(v,&samples[(size_t)t*CAL_N],CAL_N*sizeof(*v));
        uint64_t p95=quantile(v,CAL_N,0.95);
        memcpy(v,&samples[(size_t)t*CAL_N],CAL_N*sizeof(*v));
        uint64_t min=quantile(v,CAL_N,0.0);
        free(v);
        printf("%s{\"worker_index\":%d,\"min_pair_ns\":%llu,\"median_pair_ns\":%llu,\"p95_pair_ns\":%llu}",t?",":"",t,(unsigned long long)min,(unsigned long long)med,(unsigned long long)p95);
    }
    puts("]}"); free(samples); return 0;
}
static int benchmark(long long repeat,int threads) {
    if(repeat<8 || repeat%8 || repeat>9007199254740992LL || repeat>INT64_MAX/3) return 2;
    long long n=3*repeat;
    double *values=NULL;
    if(posix_memalign((void**)&values,64,(size_t)n*sizeof(*values))!=0 || !values) return 2;
    const double large=9007199254740992.0;
    for(long long i=0;i<n;i++) values[i]=(i%3==0)?large:(i%3==1)?1.0:-large;
    double *sums=calloc((size_t)threads,sizeof(*sums));
    double *corr=calloc((size_t)threads,sizeof(*corr));
#if INSTRUMENTED
    uint64_t *worker_ns=calloc((size_t)threads,sizeof(*worker_ns));
    int *clock_ok=calloc((size_t)threads,sizeof(*clock_ok));
#endif
    if(!sums || !corr
#if INSTRUMENTED
       || !worker_ns || !clock_ok
#endif
    ) return 2;
    int actual=0;
    uint64_t cpu0=ns_now(CLOCK_PROCESS_CPUTIME_ID), wall0=ns_now(CLOCK_MONOTONIC);
#pragma omp parallel num_threads(threads) shared(actual,sums,corr SHARED_DIAG)
    {
        int tid=omp_get_thread_num();
        double s=0.0,c=0.0;
#pragma omp single
        actual=omp_get_num_threads();
#pragma omp barrier
#if INSTRUMENTED
        uint64_t t0=ns_now(CLOCK_THREAD_CPUTIME_ID);
        int ok0=1;
#endif
#pragma omp for schedule(static) nowait
        for(long long i=0;i<n;i++) neumaier(values[i],&s,&c);
#if INSTRUMENTED
        uint64_t t1=ns_now(CLOCK_THREAD_CPUTIME_ID);
        worker_ns[tid]=t1-t0;
        clock_ok[tid]=ok0;
#endif
        sums[tid]=s; corr[tid]=c;
    }
    double total=0.0, correction=0.0;
    for(int i=0;i<actual;i++){neumaier(sums[i],&total,&correction);neumaier(corr[i],&total,&correction);}
    double result=total+correction;
    uint64_t cpu1=ns_now(CLOCK_PROCESS_CPUTIME_ID), wall1=ns_now(CLOCK_MONOTONIC);
    printf("{\"mode\":\"%s\",\"requested_threads\":%d,\"actual_threads\":%d,\"repeat_count\":%lld,\"elements\":%lld,\"input_bytes\":%zu,\"expected_sum\":%lld,\"observed_sum\":%.0f,\"correct\":%s,\"process_cpu_ns\":%llu,\"wall_ns\":%llu",
#if INSTRUMENTED
       "instrumented",
#else
       "unmodified",
#endif
       threads,actual,repeat,n,(size_t)n*sizeof(*values),repeat,result,result==(double)repeat?"true":"false",(unsigned long long)(cpu1-cpu0),(unsigned long long)(wall1-wall0));
#if INSTRUMENTED
    printf(",\"worker_interval_scope\":\"CLOCK_THREAD_CPUTIME_ID from immediately before omp for to immediately after omp for nowait; includes work-sharing/runtime setup and two clock reads; excludes parallel-team creation and final parallel-region barrier\",\"worker_intervals_ns\":[");
    for(int i=0;i<actual;i++) printf("%s%llu",i?",":"",(unsigned long long)worker_ns[i]);
    printf("],\"clock_ok\":[");
    for(int i=0;i<actual;i++) printf("%s%s",i?",":"",clock_ok[i]?"true":"false");
    printf("]");
#endif
    puts("}");
    free(values);free(sums);free(corr);
#if INSTRUMENTED
    free(worker_ns);free(clock_ok);
#endif
    return result==(double)repeat?0:3;
}
int main(int argc,char **argv){
    if(argc==3 && strcmp(argv[1],"--calibrate")==0) return calibrate(atoi(argv[2]));
    if(argc==4 && strcmp(argv[1],"--bench")==0) return benchmark(strtoll(argv[2],NULL,10),atoi(argv[3]));
    fprintf(stderr,"usage: %s --calibrate THREADS | --bench REPEAT THREADS\n",argv[0]); return 2;
}
