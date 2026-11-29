#define _GNU_SOURCE
#include <omp.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <sys/resource.h>
#include <string.h>

#define MAX_THREADS 128
typedef struct { double sum, compensation; } State;
static double elapsed(struct timespec a, struct timespec b) {
    return (double)(b.tv_sec-a.tv_sec)+(double)(b.tv_nsec-a.tv_nsec)/1e9;
}
static void add(State *s,double x) {
    double t=s->sum+x;
    if (fabs(s->sum)>=fabs(x)) s->compensation+=(s->sum-t)+x;
    else s->compensation+=(x-t)+s->sum;
    s->sum=t;
}
static void merge(State *a,const State *b) { add(a,b->sum); add(a,b->compensation); }
static long rss_kib(void) { struct rusage u; return getrusage(RUSAGE_SELF,&u)==0?u.ru_maxrss:-1; }
static State tree_merge(State *states,int n) {
    State work[MAX_THREADS];
    for(int i=0;i<n;i++) work[i]=states[i];
    while(n>1) {
        int out=0;
        for(int i=0;i+1<n;i+=2) { State x=work[i]; merge(&x,&work[i+1]); work[out++]=x; }
        if(n&1) work[out++]=work[n-1];
        n=out;
    }
    return work[0];
}
int main(int argc,char **argv) {
    if(argc!=7) { fprintf(stderr,"usage: %s INPUT GROUPS WORKERS SCHEDULE CHUNK REPETITIONS\n",argv[0]); return 2; }
    const char *path=argv[1]; long long groups=atoll(argv[2]); int workers=atoi(argv[3]);
    const char *sched=argv[4]; int chunk=atoi(argv[5]); int reps=atoi(argv[6]);
    if(groups<=0||workers<1||workers>MAX_THREADS||chunk<1||reps<1) return 2;
    omp_sched_t kind=!strcmp(sched,"dynamic")?omp_sched_dynamic:omp_sched_static;
    omp_set_dynamic(0); omp_set_max_active_levels(1); omp_set_schedule(kind,chunk);
    long long n=3*groups; double *values=malloc((size_t)n*sizeof(double)); if(!values) return 3;
    FILE *f=fopen(path,"rb"); if(!f) {perror("fopen");free(values);return 4;}
    size_t got=fread(values,sizeof(double),(size_t)n,f); int extra=fgetc(f); fclose(f);
    if(got!=(size_t)n||extra!=EOF) {fprintf(stderr,"bad input length\n");free(values);return 5;}
    printf("layout,algorithm,schedule,chunk,requested_workers,actual_workers,repetition,phase,wall_seconds,process_cpu_seconds,result,exact_match,peak_rss_kib\n");
    for(int alg=0;alg<2;alg++) for(int r=0;r<=reps;r++) {
        State partial[MAX_THREADS]; for(int i=0;i<workers;i++) partial[i]=(State){0,0};
        int actual=0; struct timespec w0,w1,c0,c1;
        clock_gettime(CLOCK_MONOTONIC_RAW,&w0); clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&c0);
        #pragma omp parallel num_threads(workers) shared(actual,partial,values,n)
        {
            int tid=omp_get_thread_num(); State local={0,0};
            #pragma omp single
            actual=omp_get_num_threads();
            #pragma omp for schedule(runtime)
            for(long long i=0;i<n;i++) add(&local,values[i]);
            partial[tid]=local;
        }
        State total={0,0};
        if(alg==0) { for(int i=0;i<actual;i++) merge(&total,&partial[i]); }
        else total=tree_merge(partial,actual);
        double result=total.sum+total.compensation;
        clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&c1); clock_gettime(CLOCK_MONOTONIC_RAW,&w1);
        printf("%s,%s,%s,%d,%d,%d,%d,%s,%.9f,%.9f,%.17g,%d,%ld\n",
          "",alg==0?"serial_state_merge":"pairwise_tree_state_merge",sched,chunk,workers,actual,r,r==0?"warmup":"measured",
          elapsed(w0,w1),elapsed(c0,c1),result,result==(double)groups?1:0,rss_kib());
    }
    free(values); return 0;
}
