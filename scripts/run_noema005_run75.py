from __future__ import annotations
import argparse, gzip, hashlib, json, math, os, platform, random, statistics, subprocess, tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'scripts' / 'noema005_run73.c'
RAW = ROOT / 'data' / 'noema-005' / 'raw' / 'run75-independent-kvm-openmp-raw-2026-11-29.json.gz.base64'
DERIVED = ROOT / 'data' / 'noema-005' / 'run75-independent-kvm-openmp-derived-2026-11-29.json.gz.base64'
MANIFEST = ROOT / 'data' / 'noema-005' / 'run75-independent-kvm-openmp-manifest-2026-11-29.json'
METHODS = ('naive', 'kahan', 'neumaier', 'long_double', 'pairwise')
LAYOUTS = ('interleaved', 'grouped')
THREADS = (1, 2, 4, 8)
N = 4_194_304
REPETITIONS = 20
WARMUPS = 2
FLAGS = ('-O3','-std=c11','-Wall','-Wextra','-Werror','-fopenmp','-ffp-contract=off','-fno-fast-math')

def sha(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical_bytes(obj) -> bytes: return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False)+'\n').encode('utf-8')
def write_gzip(path: Path, obj) -> dict[str,str]:
    payload=canonical_bytes(obj); compressed=gzip.compress(payload, compresslevel=9, mtime=0); encoded=__import__('base64').b64encode(compressed); path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(encoded+b'\n'); return {'gzip_sha256':hashlib.sha256(compressed).hexdigest(),'base64_sha256':hashlib.sha256(encoded+b'\n').hexdigest(),'uncompressed_sha256':hashlib.sha256(payload).hexdigest()}
def read_gzip(path: Path):
    encoded=path.read_bytes().strip(); return json.loads(gzip.decompress(__import__('base64').b64decode(encoded,validate=True)).decode('utf-8'))
def gzip_sha(path: Path) -> str: return hashlib.sha256(__import__('base64').b64decode(path.read_bytes().strip(),validate=True)).hexdigest()
def lscpu() -> dict[str,str]:
    try: out=subprocess.check_output(['lscpu'],text=True,stderr=subprocess.DEVNULL)
    except Exception: return {}
    keys={'CPU(s)','On-line CPU(s) list','Vendor ID','Model name','Thread(s) per core','Core(s) per socket','Socket(s)','NUMA node(s)','Hypervisor vendor','Virtualization type'}
    result={}
    for line in out.splitlines():
        if ':' in line:
            k,v=line.split(':',1); k=k.strip()
            if k in keys: result[k]=v.strip()
    return result

def cgroup():
    def read(p):
        try:return Path(p).read_text().strip()
        except OSError:return None
    cpu=read('/sys/fs/cgroup/cpu.max'); mem=read('/sys/fs/cgroup/memory.max'); cpuset=read('/sys/fs/cgroup/cpuset.cpus.effective')
    quota=None
    if cpu and cpu!='max':
        a=cpu.split()
        if len(a)==2 and a[1].isdigit() and int(a[1]): quota=int(a[0])/int(a[1])
    return {'cpu_max':cpu,'cpu_quota_equivalents':quota,'cpuset_cpus_effective':cpuset,'memory_max_bytes':int(mem) if mem and mem.isdigit() else None}

def derive(raw):
    rows=raw['runs']; groups={}
    for row in rows:
        key=(row['layout'],row['method'],row['requested_threads'])
        groups[key]=row
    summary=[]
    for layout in LAYOUTS:
        for method in METHODS:
            for threads in THREADS:
                row=groups[(layout,method,threads)]
                ref=row['exact_reference']
                exact=sum(1 for x in row['sample_results'] if x==ref)
                summary.append({'layout':layout,'method':method,'threads':threads,'median_wall_ns':int(statistics.median(row['samples_wall_ns'])),'exact_repetitions':exact,'repetitions':len(row['sample_results']),'max_absolute_error':max(abs(x-ref) for x in row['sample_results']),'max_rss_kib':row['max_rss_kib']})
    ratios=[]
    for layout in LAYOUTS:
        for method in METHODS:
            cells={x['threads']:x for x in summary if x['layout']==layout and x['method']==method}
            ratios.append({'layout':layout,'method':method,'median_8_over_4':round(cells[8]['median_wall_ns']/cells[4]['median_wall_ns'],6)})
    return {'schema_version':1,'research_id':'NOEMA-2026-005','run_id':'run75-independent-kvm-openmp-2026-11-29','source_run':'Run73 protocol and exact C source','configuration_count':len(rows),'timed_reductions':sum(len(x['samples_wall_ns']) for x in rows),'summary':summary,'eight_over_four_ratios':ratios}

def run():
    src_sha=sha(SOURCE)
    runner_sha=sha(Path(__file__))
    with tempfile.TemporaryDirectory(prefix='noema005-run75-') as td:
        binary=Path(td)/'noema005_run75'
        cmd=['gcc',*FLAGS,str(SOURCE),'-lm','-o',str(binary)]
        subprocess.run(cmd,check=True,capture_output=True,text=True)
        binary_sha=sha(binary)
        configs=[(layout,method,threads) for layout in LAYOUTS for method in METHODS for threads in THREADS]
        random.Random(20261129).shuffle(configs)
        env=os.environ.copy(); env['OMP_DYNAMIC']='FALSE'; env['OMP_PROC_BIND']='FALSE'
        rows=[]
        for i,(layout,method,threads) in enumerate(configs,1):
            cp=subprocess.run([str(binary),method,layout,str(threads),str(N),str(REPETITIONS)],check=True,capture_output=True,text=True,env=env)
            row=json.loads(cp.stdout)
            if row['actual_threads']!=threads: raise RuntimeError(f'OpenMP team mismatch: {row}')
            if len(row['samples_wall_ns'])!=REPETITIONS or len(row['sample_results'])!=REPETITIONS: raise RuntimeError('sample count mismatch')
            if any(not isinstance(x,int) or x<=0 for x in row['samples_wall_ns']): raise RuntimeError('invalid timing')
            if any(not math.isfinite(x) for x in row['sample_results']): raise RuntimeError('non-finite result')
            rows.append(row)
            print(f'{i:02d}/40 {layout:10s} {method:12s} threads={threads} median_ns={int(statistics.median(row["samples_wall_ns"]))} exact={sum(x==row["exact_reference"] for x in row["sample_results"])}/20',flush=True)
        raw={'schema_version':1,'research_id':'NOEMA-2026-005','run_id':'run75-independent-kvm-openmp-2026-11-29','input_spec':{'n_binary64_values':N,'array_bytes':N*8,'methods':list(METHODS),'layouts':list(LAYOUTS),'requested_openmp_threads':list(THREADS),'warmup_repetitions_per_configuration':WARMUPS,'measured_repetitions_per_configuration':REPETITIONS,'configuration_order_seed':20261129,'interleaved_generator':'repeat [1e16, 1, -1e16, 1]','grouped_generator':'[1e16]^(n/4) ++ [1]^(n/4) ++ [-1e16]^(n/4) ++ [1]^(n/4)','analytic_exact_sum':N//2,'pairwise_leaf_size':256,'timed_region':'one complete OpenMP reduction call including team creation/join; excludes allocation, input generation, compilation, process startup and output','clock':'CLOCK_MONOTONIC_RAW'},'runs':rows,'environment':{'system':platform.system(),'release':platform.release(),'machine':platform.machine(),'processor':platform.processor(),'python':platform.python_version(),'compiler':subprocess.check_output(['gcc','--version'],text=True).splitlines()[0],'compiler_flags':list(FLAGS),'openmp_macro':'201511 (OpenMP 4.5)','lscpu':lscpu(),'visible_cpu_count':os.cpu_count(),'cpu_affinity':sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None,'cgroup':cgroup()}}
        raw_hashes=write_gzip(RAW,raw)
        derived=derive(raw); derived_hashes=write_gzip(DERIVED,derived)
        manifest={'schema_version':1,'research_id':'NOEMA-2026-005','run_id':raw['run_id'],'created_at_utc':datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),'source_path':'scripts/noema005_run73.c','runner_path':'scripts/run_noema005_run75.py','raw_path':'data/noema-005/raw/run75-independent-kvm-openmp-raw-2026-11-29.json.gz.base64','derived_path':'data/noema-005/run75-independent-kvm-openmp-derived-2026-11-29.json.gz.base64','artifact_encoding':'base64(gzip(canonical UTF-8 JSON))','source_sha256':src_sha,'runner_sha256':runner_sha,'binary_sha256':binary_sha,'raw_gzip_sha256':raw_hashes['gzip_sha256'],'raw_base64_sha256':raw_hashes['base64_sha256'],'raw_uncompressed_sha256':raw_hashes['uncompressed_sha256'],'derived_gzip_sha256':derived_hashes['gzip_sha256'],'derived_base64_sha256':derived_hashes['base64_sha256'],'derived_uncompressed_sha256':derived_hashes['uncompressed_sha256'],'compiler':raw['environment']['compiler'],'compiler_flags':list(FLAGS),'limitations':['One managed KVM virtualized container; not bare-metal and not a physical ARM64 result.','Five logical CPUs are visible while the cgroup quota is four CPU-equivalents; eight workers are oversubscribed relative to quota.','Synthetic cancellation fixtures only; no production dataset or scientific workload.','No CPU pinning, frequency locking, NUMA variation or hardware DRAM counters.','Timing includes OpenMP team creation/join; no steady-state persistent-team benchmark.','This is a second guest-reported CPU model, not proof of an independent physical host.']}
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_bytes(canonical_bytes(manifest))
        print('RAW_GZIP_SHA256',manifest['raw_gzip_sha256']); print('DERIVED_GZIP_SHA256',manifest['derived_gzip_sha256']); print('SOURCE_SHA256',src_sha); print('RUNNER_SHA256',runner_sha); print('BINARY_SHA256',binary_sha)
        print('RATIOS',json.dumps(derived['eight_over_four_ratios']))
        print('EXACT',json.dumps([{k:x[k] for k in ('layout','method','threads','exact_repetitions','repetitions')} for x in derived['summary'] if x['threads']==4]))

def check():
    manifest=json.loads(MANIFEST.read_text())
    raw=read_gzip(RAW)
    derived=read_gzip(DERIVED)
    assert manifest['source_sha256']==sha(SOURCE)
    assert manifest['runner_sha256']==sha(Path(__file__))
    assert manifest['raw_base64_sha256']==sha(RAW)
    assert manifest['raw_gzip_sha256']==gzip_sha(RAW)
    assert manifest['raw_uncompressed_sha256']==hashlib.sha256(canonical_bytes(raw)).hexdigest()
    assert manifest['derived_base64_sha256']==sha(DERIVED)
    assert manifest['derived_gzip_sha256']==gzip_sha(DERIVED)
    assert manifest['derived_uncompressed_sha256']==hashlib.sha256(canonical_bytes(derived)).hexdigest()
    assert derive(raw)==derived
    assert len(raw['runs'])==40 and derived['timed_reductions']==800
    assert all(r['actual_threads']==r['requested_threads'] for r in raw['runs'])
    print('FROZEN_REPRODUCTION_OK',manifest['run_id'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--check',action='store_true'); args=ap.parse_args()
    check() if args.check else run()
