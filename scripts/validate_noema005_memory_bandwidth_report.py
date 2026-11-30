#!/usr/bin/env python3
"""Validate NOEMA-005 memory-backed benchmark reports."""
from __future__ import annotations
import argparse,json,math
from pathlib import Path
from typing import Any
METHODS=("serial_naive","serial_long_double","serial_neumaier","openmp_naive_partials","openmp_long_double","openmp_neumaier_state")

def validate_worker_cpu_metrics(item:dict[str,Any], repetitions:int)->None:
    keys=("worker_cpu_clock","worker_cpu_clock_available","worker_cpu_scope",
          "worker_cpu_sum_samples_ns","worker_cpu_min_samples_ns","worker_cpu_max_samples_ns")
    present=[key in item for key in keys]
    if not any(present):
        return
    if not all(present):
        raise ValueError("worker-local CPU timing fields are incomplete")
    if type(item["worker_cpu_clock_available"]) is not bool:
        raise ValueError("worker_cpu_clock_available must be boolean")
    if item["worker_cpu_clock"] not in ("CLOCK_THREAD_CPUTIME_ID","unavailable"):
        raise ValueError("unexpected worker CPU clock")
    expected_scope="serial reduction loop or per-thread OpenMP loop body; excludes team creation, end barrier and serial merge"
    if item["worker_cpu_scope"]!=expected_scope:
        raise ValueError("worker CPU timing scope changed")
    arrays=[item[key] for key in keys[3:]]
    if any(not isinstance(values,list) or len(values)!=repetitions for values in arrays):
        raise ValueError("worker CPU timing arrays must match measured repetitions")
    if not item["worker_cpu_clock_available"]:
        if any(value is not None for values in arrays for value in values):
            raise ValueError("unavailable worker CPU clock must not emit numeric samples")
        return
    if item["worker_cpu_clock"]!="CLOCK_THREAD_CPUTIME_ID":
        raise ValueError("available worker CPU samples require CLOCK_THREAD_CPUTIME_ID")
    sums,mins,maxs=arrays
    for total,minimum,maximum in zip(sums,mins,maxs):
        values=(total,minimum,maximum)
        if any(isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0 for value in values):
            raise ValueError("worker CPU samples must be finite and non-negative")
        if minimum>maximum or maximum>total+1e-6:
            raise ValueError("worker CPU sum/min/max ordering is inconsistent")


def validate_cpu_capacity_metadata(value:dict[str,Any])->None:
    required={"status","cgroup_v2_status","launcher_thread_affinity_cpu_count",
              "cpuset_effective_cpu_count","launcher_thread_cpuset_intersection_count",
              "finite_cpu_quota_ancestor_count","quota_core_equivalent_upper_bound",
              "visible_cgroup_cpu_capacity_upper_bound","outer_ancestors_may_be_hidden",
              "capacity_basis","parse_warning","privacy"}
    if not isinstance(value,dict) or set(value)!=required:
        raise ValueError("CPU capacity metadata fields are missing or unexpected")
    if value["status"] not in ("available","partial"):
        raise ValueError("CPU capacity status is invalid")
    if value["cgroup_v2_status"] not in ("available","cgroup_v2_mount_not_found","unified_membership_not_found","membership_outside_visible_mount","not_found"):
        raise ValueError("cgroup v2 status is invalid")
    for key in ("launcher_thread_affinity_cpu_count","cpuset_effective_cpu_count","launcher_thread_cpuset_intersection_count"):
        number=value[key]
        if number is not None and (type(number)is not int or number<0):
            raise ValueError(f"{key} must be a non-negative integer or null")
    count=value["finite_cpu_quota_ancestor_count"]
    if type(count)is not int or count<0:
        raise ValueError("finite_cpu_quota_ancestor_count must be non-negative")
    for key in ("quota_core_equivalent_upper_bound","visible_cgroup_cpu_capacity_upper_bound"):
        number=value[key]
        if number is not None and (isinstance(number,bool) or not isinstance(number,(int,float)) or not math.isfinite(number) or number<0):
            raise ValueError(f"{key} must be finite and non-negative or null")
    if value["visible_cgroup_cpu_capacity_upper_bound"] is not None and value["status"]!="available" and not value["parse_warning"]:
        raise ValueError("available cgroup capacity must use available status unless a parse warning exists")
    if value["outer_ancestors_may_be_hidden"] is not True:
        raise ValueError("visible cgroup diagnostics must disclose potentially hidden outer ancestors")
    if not isinstance(value["capacity_basis"],str) or "visible-mount" not in value["capacity_basis"]:
        raise ValueError("CPU capacity basis must disclose visible-mount scope")
    if type(value["parse_warning"]) is not bool:
        raise ValueError("parse_warning must be boolean")
    privacy=value["privacy"]
    if not isinstance(privacy,dict) or set(privacy)!={"cpu_ids_included","cgroup_paths_included","mountinfo_included"} or any(item is not False for item in privacy.values()):
        raise ValueError("CPU capacity metadata must exclude raw CPU IDs, cgroup paths and mountinfo")
    cpuset=value["cpuset_effective_cpu_count"]
    quota=value["quota_core_equivalent_upper_bound"]
    expected=min(x for x in (cpuset,quota) if x is not None) if cpuset is not None or quota is not None else None
    actual=value["visible_cgroup_cpu_capacity_upper_bound"]
    if expected is None:
        if actual is not None:
            raise ValueError("visible cgroup capacity cannot be inferred without cpuset or quota metadata")
    elif actual is None or not math.isclose(float(actual),float(expected),rel_tol=0,abs_tol=1e-9):
        raise ValueError("visible cgroup capacity does not reproduce from cpuset and quota bounds")

def validate_privacy_safe_provenance(provenance:dict[str,Any])->None:
    forbidden={"cgroup_cpuset_cpus","cgroup_cpu_max","shared_cpu_list","cpu_views","cache_id","cache_topology_root","mountinfo","cgroup_path","raw_cgroup_path","process_id","thread_id","pid","tid"}
    def walk(value:Any)->None:
        if isinstance(value,dict):
            for key,child in value.items():
                if key in forbidden:
                    raise ValueError(f"privacy-sensitive provenance field must not be serialized: {key}")
                walk(child)
        elif isinstance(value,list):
            for child in value: walk(child)
    walk(provenance)
    entries=provenance.get("cache_hierarchy")
    if entries is not None:
        if not isinstance(entries,list): raise ValueError("sanitized cache hierarchy must be a list")
        for entry in entries:
            if not isinstance(entry,dict) or set(entry)!={"level","type","size","view_count"}:
                raise ValueError("cache hierarchy must contain only aggregate, identifier-free fields")
    reported=provenance.get("reported_l3_cache")
    if isinstance(reported,dict):
        allowed={"status","level","type","size","view_count","entries"}
        if not set(reported).issubset(allowed): raise ValueError("reported L3 cache contains unexpected topology fields")
        for entry in reported.get("entries",[]):
            if not isinstance(entry,dict) or set(entry)!={"level","type","size","view_count"}:
                raise ValueError("reported L3 cache entries must be aggregate-only")

def median(values:list[float])->float:
    ordered=sorted(values);mid=len(ordered)//2
    return ordered[mid] if len(ordered)%2 else (ordered[mid-1]+ordered[mid])/2.0
def validate_report(report:dict[str,Any])->None:
    window_relation=report.get("process_cpu_window_relation")
    if window_relation is not None:
        if window_relation!="nested_inside_wall_window" or report.get("process_cpu_clock")!="CLOCK_PROCESS_CPUTIME_ID":
            raise ValueError("process CPU clock window must be nested inside wall timing and use CLOCK_PROCESS_CPUTIME_ID")
    if report.get("study_id")!="NOEMA-2026-005" or report.get("experiment_id") not in ("NOEMA-2026-005-MEMORY-001","NOEMA-2026-005-MEMORY-003"): raise ValueError("unexpected study or experiment ID")
    if report.get("status")!="synthetic_memory_backed_reduction": raise ValueError("unexpected report status")
    source=report.get("input",{});repeat=source.get("repeat_count")
    if type(repeat)is not int or repeat<8 or repeat%8: raise ValueError("repeat_count must be a positive multiple of 8")
    size=repeat*3*8
    if source.get("elements")!=repeat*3 or source.get("bytes")!=size or source.get("exact_sum")!=repeat: raise ValueError("input dimensions or exact sum are inconsistent")
    if source.get("pattern")!=["2^53","1","-2^53"]: raise ValueError("input pattern changed")
    workers=report.get("workers")
    if workers!=[1,2,4,8]: raise ValueError("worker matrix changed")
    reps=report.get("repetitions")
    if type(reps)is not int or reps<1 or report.get("warmups")!=1: raise ValueError("repetition metadata is invalid")
    cases=report.get("cases")
    if not isinstance(cases,list) or len(cases)!=15 or report.get("cases_expected")!=15: raise ValueError("case matrix must contain 15 entries")
    indexed={}
    reproduced_medians={}
    for item in cases:
        key=(item.get("method"),item.get("requested_workers"))
        if key in indexed or key[0] not in METHODS: raise ValueError("unknown or duplicate case")
        indexed[key]=item; expected=1 if key[0].startswith("serial_") else key[1]
        if item.get("actual_threads_min")!=expected or item.get("actual_threads_max")!=expected: raise ValueError("actual thread count mismatch")
        if item.get("bytes_read_per_run")!=size: raise ValueError("bytes_read_per_run differs from input buffer size")
        correct=item.get("correct_runs")
        if type(correct)is not int or correct<0 or correct>reps: raise ValueError("correct_runs outside repetition range")
        naive=key[0] in ("serial_naive","openmp_naive_partials")
        if naive and correct!=0: raise ValueError("naive method unexpectedly matched cancellation reference")
        if not naive and correct!=reps: raise ValueError("long-double/Neumaier method failed frozen exact reference")
        wall=item.get("wall_samples_ns");cpu=item.get("process_cpu_samples_ns")
        if not isinstance(wall,list) or not isinstance(cpu,list) or len(wall)!=reps or len(cpu)!=reps: raise ValueError("raw timing samples incomplete")
        if any(not isinstance(x,(int,float)) or not math.isfinite(x) or x<=0 for x in wall+cpu): raise ValueError("timing samples must be finite and positive")
        mw,mc=median(wall),median(cpu)
        reproduced_medians[key]=mw
        if not math.isclose(item.get("median_wall_ns",0),mw,rel_tol=0,abs_tol=1): raise ValueError("wall median does not reproduce")
        if not math.isclose(item.get("median_process_cpu_ns",0),mc,rel_tol=0,abs_tol=1): raise ValueError("CPU median does not reproduce")
        if not math.isclose(item.get("effective_read_gb_s",0),size/mw,rel_tol=1e-6): raise ValueError("effective throughput does not reproduce")
    if len(indexed)!=15: raise ValueError("incomplete method/worker matrix")
    for m in METHODS[:3]:
        if (m,1) not in indexed: raise ValueError("missing serial baseline")
    for w in workers:
        for m,b in (("openmp_naive_partials","serial_naive"),("openmp_long_double","serial_long_double"),("openmp_neumaier_state","serial_neumaier")):
            case=indexed.get((m,w))
            if case is None: raise ValueError("missing OpenMP case")
            expected=reproduced_medians[(b,1)]/reproduced_medians[(m,w)]
            if not math.isclose(case.get("speedup_vs_matching_serial",0),expected,rel_tol=1e-6):
                raise ValueError(f"speedup does not reproduce from raw samples for {m}@{w}: reported={case.get('speedup_vs_matching_serial')} expected={expected}")
    for item in cases:
        validate_worker_cpu_metrics(item,reps)
    provenance=report.get("provenance",{})
    if "cpu_capacity" in provenance:
        validate_cpu_capacity_metadata(provenance["cpu_capacity"])
        validate_privacy_safe_provenance(provenance)
    head=provenance.get("tested_head_sha")
    if not isinstance(head,str) or len(head)!=40 or any(ch not in "0123456789abcdef" for ch in head): raise ValueError("exact tested head SHA provenance missing")
    digest=provenance.get("source_sha256")
    if not isinstance(digest,str) or len(digest)!=64 or any(ch not in "0123456789abcdef" for ch in digest): raise ValueError("source SHA-256 provenance missing")
def main()->int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    validate_report(json.loads(a.report.read_text(encoding="utf-8")));print("PASS: NOEMA-005 memory-backed report validated (15 cases)");return 0
if __name__=="__main__": raise SystemExit(main())
