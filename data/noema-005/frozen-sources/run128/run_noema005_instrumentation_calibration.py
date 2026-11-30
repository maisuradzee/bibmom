import json, os, random, statistics, subprocess, hashlib, platform, time
from pathlib import Path
BASE='/tmp/noema005_unmodified'; INSTR='/tmp/noema005_instrumented'
SEED=20261130; REPEAT=4194304; PAIRS=12; WORKERS=[2,4]; POLICIES=['ACTIVE','PASSIVE']
rng=random.Random(SEED)
def run(cmd, env):
    p=subprocess.run(cmd,env=env,text=True,capture_output=True,check=True)
    return json.loads(p.stdout)
base_env=os.environ.copy(); base_env.update({'OMP_DYNAMIC':'FALSE','OMP_PROC_BIND':'FALSE'})
calibrations=[]
for w in WORKERS:
    e=base_env.copy(); e['OMP_WAIT_POLICY']='PASSIVE'
    calibrations.append(run([INSTR,'--calibrate',str(w)],e))
rows=[]
for policy in POLICIES:
  for w in WORKERS:
    # one unmeasured launch per executable/cell to warm loader/runtime
    e=base_env.copy(); e.update({'OMP_WAIT_POLICY':policy,'OMP_NUM_THREADS':str(w)})
    run([BASE,'--bench',str(REPEAT),str(w)],e)
    run([INSTR,'--bench',str(REPEAT),str(w)],e)
    for pair in range(PAIRS):
      modes=['unmodified','instrumented']; rng.shuffle(modes)
      pairrow={'policy_requested':policy,'threads_requested':w,'pair':pair+1,'order':modes}
      for mode in modes:
        exe=BASE if mode=='unmodified' else INSTR
        r=run([exe,'--bench',str(REPEAT),str(w)],e)
        if not r['correct'] or r['actual_threads']!=w:
          raise RuntimeError(f'failed correctness/team: {r}')
        pairrow[mode]=r
      pairrow['wall_ratio_instrumented_over_unmodified']=pairrow['instrumented']['wall_ns']/pairrow['unmodified']['wall_ns']
      pairrow['process_cpu_ratio_instrumented_over_unmodified']=pairrow['instrumented']['process_cpu_ns']/pairrow['unmodified']['process_cpu_ns']
      rows.append(pairrow)
summary=[]
for policy in POLICIES:
  for w in WORKERS:
    group=[r for r in rows if r['policy_requested']==policy and r['threads_requested']==w]
    wr=[r['wall_ratio_instrumented_over_unmodified'] for r in group]
    cr=[r['process_cpu_ratio_instrumented_over_unmodified'] for r in group]
    summary.append({'policy_requested':policy,'threads':w,'pairs':len(group),
      'wall_ratio_median':statistics.median(wr),'wall_ratio_min':min(wr),'wall_ratio_max':max(wr),
      'process_cpu_ratio_median':statistics.median(cr),'process_cpu_ratio_min':min(cr),'process_cpu_ratio_max':max(cr),
      'all_correct':all(r['instrumented']['correct'] and r['unmodified']['correct'] for r in group)})
result={
 'study_id':'NOEMA-2026-005','experiment_id':'NOEMA-2026-005-INSTRUMENTATION-CAL-LOCAL-001',
 'status':'completed_local_container_probe',
 'evidence_label':'REPRODUCED RESULT',
 'environment':{'architecture':platform.machine(),'system':platform.system(),'release':platform.release(),'cpu_model':'AMD EPYC 9V74 80-Core Processor','compiler':'GCC 14.2.0','openmp_runtime':'GNU libgomp','openmp_version_macro':201511,'visible_cgroup_cpu_max':'400000 100000','visible_cpu_affinity_count':5,'note':'Containerized Linux environment; visible cgroup quota is 4 CPU equivalents. This is not bare metal.'},
 'build':{'flags':['-O2','-std=c11','-fopenmp','-ffp-contract=off'],'unmodified_source_sha256':hashlib.sha256(Path('/tmp/noema005_instrumentation_calibration.c').read_bytes()).hexdigest(),'binary_modes':['INSTRUMENTED=0','INSTRUMENTED=1']},
 'protocol':{'seed':SEED,'repeat_count':REPEAT,'elements':3*REPEAT,'input_bytes':3*REPEAT*8,'pattern':['2^53','1','-2^53'],'exact_sum':REPEAT,'requested_workers':WORKERS,'requested_omp_wait_policy':POLICIES,'pairs_per_cell':PAIRS,'warmup_launches_per_executable_cell':1,'pair_order':'seeded random order within each pair','measurement':'CLOCK_MONOTONIC and CLOCK_PROCESS_CPUTIME_ID around the OpenMP parallel reduction region; worker CLOCK_THREAD_CPUTIME_ID only in instrumented binary','no_clock_overhead_subtraction':True},
 'clock_pair_calibration':calibrations,
 'summary':summary,
 'raw_pairs':rows,
 'limitations':['Single container and one x86-64 host model only; no physical bare-metal replication.','OMP_WAIT_POLICY is recorded as requested; the OpenMP runtime does not expose a portable confirmation that the hint was honored.','The worker-local interval includes work-sharing/runtime setup, arithmetic loop and two clock reads; it is not arithmetic-only CPU time.','Process CPU and wall intervals include the instrumentation calls and per-worker diagnostic stores in the instrumented variant.','The benchmark is one synthetic cancellation pattern and one 96 MiB input; no general performance or DRAM bandwidth conclusion.','No timing values are corrected by subtracting clock-pair calibration; calibration is diagnostic only.']
}
out='/tmp/noema005_instrumentation_calibration_result.json'
Path(out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps({'out':out,'source_sha256':result['build']['unmodified_source_sha256'],'summary':summary,'clock_pair':[{'threads':c['requested_threads'],'median_ns':[w['median_pair_ns'] for w in c['workers']],'p95_ns':[w['p95_pair_ns'] for w in c['workers']]} for c in calibrations]},indent=2))
