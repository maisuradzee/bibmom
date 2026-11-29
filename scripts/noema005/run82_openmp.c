#define _GNU_SOURCE
#include <omp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <float.h>
#include <time.h>
#include <sys/resource.h>

typedef struct { double s, c; } Acc;
static inline void neu_add(Acc *a, double x) {
    double t = a->s + x;
    if (fabs(a->s) >= fabs(x)) a->c += (a->s - t) + x;
    else a->c += (x - t) + a->s;
    a->s = t;
}
static inline void neu_merge(Acc *a, const Acc *b) { neu_add(a, b->s); neu_add(a, b->c); }
static inline void kah_add(double *s, double *c, double x) {
    double y = x - *c;
    double t = *s + y;
    *c = (t - *s) - y;
    *s = t;
}
static double now_sec(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC_RAW, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}
static void tree_merge(Acc *a, int n) {
    for (int stride=1; stride<n; stride*=2)
        for (int i=0; i+stride<n; i+=2*stride)
            neu_merge(&a[i], &a[i+stride]);
}
static void run_one(const double *x, size_t n, int threads, const char *alg, int rep) {
    Acc states[64]; memset(states, 0, sizeof(states));
    double naive_parts[64] = {0};
    double kahan_parts[64] = {0};
    int team = 0;
    double t0=now_sec();
    #pragma omp parallel num_threads(threads) shared(team,states,naive_parts,kahan_parts)
    {
        int tid=omp_get_thread_num();
        #pragma omp single
        team=omp_get_num_threads();
        size_t start=(n*(size_t)tid)/(size_t)team;
        size_t end=(n*(size_t)(tid+1))/(size_t)team;
        if (!strcmp(alg,"naive")) {
            double s=0.0;
            for(size_t i=start;i<end;i++) s += x[i];
            naive_parts[tid]=s;
        } else if (!strcmp(alg,"kahan")) {
            double s=0.0,c=0.0;
            for(size_t i=start;i<end;i++) kah_add(&s,&c,x[i]);
            kahan_parts[tid]=s;
        } else {
            Acc a={0.0,0.0};
            for(size_t i=start;i<end;i++) neu_add(&a,x[i]);
            states[tid]=a;
        }
    }
    double result=0.0;
    if (!strcmp(alg,"naive")) {
        for(int i=0;i<team;i++) result += naive_parts[i];
    } else if (!strcmp(alg,"kahan")) {
        for(int i=0;i<team;i++) result += kahan_parts[i];
    } else {
        if (!strcmp(alg,"neumaier_tree")) tree_merge(states,team);
        else for(int i=1;i<team;i++) neu_merge(&states[0],&states[i]);
        result=states[0].s+states[0].c;
    }
    double elapsed=now_sec()-t0;
    struct rusage ru; getrusage(RUSAGE_SELF,&ru);
    printf("%s,%d,%d,%d,%.9f,%.6f,%.17g,%ld\n",alg,threads,team,rep,elapsed,(double)(n*sizeof(double))/elapsed/1e9,result,ru.ru_maxrss);
    fflush(stdout);
}
int main(int argc,char **argv){
    if(argc!=3){fprintf(stderr,"usage: %s N repetitions\n",argv[0]);return 2;}
    size_t n=(size_t)strtoull(argv[1],NULL,10); int reps=atoi(argv[2]);
    if(n%4){fprintf(stderr,"N must be divisible by 4\n");return 2;}
    double *x=NULL; if(posix_memalign((void**)&x,64,n*sizeof(double))!=0)return 3;
    const double p[4]={1.0e16,1.0,-1.0e16,1.0};
    for(size_t i=0;i<n;i++) x[i]=p[i%4];
    unsigned long long groups=(unsigned long long)n/4;
    double expected=(double)(2ULL*groups);
    fprintf(stderr,"n=%zu bytes=%zu expected=%.0f long_double_mantissa=%d\n",n,n*sizeof(double),expected,LDBL_MANT_DIG);
    puts("algorithm,requested_threads,actual_team,rep,seconds,effective_GBps,result,maxrss_kib");
    const char *algs[]={"naive","kahan","neumaier_serial","neumaier_tree"};
    const int ts[]={1,2,4};
    for(int a=0;a<4;a++) for(int t=0;t<3;t++) {
        run_one(x,n,ts[t],algs[a],0); /* warm-up */
        for(int r=1;r<=reps;r++) run_one(x,n,ts[t],algs[a],r);
    }
    free(x); return 0;
}
