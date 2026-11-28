from __future__ import annotations
import gzip,hashlib,json,statistics
from collections import defaultdict
from pathlib import Path
from jsonschema import Draft202012Validator,FormatChecker
ROOT=Path(__file__).resolve().parents[1]
RAW_SCHEMA=ROOT/"data/noema-005/run71-resident-array-raw.schema.json"
MANIFEST_SCHEMA=ROOT/"data/noema-005/run71-resident-array-manifest.schema.json"
SOURCE=ROOT/"scripts/noema005_run71_resident_array.c"
RUNNER=ROOT/"scripts/run_noema005_run71_resident_array.py"
def _pairs(pairs):
 d={}
 for k,v in pairs:
  if k in d: raise ValueError(f"duplicate JSON key: {k}")
  d[k]=v
 return d
def _load(b):
 x=json.loads(b.decode("utf-8"),object_pairs_hook=_pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
 if not isinstance(x,dict): raise ValueError("JSON root must be object")
 return x
def _schema(x,p):
 s=json.loads(p.read_text(encoding="utf-8")); Draft202012Validator.check_schema(s)
 e=list(Draft202012Validator(s,format_checker=FormatChecker()).iter_errors(x))
 if e: raise ValueError(f"schema validation: {e[0].message}")
def verify_report(raw_path:Path,manifest_path:Path,source_path:Path=SOURCE,runner_path:Path=RUNNER):
 cb=raw_path.read_bytes(); m=_load(manifest_path.read_bytes())
 if hashlib.sha256(cb).hexdigest()!=m["raw_sha256"] or len(cb)!=m["raw_byte_length"]: raise ValueError("raw compressed digest/length mismatch")
 rb=gzip.decompress(cb)
 if hashlib.sha256(rb).hexdigest()!=m["raw_uncompressed_sha256"] or len(rb)!=m["raw_uncompressed_byte_length"]: raise ValueError("raw uncompressed digest/length mismatch")
 r=_load(rb); _schema(r,RAW_SCHEMA); _schema(m,MANIFEST_SCHEMA)
 if hashlib.sha256(source_path.read_bytes()).hexdigest()!=m["source_sha256"]: raise ValueError("source digest mismatch")
 if hashlib.sha256(runner_path.read_bytes()).hexdigest()!=m["runner_sha256"]: raise ValueError("runner digest mismatch")
 spec=json.dumps(r["input_spec"],sort_keys=True,separators=(",",":")).encode()
 sh=hashlib.sha256(spec).hexdigest()
 if sh!=r["input_spec_sha256"] or sh!=m["input_spec_sha256"]: raise ValueError("input spec digest mismatch")
 if r["source_sha256"]!=m["source_sha256"]: raise ValueError("report source digest mismatch")
 ref=r["exact_reference_sum"]
 if r["array_elements"]%4 or ref!=2*(r["array_elements"]//4): raise ValueError("exact reference formula mismatch")
 groups=defaultdict(list); expected=set()
 for layout in (0,1):
  for method in r["methods"]:
   for workers in ((1,) if method.startswith("serial_") else (1,2,4,8)): expected.add((layout,method,workers))
 for run in r["runs"]:
  key=(run["layout"],run["method"],run["requested_workers"]); groups[key].append(run)
  if run["actual_workers"]!=run["requested_workers"]: raise ValueError("actual/requested worker mismatch")
  if run["wall_ns"]<=0 or run["process_cpu_ns"]<=0: raise ValueError("non-positive timing")
  if len(run["workers"])!=run["actual_workers"]: raise ValueError("worker timing count mismatch")
  tids=[w["tid"] for w in run["workers"]]
  if len(tids)!=len(set(tids)) or any(w["cpu_ns"]<=0 for w in run["workers"]): raise ValueError("thread identity/timing mismatch")
  if run["exact"]!=(run["result"]==ref): raise ValueError("exact flag mismatch")
  if "naive" in run["method"] and run["exact"]: raise ValueError("naive result unexpectedly exact")
  if "neumaier" in run["method"] and not run["exact"]: raise ValueError("Neumaier result not exact")
 if set(groups)!=expected: raise ValueError("missing or unexpected configurations")
 summaries=[]
 for key in sorted(expected):
  samples=groups[key]
  if len(samples)!=r["measured_repetitions"] or {x["replicate"] for x in samples}!=set(range(r["measured_repetitions"])): raise ValueError("repetition matrix mismatch")
  summaries.append({"layout":key[0],"method":key[1],"requested_workers":key[2],"actual_workers":key[2],"sample_count":len(samples),"median_wall_ns":int(statistics.median(x["wall_ns"] for x in samples)),"exact_runs":sum(x["exact"] for x in samples)})
 naive=[x for x in r["runs"] if "naive" in x["method"]]; comp=[x for x in r["runs"] if "neumaier" in x["method"]]
 rss=max(x["max_rss_kib"] for x in r["runs"])
 checks={"measured_run_count":len(r["runs"]),"unique_configuration_count":len(expected),"exact_naive_runs":sum(x["exact"] for x in naive),"naive_run_count":len(naive),"exact_neumaier_runs":sum(x["exact"] for x in comp),"neumaier_run_count":len(comp),"max_rss_kib":rss,"summary":summaries}
 for k,v in checks.items():
  if m[k]!=v: raise ValueError(f"manifest derived field mismatch: {k}")
 return {"run_count":len(r["runs"]),"configuration_count":len(expected),"naive_exact":sum(x["exact"] for x in naive),"naive_total":len(naive),"neumaier_exact":sum(x["exact"] for x in comp),"neumaier_total":len(comp),"max_rss_kib":rss,"summary":summaries}
if __name__=="__main__":
 import argparse
 p=argparse.ArgumentParser(); p.add_argument("raw",type=Path); p.add_argument("manifest",type=Path); a=p.parse_args()
 print(json.dumps(verify_report(a.raw,a.manifest),sort_keys=True))
