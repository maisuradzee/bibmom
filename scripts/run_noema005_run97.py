#!/usr/bin/env python3
from __future__ import annotations
import argparse, gzip, hashlib, json, os, platform, subprocess, tempfile
from pathlib import Path
from typing import Any
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "noema005_run97_kahan_state_openmp.c"
DATA = ROOT / "data" / "noema-005"
SOURCE_COMMIT = "b2c0a1a725badd7abfc9729c060879b4a8e99ef2"
FLAGS = ["-O3", "-std=c11", "-Wall", "-Wextra", "-Werror", "-fopenmp", "-ffp-contract=off", "-fno-fast-math"]
def sha(data: bytes) -> str: return hashlib.sha256(data).hexdigest()
def read_first(path: str) -> str | None:
    try: return Path(path).read_text().strip()
    except OSError: return None
def environment(compiler: str) -> dict[str, Any]:
    cpu_model = None
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"): cpu_model = line.split(":",1)[1].strip(); break
    except OSError: pass
    return {"system":platform.system(),"release":platform.release(),"machine":platform.machine(),"python":platform.python_version(),"compiler":compiler,"visible_cpu_count":os.cpu_count(),"guest_reported_cpu_model":cpu_model,"hypervisor_context":"KVM reported by the guest environment; physical host identity not verified","cgroup_cpu_max":read_first("/sys/fs/cgroup/cpu.max"),"cgroup_memory_max_bytes":read_first("/sys/fs/cgroup/memory.max"),"host_identifier_persisted":False,"bare_metal_verified":False}
def main() -> None:
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,default=DATA);args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    compiler=subprocess.check_output(["gcc","--version"],text=True).splitlines()[0]
    with tempfile.TemporaryDirectory(prefix="noema-run97-") as td:
        binary=Path(td)/"run97";subprocess.run(["gcc",*FLAGS,str(SOURCE),"-o",str(binary)],check=True);binary_bytes=binary.read_bytes();completed=subprocess.run([str(binary)],check=True,capture_output=True,text=True)
    raw=json.loads(completed.stdout);raw["research_id"]="NOEMA-2026-064";raw["source_commit"]=SOURCE_COMMIT;raw["environment"]=environment(compiler);raw["compiler_flags"]=FLAGS
    raw_bytes=(json.dumps(raw,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode();compressed=gzip.compress(raw_bytes,compresslevel=9,mtime=0)
    raw_path=args.out/"run97-kahan-state-raw-2026-11-29.json.gz";raw_path.write_bytes(compressed)
    import sys;sys.path.insert(0,str(Path(__file__).resolve().parent));from reproduce_noema005_run97 import summarize
    summary=summarize(raw);summary_bytes=(json.dumps(summary,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    summary_path=args.out/"run97-kahan-state-summary-2026-11-29.json";summary_path.write_bytes(summary_bytes)
    manifest={"schema_version":1,"research_id":"NOEMA-2026-064","run_id":raw["run_id"],"source_commit":SOURCE_COMMIT,"source_path":"scripts/noema005_run97_kahan_state_openmp.c","runner_path":"scripts/run_noema005_run97.py","source_sha256":sha(SOURCE.read_bytes()),"runner_sha256":sha(Path(__file__).read_bytes()),"binary_sha256":sha(binary_bytes),"raw_path":raw_path.name,"raw_sha256":sha(compressed),"raw_uncompressed_sha256":sha(raw_bytes),"summary_path":summary_path.name,"summary_sha256":sha(summary_bytes),"exact_reference_fraction":f"{raw['n']//2}/1","exact_reference_method":"Python fractions.Fraction over the exact binary64 fixture values; closed-form N/2 cross-check","compiler_flags":FLAGS,"environment":raw["environment"],"limitations":["64 MiB synthetic cancellation fixtures only; this run is an algorithm comparison, not a production workload.","One managed KVM guest only; physical host and bare-metal status are not verified.","Timings include OpenMP team creation and join; no CPU pinning, NUMA controls or hardware counters were available.","No DRAM bandwidth, independent physical-host replication, MPFR result or external review is claimed."]}
    (args.out/"run97-kahan-state-manifest-2026-11-29.json").write_text(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
    print(json.dumps({"status":"CAPTURED_AND_SUMMARIZED","measurements":summary["measurements"],"configurations":summary["configurations"],"exact":summary["aggregate_by_method"]},indent=2))
if __name__=="__main__": main()
