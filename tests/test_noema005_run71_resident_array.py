from __future__ import annotations
import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from verify_noema005_run71_resident_array import verify_report
RAW=ROOT/"data/noema-005/raw/run71-resident-array-raw-2026-11-29.json.gz"
MANIFEST=ROOT/"data/noema-005/run71-resident-array-manifest-2026-11-29.json"
class Run71FrozenEvidenceTests(unittest.TestCase):
 def test_frozen_report(self):
  r=verify_report(RAW,MANIFEST)
  self.assertEqual(r["run_count"],200); self.assertEqual(r["configuration_count"],20)
  self.assertEqual((r["naive_exact"],r["naive_total"]),(0,100))
  self.assertEqual((r["neumaier_exact"],r["neumaier_total"]),(100,100))
  self.assertEqual(r["max_rss_kib"],99072)
 def test_raw_tampering_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"bad.gz"; p.write_bytes(RAW.read_bytes()+b" ")
   with self.assertRaisesRegex(ValueError,"raw compressed digest"): verify_report(p,MANIFEST)
 def test_manifest_summary_tampering_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"bad.json"; x=json.loads(MANIFEST.read_text()); x["summary"][0]["median_wall_ns"]+=1
   p.write_text(json.dumps(x))
   with self.assertRaisesRegex(ValueError,"manifest derived field mismatch"): verify_report(RAW,p)
 def test_source_tampering_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"bad.c"; p.write_bytes((ROOT/"scripts/noema005_run71_resident_array.c").read_bytes()+b"\n")
   with self.assertRaisesRegex(ValueError,"source digest mismatch"): verify_report(RAW,MANIFEST,source_path=p)
if __name__=="__main__": unittest.main()
