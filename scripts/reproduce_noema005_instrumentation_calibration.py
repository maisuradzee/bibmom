#!/usr/bin/env python3
"""Verify and reproduce summary statistics from the compact frozen Run128 artifact."""
import base64,gzip,hashlib,json,math,statistics
from pathlib import Path
from jsonschema import Draft202012Validator,FormatChecker
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/noema-005"
ARTIFACT=DATA/"instrumentation-calibration-run128-2026-11-30.compact.json.gz.b64"
MANIFEST=DATA/"instrumentation-calibration-run128-2026-11-30.manifest.json"
SCHEMA=DATA/"instrumentation-calibration-run128-2026-11-30.compact.schema.json"
SOURCE=ROOT/"data/noema-005/frozen-sources/run128/noema005_instrumentation_calibration.c"
RUNNER=ROOT/"data/noema-005/frozen-sources/run128/run_noema005_instrumentation_calibration.py"
def sha256(b): return hashlib.sha256(b).hexdigest()
def load_report():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    compressed=base64.b64decode(ARTIFACT.read_text(encoding="ascii").strip(),validate=True)
    if sha256(compressed)!=m["gzip_sha256"]: raise ValueError("compressed artifact SHA-256 mismatch")
    raw=gzip.decompress(compressed)
    if sha256(raw)!=m["redacted_report_sha256"]: raise ValueError("redacted report SHA-256 mismatch")
    if sha256(SOURCE.read_bytes())!=m["source_sha256"]: raise ValueError("C source SHA-256 mismatch")
    runner_sha=sha256(RUNNER.read_bytes())
    if runner_sha!=m["public_runner_sha256"]: raise ValueError(f"public runner SHA-256 mismatch: expected {m['public_runner_sha256']}, got {runner_sha}")
    report=json.loads(raw); schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema); Draft202012Validator(schema,format_checker=FormatChecker()).validate(report)
    return report
def reproduce_summary(report):
    out=[]
    for policy in ("ACTIVE","PASSIVE"):
        for threads in (2,4):
            g=[r for r in report["pairs"] if r["policy_requested"]==policy and r["threads"]==threads]
            if len(g)!=12: raise ValueError(f"expected 12 pairs for {policy}/{threads}, got {len(g)}")
            w=[r["instrumented"]["wall_ns"]/r["unmodified"]["wall_ns"] for r in g]
            c=[r["instrumented"]["process_cpu_ns"]/r["unmodified"]["process_cpu_ns"] for r in g]
            out.append({"policy_requested":policy,"threads":threads,"pairs":len(g),"wall_ratio_median":statistics.median(w),"wall_ratio_min":min(w),"wall_ratio_max":max(w),"process_cpu_ratio_median":statistics.median(c),"process_cpu_ratio_min":min(c),"process_cpu_ratio_max":max(c),"all_correct":all(r["instrumented"]["correct"] and r["unmodified"]["correct"] for r in g)})
    return out
def verify():
    r=load_report(); actual=reproduce_summary(r)
    for e,a in zip(r["summary"],actual,strict=True):
        for k,v in a.items():
            if isinstance(v,float):
                if not math.isclose(e[k],v,rel_tol=1e-12,abs_tol=1e-12): raise ValueError(f"summary mismatch: {k}")
            elif e[k]!=v: raise ValueError(f"summary mismatch: {k}")
    return {"experiment_id":r["experiment_id"],"pairs":len(r["pairs"]),"summary":actual,"status":"reproduced"}
if __name__=="__main__": print(json.dumps(verify(),indent=2,sort_keys=True))
