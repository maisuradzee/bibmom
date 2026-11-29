#!/usr/bin/env python3
from __future__ import annotations
import argparse, gzip, hashlib, json, math, os, platform, statistics, subprocess, tempfile
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "noema005_run96_openmp.c"
FLAGS = ["-O3", "-std=c11", "-Wall", "-Wextra", "-Werror", "-fopenmp", "-ffp-contract=off", "-fno-fast-math"]
SOURCE_COMMIT = "8a428fd4b80f57f8946b8bcebe276fa1d9ae5a2a"
RUN_ID = "run96-local-openmp-x86_64-2026-11-29"
RESEARCH_ID = "NOEMA-2026-062"

def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def read(path: str) -> str | None:
    try: return Path(path).read_text().strip()
    except OSError: return None

def env_snapshot() -> dict:
    cpu_max = read("/sys/fs/cgroup/cpu.max")
    memory_max = read("/sys/fs/cgroup/memory.max")
    cpuset = read("/sys/fs/cgroup/cpuset.cpus.effective")
    quota = None
    if cpu_max and cpu_max != "max":
        q, p = cpu_max.split()
        if int(p): quota = int(q) / int(p)
    fields = {}
    try:
        for line in subprocess.check_output(["lscpu"], text=True).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                k = k.strip()
                if k in {"CPU(s)", "Model name", "Vendor ID", "Thread(s) per core", "Core(s) per socket", "Socket(s)", "NUMA node(s)", "Hypervisor vendor", "Virtualization type"}:
                    fields[k] = v.strip()
    except Exception: pass
    return {"system": platform.system(), "release": platform.release(), "machine": platform.machine(),
            "python": platform.python_version(), "compiler": subprocess.check_output(["gcc", "--version"], text=True).splitlines()[0],
            "lscpu": fields, "cgroup": {"cpu_max": cpu_max, "cpu_quota_equivalents": quota,
            "cpuset_cpus_effective": cpuset, "memory_max_bytes": int(memory_max) if memory_max and memory_max.isdigit() else None},
            "visible_cpu_count": os.cpu_count(), "host_identifier_persisted": False, "bare_metal_verified": False}

def median(values): return int(statistics.median(values))

def summarize(raw: dict, exact_reference: int) -> dict:
    rows=[]
    for layout in raw["layouts"]:
        for c in layout["cases"]:
            if c["actual_threads"] != c["requested_threads"]: raise ValueError("OpenMP thread count mismatch")
            if len(c["results"]) != raw["repetitions"] or len(c["wall_ns"]) != raw["repetitions"] or len(c["process_cpu_ns"]) != raw["repetitions"]:
                raise ValueError("sample count mismatch")
            if any(not isinstance(x, (int,float)) or not math.isfinite(x) for x in c["results"]): raise ValueError("non-finite result")
            correct=sum(float(x)==float(exact_reference) for x in c["results"])
            rows.append({"layout":layout["name"],"method":c["method"],"threads":c["requested_threads"],
                         "correct":correct,"total":len(c["results"]),"median_wall_ns":median(c["wall_ns"]),
                         "median_process_cpu_ns":median(c["process_cpu_ns"]),
                         "median_cpu_wall_ratio":round(statistics.median([a/b for a,b in zip(c["process_cpu_ns"],c["wall_ns"])]),4),
                         "effective_input_gib_s":round(raw["array_bytes"] / median(c["wall_ns"]) * 1e9 / (1024**3),4)})
    by={}
    for layout in raw["layouts"]:
        for method in ("naive","kahan","neumaier","long_double","pairwise"):
            one=next(x for x in rows if x["layout"]==layout["name"] and x["method"]==method and x["threads"]==1)
            four=next(x for x in rows if x["layout"]==layout["name"] and x["method"]==method and x["threads"]==4)
            by[f"{layout['name']}:{method}"]={"exact_runs":sum(x["correct"] for x in rows if x["layout"]==layout["name"] and x["method"]==method),
                "total_runs":sum(x["total"] for x in rows if x["layout"]==layout["name"] and x["method"]==method),
                "four_thread_speedup_vs_one_thread":round(one["median_wall_ns"]/four["median_wall_ns"],4)}
    return {"schema_version":1,"research_id":RESEARCH_ID,"run_id":RUN_ID,"source_commit":SOURCE_COMMIT,
            "total_configurations":len(rows),"total_measurements":sum(x["total"] for x in rows),
            "exact_reference":exact_reference,"by_layout_method":by,"configuration_summaries":rows,
            "limitations":["Single managed Linux container; not bare-metal or independent physical-host replication.",
            "CPU quota is four CPU-equivalents; timings include OpenMP team creation and join.",
            "Synthetic cancellation patterns only; no representative production workload.",
            "Effective input throughput is not hardware DRAM bandwidth; no hardware performance counters were available.",
            "The analytic exact reference is independently checked with Python Fraction, but no MPFR run was available.",
            "Long double precision is ABI-dependent; results are not portable exactness guarantees."]}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--out",type=Path,default=ROOT); a=ap.parse_args()
    compiler="gcc"
    with tempfile.TemporaryDirectory(prefix="noema005-run96-") as td:
        binary=Path(td)/"noema005_run96"
        subprocess.run([compiler,*FLAGS,str(SOURCE),"-lm","-o",str(binary)],check=True,capture_output=True,text=True)
        binary_sha=sha(binary.read_bytes())
        env=os.environ.copy(); env.update({"OMP_DYNAMIC":"FALSE","OMP_PROC_BIND":"FALSE"})
        cp=subprocess.run([str(binary)],check=True,capture_output=True,text=True,env=env)
        raw=json.loads(cp.stdout)
    n=raw["n"]
    exact_fraction=(Fraction.from_float(1e16)+Fraction.from_float(1.0)+Fraction.from_float(-1e16)+Fraction.from_float(1.0))*(n//4)
    if exact_fraction.denominator != 1 or int(exact_fraction) != n//2: raise ValueError("exact oracle mismatch")
    exact=int(exact_fraction)
    for layout in raw["layouts"]:
        if int(layout["exact_reference"]) != exact: raise ValueError("C and Python exact references differ")
    raw.update({"research_id":RESEARCH_ID,"experiment_id":"NOEMA-2026-005-OPENMP-LOCAL-003",
                "run_id":RUN_ID,"source_commit":SOURCE_COMMIT,"environment":env_snapshot(),
                "compiler_flags":FLAGS,"binary_sha256":binary_sha,
                "input_spec":{"array_bytes":raw["array_bytes"],"layouts":["interleaved:[1e16,1,-1e16,1] repeated","grouped:[1e16]^(N/4),[1]^(N/4),[-1e16]^(N/4),[1]^(N/4)"],
                "methods":["naive","kahan","neumaier","long_double","pairwise"],"threads":[1,2,4],"warmups":raw["warmups"],"repetitions":raw["repetitions"],"pairwise_leaf_size":raw["leaf_size"],"exact_sum":"N/2, verified by Python fractions.Fraction"},
                "started_at_utc":datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")})
    raw_bytes=(json.dumps(raw,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
    summary=summarize(raw,exact)
    summary_bytes=(json.dumps(summary,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
    manifest={"schema_version":1,"research_id":RESEARCH_ID,"run_id":RUN_ID,"source_commit":SOURCE_COMMIT,
              "source_path":"scripts/noema005_run96_openmp.c","runner_path":"scripts/run_noema005_run96.py",
              "source_sha256":sha(SOURCE.read_bytes()),"runner_sha256":sha(Path(__file__).read_bytes()),
              "binary_sha256":binary_sha,"raw_path":"data/noema-005/run96-openmp-raw-2026-11-29.json.gz",
              "raw_sha256":sha(gzip.compress(raw_bytes,compresslevel=9,mtime=0)),"raw_uncompressed_sha256":sha(raw_bytes),"summary_path":"data/noema-005/run96-openmp-summary-2026-11-29.json",
              "summary_sha256":sha(summary_bytes),"exact_reference_fraction":"16777216/1",
              "exact_reference_method":"Python fractions.Fraction over exact binary64 inputs; closed-form count N/2",
              "created_at_utc":datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z"),
              "environment":raw["environment"],"compiler_flags":FLAGS,"limitations":summary["limitations"]}
    (a.out/"run96-openmp-raw-2026-11-29.json.gz").write_bytes(gzip.compress(raw_bytes,compresslevel=9,mtime=0))
    (a.out/"run96-openmp-summary-2026-11-29.json").write_bytes(summary_bytes)
    (a.out/"run96-openmp-manifest-2026-11-29.json").write_text(json.dumps(manifest,sort_keys=True,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"raw_sha256":manifest["raw_sha256"],"summary_sha256":manifest["summary_sha256"],"manifest":manifest,"summary":summary},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
