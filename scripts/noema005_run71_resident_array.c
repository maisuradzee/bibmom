#define _GNU_SOURCE
#include <errno.h>
#include <math.h>
#include <omp.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

#define ARRAY_BYTES (96ULL * 1024ULL * 1024ULL)
#define WARMUPS 2
#define REPEATS 10
#define MAX_THREADS 16

typedef struct { double sum; double correction; } Neumaier;
typedef struct { long long tid; long long cpu_ns; } ThreadSample;

static long long clock_ns(clockid_t id) { struct timespec t; if(clock_gettime(id,&t)) return -1; return (long long)t.tv_sec*1000000000LL+t.tv_nsec; }
static void add_neumaier(Neumaier *a, double x) {
    double t=a->sum+x;
    if(fabs(a->sum)>=fabs(x)) a->correction += (a->sum-t)+x;
    else a->correction += (x-t)+a->sum;
    a->sum=t;
}
static double serial_sum(const double *a, size_t n, int compensated, long long *thread_cpu, long long *tid) {
    long long start=clock_ns(CLOCK_THREAD_CPUTIME_ID);
    double sum=0.0; Neumaier acc={0.0,0.0};
    if(compensated) { for(size_t i=0;i<n;i++) add_neumaier(&acc,a[i]); sum=acc.sum+acc.correction; }
    else { for(size_t i=0;i<n;i++) sum += a[i]; }
    long long end=clock_ns(CLOCK_THREAD_CPUTIME_ID);
    *thread_cpu=end-start; *tid=(long long)syscall(SYS_gettid);
    return sum;
}
static double parallel_sum(const double *a, size_t n, int requested, int compensated, int *actual, ThreadSample samples[MAX_THREADS], long long *process_cpu) {
    double partial[MAX_THREADS]={0}; Neumaier state[MAX_THREADS];
    for(int i=0;i<MAX_THREADS;i++){state[i].sum=0.0;state[i].correction=0.0;samples[i].tid=0;samples[i].cpu_ns=0;}
    long long p0=clock_ns(CLOCK_PROCESS_CPUTIME_ID);
    #pragma omp parallel num_threads(requested)
    {
        int tid=omp_get_thread_num();
        int team=omp_get_num_threads();
        size_t begin=(n*(size_t)tid)/(size_t)team;
        size_t end=(n*(size_t)(tid+1))/(size_t)team;
        long long t0=clock_ns(CLOCK_THREAD_CPUTIME_ID);
        if(compensated) {
            Neumaier local={0.0,0.0};
            for(size_t i=begin;i<end;i++) add_neumaier(&local,a[i]);
            state[tid]=local;
        } else {
            double local=0.0;
            for(size_t i=begin;i<end;i++) local += a[i];
            partial[tid]=local;
        }
        long long t1=clock_ns(CLOCK_THREAD_CPUTIME_ID);
        samples[tid].tid=(long long)syscall(SYS_gettid);
        samples[tid].cpu_ns=t1-t0;
        #pragma omp single
        *actual=team;
    }
    long long p1=clock_ns(CLOCK_PROCESS_CPUTIME_ID);
    *process_cpu=p1-p0;
    if(compensated) {
        Neumaier total={0.0,0.0};
        for(int i=0;i<*actual;i++){add_neumaier(&total,state[i].sum);add_neumaier(&total,state[i].correction);}
        return total.sum+total.correction;
    }
    double total=0.0;
    for(int i=0;i<*actual;i++) total += partial[i];
    return total;
}
static void fill(double *a, size_t n, int layout) {
    const double pattern_a[4]={1.0e16,1.0,-1.0e16,1.0};
    const double pattern_b[4]={1.0e16,1.0,1.0,-1.0e16};
    const double *p=layout==0?pattern_a:pattern_b;
    for(size_t i=0;i<n;i++) a[i]=p[i&3U];
}
int main(void) {
    size_t n=ARRAY_BYTES/sizeof(double);
    if(n%((size_t)4*8)!=0){fprintf(stderr,"array length must align to 8 workers and 4-value blocks\n");return 2;}
    double *a=NULL;
    if(posix_memalign((void**)&a,64,ARRAY_BYTES)!=0){perror("posix_memalign");return 2;}
    int requested_workers[4]={1,2,4,8};
    printf("{\"format_version\":1,\"array_bytes\":%llu,\"array_elements\":%zu,\"warmups\":%d,\"measured_repetitions\":%d,\"exact_reference_sum\":%.0f,\"layouts\":[\"interleaved_cancellation\",\"grouped_cancellation\"],\"methods\":[\"serial_naive\",\"serial_neumaier\",\"openmp_naive\",\"openmp_neumaier_full_state\"],\"requested_workers\":[1,2,4,8],\"runs\":[",(unsigned long long)ARRAY_BYTES,n,WARMUPS,REPEATS,(double)(n/4)*2.0);
    int first=1;
    for(int layout=0;layout<2;layout++){
        fill(a,n,layout);
        for(int method=0;method<4;method++){
            for(int wi=0;wi<(method<2?1:4);wi++){
                int requested=method<2?1:requested_workers[wi];
                int compensated=(method==1||method==3);
                int parallel=(method>=2);
                const char *method_name=method==0?"serial_naive":method==1?"serial_neumaier":method==2?"openmp_naive":"openmp_neumaier_full_state";
                int total=WARMUPS+REPEATS;
                for(int rep=0;rep<total;rep++){
                    int actual=1; ThreadSample samples[MAX_THREADS]; long long process_cpu=0,thread_cpu=0,tid=0;
                    long long wall0=clock_ns(CLOCK_MONOTONIC);
                    long long serial_process_start=parallel?0:clock_ns(CLOCK_PROCESS_CPUTIME_ID);
                    double result=parallel?parallel_sum(a,n,requested,compensated,&actual,samples,&process_cpu):serial_sum(a,n,compensated,&thread_cpu,&tid);
                    long long wall1=clock_ns(CLOCK_MONOTONIC);
                    if(!parallel){process_cpu=clock_ns(CLOCK_PROCESS_CPUTIME_ID)-serial_process_start; samples[0].tid=tid;samples[0].cpu_ns=thread_cpu;}
                    struct rusage usage; getrusage(RUSAGE_SELF,&usage);
                    if(rep>=WARMUPS){
                        if(!first) { printf(","); }
                        first=0;
                        printf("{\"layout\":%d,\"method\":\"%s\",\"requested_workers\":%d,\"actual_workers\":%d,\"replicate\":%d,\"wall_ns\":%lld,\"process_cpu_ns\":%lld,\"result\":%.17g,\"exact\":%s,\"max_rss_kib\":%ld,\"workers\":[",layout,method_name,requested,actual,rep-WARMUPS,wall1-wall0,process_cpu,result,result==(double)(n/4)*2.0?"true":"false",usage.ru_maxrss);
                        for(int t=0;t<actual;t++){if(t)printf(",");printf("{\"tid\":%lld,\"cpu_ns\":%lld}",samples[t].tid,samples[t].cpu_ns);} printf("]}");
                    }
                }
            }
        }
    }
    printf("]}\n");
    free(a);
    return 0;
}
