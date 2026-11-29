#define _GNU_SOURCE
#include <math.h>
#include <omp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/resource.h>
#define MAX_THREADS 8
#define LEAF 256
static double *v;
static size_t n;
static double ps[MAX_THREADS], pc[MAX_THREADS];
static long double pl[MAX_THREADS];
static uint64_t ns(clockid_t id) { struct timespec t; if(clock_gettime(id,&t)!=0){perror("clock_gettime");exit(2);} return (uint64_t)t.tv_sec*1000000000ULL+(uint64_t)t.tv_nsec; }
static void neumaier_add(double x,double *s,double *c){double t=*s+x;if(fabs(*s)>=fabs(x))*c+=(*s-t)+x;else *c+=(x-t)+*s;*s=t;}
static void kahan_add(double x,double *s,double *c){double y=x-*c;double t=*s+y;*c=(t-*s)-y;*s=t;}
static double pairwise(const double *x,size_t m){if(!m)return 0.0;if(m<=LEAF){double s=0;for(size_t i=0;i<m;i++)s+=x[i];return s;}size_t mid=m/2;return pairwise(x,mid)+pairwise(x+mid,m-mid);}
static void fill(const char *layout){if(!strcmp(layout,"interleaved")){for(size_t i=0;i<n;i+=4){v[i]=1e16;v[i+1]=1;v[i+2]=-1e16;v[i+3]=1;}}else{size_t q=n/4;for(size_t i=0;i<q;i++)v[i]=1e16;for(size_t i=q;i<2*q;i++)v[i]=1;for(size_t i=2*q;i<3*q;i++)v[i]=-1e16;for(size_t i=3*q;i<n;i++)v[i]=1;}}
static double reduce_once(const char *method,int threads,int *actual){memset(ps,0,sizeof(ps));memset(pc,0,sizeof(pc));memset(pl,0,sizeof(pl));omp_set_dynamic(0);omp_set_num_threads(threads);
#pragma omp parallel num_threads(threads)
 {int tid=omp_get_thread_num(),team=omp_get_num_threads();size_t b=n*(size_t)tid/(size_t)team,e=n*(size_t)(tid+1)/(size_t)team;if(tid==0)*actual=team;
  if(!strcmp(method,"naive")){double s=0;for(size_t i=b;i<e;i++)s+=v[i];ps[tid]=s;}
  else if(!strcmp(method,"kahan_scalar")){double s=0,c=0;for(size_t i=b;i<e;i++)kahan_add(v[i],&s,&c);ps[tid]=s;}
  else if(!strcmp(method,"kahan_state_kahan_merge")||!strcmp(method,"kahan_state_neumaier_merge")){double s=0,c=0;for(size_t i=b;i<e;i++)kahan_add(v[i],&s,&c);ps[tid]=s;pc[tid]=c;}
  else if(!strcmp(method,"neumaier_state")){double s=0,c=0;for(size_t i=b;i<e;i++)neumaier_add(v[i],&s,&c);ps[tid]=s;pc[tid]=c;}
  else if(!strcmp(method,"long_double")){long double s=0;for(size_t i=b;i<e;i++)s+=(long double)v[i];pl[tid]=s;}
  else if(!strcmp(method,"pairwise"))ps[tid]=pairwise(v+b,e-b);
 }
 double out=0;
 if(!strcmp(method,"naive")){for(int i=0;i<*actual;i++)out+=ps[i];}
 else if(!strcmp(method,"kahan_scalar")){double s=0,c=0;for(int i=0;i<*actual;i++)kahan_add(ps[i],&s,&c);out=s-c;}
 else if(!strcmp(method,"kahan_state_kahan_merge")){double s=0,c=0;for(int i=0;i<*actual;i++){kahan_add(ps[i],&s,&c);kahan_add(-pc[i],&s,&c);}out=s-c;}
 else if(!strcmp(method,"kahan_state_neumaier_merge")){double s=0,c=0;for(int i=0;i<*actual;i++){neumaier_add(ps[i],&s,&c);neumaier_add(-pc[i],&s,&c);}out=s+c;}
 else if(!strcmp(method,"neumaier_state")){double s=0,c=0;for(int i=0;i<*actual;i++){neumaier_add(ps[i],&s,&c);neumaier_add(pc[i],&s,&c);}out=s+c;}
 else if(!strcmp(method,"long_double")){long double s=0;for(int i=0;i<*actual;i++)s+=pl[i];out=(double)s;}
 else if(!strcmp(method,"pairwise"))out=pairwise(ps,(size_t)*actual);
 return out;}
int main(void){const char *methods[]={"naive","kahan_scalar","kahan_state_kahan_merge","kahan_state_neumaier_merge","neumaier_state","long_double","pairwise"};const char *layouts[]={"interleaved","grouped"};const int threads[]={1,2,4};const int reps=10,warmups=2;n=8388608;if(posix_memalign((void**)&v,64,n*sizeof(double))!=0){perror("alloc");return 2;}
 printf("{\"schema_version\":1,\"run_id\":\"run97-kahan-state-openmp-x86_64-2026-11-29\",\"n\":%zu,\"array_bytes\":%zu,\"warmups\":%d,\"repetitions\":%d,\"leaf_size\":%d,\"layouts\":[",n,n*sizeof(double),warmups,reps,LEAF);
 for(int li=0;li<2;li++){fill(layouts[li]);if(li)printf(",");printf("{\"name\":\"%s\",\"exact_reference\":%.0f,\"cases\":[",layouts[li],(double)(n/2));int first=1;
  for(int mi=0;mi<7;mi++)for(int ti=0;ti<3;ti++){int actual=0;for(int w=0;w<warmups;w++){(void)reduce_once(methods[mi],threads[ti],&actual);if(actual!=threads[ti])return 3;}uint64_t wall[reps],cpu[reps];double result[reps];for(int r=0;r<reps;r++){uint64_t w0=ns(CLOCK_MONOTONIC_RAW),c0=ns(CLOCK_PROCESS_CPUTIME_ID);result[r]=reduce_once(methods[mi],threads[ti],&actual);cpu[r]=ns(CLOCK_PROCESS_CPUTIME_ID)-c0;wall[r]=ns(CLOCK_MONOTONIC_RAW)-w0;if(actual!=threads[ti]||!isfinite(result[r])||wall[r]==0)return 4;}if(!first)printf(",");first=0;printf("{\"method\":\"%s\",\"requested_threads\":%d,\"actual_threads\":%d,\"wall_ns\":[",methods[mi],threads[ti],actual);for(int r=0;r<reps;r++)printf("%s%llu",r?",":"",(unsigned long long)wall[r]);printf("],\"process_cpu_ns\":[");for(int r=0;r<reps;r++)printf("%s%llu",r?",":"",(unsigned long long)cpu[r]);printf("],\"results\":[");for(int r=0;r<reps;r++)printf("%s%.17g",r?",":"",result[r]);printf("]}");}
  printf("]}");}
 struct rusage ru;getrusage(RUSAGE_SELF,&ru);printf("],\"max_rss_kib\":%ld}\n",ru.ru_maxrss);free(v);return 0;}
