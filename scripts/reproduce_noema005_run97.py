#!/usr/bin/env python3
from __future__ import annotations
import argparse,gzip,hashlib,json,math,statistics
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"noema-005"
METHODS=("naive","kahan_scalar","kahan_state_kahan_merge","kahan_state_neumaier_merge","neumaier_state","long_double","pairwise")
LAYOUTS=("interleaved","grouped")
THREADS=(1,2,4)
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def exact_reference(n:int)->int:
    # The fixture is a repetition of a four-value cancellation block.
    # Reject malformed lengths instead of silently flooring n/4.
    if not isinstance(n,int) or isinstance(n,bool) or n<=0 or n%4:
        raise ValueError("fixture length must be a positive integer divisible by four")
    q=n//4
    v=q*sum((Fraction.from_float(x) for x in (1e16,1.0,-1e16,1.0)),Fraction(0))
    if v.denominator!=1 or int(v)!=n//2:raise ValueError("Fraction oracle mismatch")
    return int(v)
def summarize(raw):
    ref=exact_reference(raw["n"]);rows=[]
    for layout in raw["layouts"]:
        if int(layout["exact_reference"])!=ref or len(layout["cases"])!=21:raise ValueError("layout/case mismatch")
        for c in layout["cases"]:
            reps=raw["repetitions"]
            if c["method"] not in METHODS or c["requested_threads"] not in THREADS or c["actual_threads"]!=c["requested_threads"]:raise ValueError("method/thread mismatch")
            if any(len(c[k])!=reps for k in ("wall_ns","process_cpu_ns","results")):raise ValueError("sample count mismatch")
            if any(not isinstance(v,int) or v<=0 for v in c["wall_ns"]+c["process_cpu_ns"]) or any(not math.isfinite(v) for v in c["results"]):raise ValueError("invalid raw sample")
            rows.append({"layout":layout["name"],"method":c["method"],"threads":c["requested_threads"],"exact_matches":sum(float(v)==float(ref) for v in c["results"]),"total":reps,"median_wall_ms":round(statistics.median(c["wall_ns"])/1_000_000,3)})
    if len(rows)!=42 or len({(r["layout"],r["method"],r["threads"]) for r in rows})!=42:raise ValueError("configuration count mismatch")
    agg={m:{"exact_matches":sum(r["exact_matches"] for r in rows if r["method"]==m),"total":sum(r["total"] for r in rows if r["method"]==m)} for m in METHODS}
    timing={l:{m:{str(t):next(r["median_wall_ms"] for r in rows if r["layout"]==l and r["method"]==m and r["threads"]==t) for t in THREADS} for m in METHODS} for l in LAYOUTS}
    return {"schema_version":1,"research_id":"NOEMA-2026-064","run_id":raw["run_id"],"source_commit":raw["source_commit"],"array_bytes":raw["array_bytes"],"n":raw["n"],"exact_reference":ref,"configurations":42,"measurements":sum(r["total"] for r in rows),"aggregate_by_method":agg,"timing_medians_ms":timing,"key_comparisons":{"kahan_state_kahan_merge_interleaved":{"exact_matches":sum(r["exact_matches"] for r in rows if r["method"]=="kahan_state_kahan_merge" and r["layout"]=="interleaved"),"total":sum(r["total"] for r in rows if r["method"]=="kahan_state_kahan_merge" and r["layout"]=="interleaved")},"kahan_state_neumaier_merge_grouped":{"exact_matches":sum(r["exact_matches"] for r in rows if r["method"]=="kahan_state_neumaier_merge" and r["layout"]=="grouped"),"total":sum(r["total"] for r in rows if r["method"]=="kahan_state_neumaier_merge" and r["layout"]=="grouped")},"neumaier_state_all":{"exact_matches":agg["neumaier_state"]["exact_matches"],"total":agg["neumaier_state"]["total"]}},"limitations":["64 MiB synthetic cancellation fixtures only; not a representative production workload.","Single managed KVM guest; physical host and bare-metal status are not verified.","Timings include OpenMP team creation/join; no CPU pinning, NUMA control or hardware counters.","The exact oracle is Python Fraction over exact binary64 fixture values; no MPFR run was available.","The result compares specific Kahan state-merge variants; it does not prove all Kahan merge schemes fail.","No independent physical-host replication or external numerical review is claimed."]}
def load_raw(root=ROOT):
    d=root/"data"/"noema-005";m=json.loads((d/"run97-kahan-state-manifest-2026-11-29.json").read_text());z=(d/m["raw_path"]).read_bytes()
    if sha(z)!=m["raw_sha256"]:raise ValueError("compressed raw SHA mismatch")
    b=gzip.decompress(z)
    if sha(b)!=m["raw_uncompressed_sha256"]:raise ValueError("uncompressed raw SHA mismatch")
    return json.loads(b)
def reproduce(root=ROOT):
    d=root/"data"/"noema-005";m=json.loads((d/"run97-kahan-state-manifest-2026-11-29.json").read_text());raw=load_raw(root)
    if sha((root/m["source_path"]).read_bytes())!=m["source_sha256"]:raise ValueError("source SHA mismatch")
    if sha((root/m["runner_path"]).read_bytes())!=m["runner_sha256"]:raise ValueError("runner SHA mismatch")
    p=d/m["summary_path"];b=p.read_bytes()
    if sha(b)!=m["summary_sha256"]:raise ValueError("summary SHA mismatch")
    result=summarize(raw)
    frozen=json.loads(b)
    if frozen!=result:
        differences={k:{"frozen":frozen.get(k),"reproduced":result.get(k)} for k in sorted(set(frozen)|set(result)) if frozen.get(k)!=result.get(k)}
        raise ValueError("frozen summary does not reproduce: "+json.dumps(differences,sort_keys=True))
    return result
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--root",type=Path,default=ROOT);a=ap.parse_args();r=reproduce(a.root)
    print(json.dumps({"status":"PASS","configurations":r["configurations"],"measurements":r["measurements"],"aggregate_by_method":r["aggregate_by_method"]},indent=2))
if __name__=="__main__":main()
