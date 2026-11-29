from __future__ import annotations
import array, gzip, hashlib, json, os, platform, subprocess, sys, tempfile
from pathlib import Path
from datetime import datetime, timezone

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
GROUPS = 4_194_304
REPETITIONS = 5
WORKERS = [1, 2, 4, 8]
LAYOUTS = ("interleaved", "grouped")


def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return None


def cpu_model() -> str | None:
    text = read_text("/proc/cpuinfo")
    if not text:
        return None
    for line in text.splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return None


def cgroup_cpu() -> dict:
    raw = read_text("/sys/fs/cgroup/cpu.max")
    if raw:
        quota, period = raw.split()
        return {"cpu_max": raw, "quota_cpu_equivalents": (None if quota == "max" else round(int(quota) / int(period), 6))}
    return {"cpu_max": None, "quota_cpu_equivalents": None}


def cgroup_memory() -> dict:
    raw = read_text("/sys/fs/cgroup/memory.max")
    return {"memory_max_bytes": None if raw in (None, "max") else int(raw)}


def make_input(layout: str, path: Path) -> tuple[str, int]:
    values = array.array("d")
    if sys.byteorder != "little":
        raise RuntimeError("This frozen protocol currently requires little-endian IEEE-754 host representation")
    if layout == "interleaved":
        for _ in range(GROUPS):
            values.extend((1.0e16, 1.0, -1.0e16))
    elif layout == "grouped":
        values.extend([1.0e16] * GROUPS)
        values.extend([1.0] * GROUPS)
        values.extend([-1.0e16] * GROUPS)
    else:
        raise ValueError(layout)
    with path.open("wb") as f:
        values.tofile(f)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest, path.stat().st_size


def run() -> dict:
    gcc = subprocess.run(["gcc", "--version"], check=True, capture_output=True, text=True).stdout.splitlines()[0]
    macro = subprocess.run(["gcc", "-dM", "-E", "-fopenmp", "-"], input="", check=True, capture_output=True, text=True).stdout
    openmp_macro = next((line.split()[2] for line in macro.splitlines() if line.startswith("#define _OPENMP ")), None)
    binary = SCRIPT_DIR / "run80_openmp"
    subprocess.run([
        "gcc", "-O3", "-fopenmp", "-std=c11", "-march=native", "-fno-fast-math",
        "-ffp-contract=off", str(SCRIPT_DIR / "run80_openmp.c"), "-o", str(binary)
    ], check=True, capture_output=True, text=True)
    env = os.environ.copy()
    env.update({"OMP_DYNAMIC": "FALSE", "OMP_PROC_BIND": "close", "OMP_PLACES": "cores", "OMP_WAIT_POLICY": "PASSIVE"})
    all_rows = []
    inputs = []
    with tempfile.TemporaryDirectory(prefix="noema-run80-") as td:
        for layout in LAYOUTS:
            input_path = Path(td) / f"{layout}.bin"
            digest, size = make_input(layout, input_path)
            inputs.append({"layout": layout, "sha256": digest, "bytes": size, "groups": GROUPS, "elements": 3 * GROUPS, "expected_exact_sum": GROUPS, "generation": "IEEE-754 binary64; little-endian; deterministic repeated cancellation pattern"})
            for workers in WORKERS:
                proc = subprocess.run([str(binary), str(input_path), str(GROUPS), str(workers), str(REPETITIONS)], check=True, capture_output=True, text=True, env=env)
                lines = proc.stdout.strip().splitlines()
                header = lines[0].split(",")
                for line in lines[1:]:
                    vals = line.split(",")
                    row = dict(zip(header, vals))
                    row["layout"] = layout
                    row["requested_workers"] = int(row["requested_workers"])
                    row["actual_workers"] = int(row["actual_workers"])
                    row["repetition"] = int(row["repetition"])
                    row["phase"] = "warmup" if row["repetition"] == 0 else "measured"
                    row["wall_seconds"] = float(row["wall_seconds"])
                    row["process_cpu_seconds"] = float(row["process_cpu_seconds"])
                    row["result"] = float(row["result"])
                    row["exact_match"] = row["exact_match"] == "1"
                    row["peak_rss_kib"] = int(row["peak_rss_kibb"])
                    all_rows.append(row)
    actual_counts = sorted({r["actual_workers"] for r in all_rows})
    return {
        "schema_version": 1,
        "experiment_id": "NOEMA-2026-005-RUN80-OPENMP-CANCELLATION-001",
        "run_date_utc": datetime.now(timezone.utc).date().isoformat(),
        "evidence_status": "REPRODUCED_RESULT",
        "environment": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_model_guest_reported": cpu_model(),
            "visible_cpu_count": os.cpu_count(),
            "virtualization": "KVM&‡—W'f—6÷"fÆr–â÷&ö2ö7V–æfò’"À¢&6w&÷Wö7R#¢6w&÷Wö7R‚’À¢&6w&÷WöÖVÖ÷'’#¢6w&÷WöÖVÖ÷'’‚’À¢&6ö×–ÆW"#¢v62À¢&6ö×–ÆUöfÆw2#¢²"Ôó2"Â"Öf÷Væ×"Â"×7FCÖ3"Â"ÖÖ&6ƒÖæF—fR"Â"ÖfæòÖf7BÖÖF‚"Â"ÖfgÖ6öçG&7CÖöfb%ÒÀ¢&÷Væ×öÖ7&ò#¢÷Væ×öÖ7&òÀ¢&çVÖöæöFW2#¢&VE÷FW‡B‚"÷7—2öFWf–6W2÷7—7FVÒöæöFRööæÆ–æR"’À¢ÒÀ¢'&÷Fö6öÂ#¢°¢&Æ–÷WG2#¢Æ—7B„Ä”õUE2’À¢&Æv÷&—F†×2#¢²&æ—fR"Â&¶†â"Â&æWVÖ–W%÷7FFR%ÒÀ¢'&WVW7FVE÷v÷&¶W'2#¢tõ$´U%2À¢'&WWF—F–öç5÷W%ö6VÆÂ#¢$UUD•D”ôå2À¢'v&×W÷'Vç5÷W%ö6VÆÂ#¢À¢'66†VGVÆR#¢$÷VäÕ66†VGVÆR‡7FF–2’"À¢&–çWEöVÆVÖVçG5÷W%öÆ–÷WB#¢2¢u$õU2À¢'F–Ö–ær#¢$4Äô4µôÔôäõDôä”5õ$rvÆÂF–ÖRæB4Äô4µõ$ô4U55ô5UD”ÔUô”B&ö6W725RF–ÖS²W"×&ö6W72Ö†–×VÒ%52g&öÒvWG'W6vR…%U4tUõ4TÄb’"À¢&6÷'&V7FæW72#¢&W†7B&–æ'“cBWVÆ—G’Fò–çFVvW"u$õU3²W‡V7FVB7VÒföÆÆ÷w2g&öÒöæR³W"G&—ÆRöw&÷W"À¢ÒÀ¢&–çWG2#¢–çWG2À¢&ö'6W'fVEö7GVÅ÷v÷&¶W%ö6÷VçG2#¢7GVÅö6÷VçG2À¢'&÷w2#¢ÆÅ÷&÷w2À¢&Æ–Ö—FF–öç2#¢°¢$öæRÖævVBµdÒƒƒbÓcBVçf—&öæÖVçBöæÇ“²æ÷B&&RÖÖWFÂÂ‡—6–6ÂÖ†÷7B÷"–æFWVæFVçBÖ†÷7B&WÆ–6F–öââ"À¢%F†RwVW7B×&W÷'FVB5RÖöFVÂæBf—6–&ÆR5R6÷VçBFòæ÷B–FVçF–g’F†RVæFW&Ç––ær‡—6–6Â†÷7B÷"wV&çFVRW†6ÇW6—fR6÷&W2â"À¢%F†R6w&÷W5RV÷F—2f÷W"5RÖWV—fÆVçG2v†–ÆRf—fR5W2&Rf—6–&ÆS²V–v‡Bv÷&¶W'2–çFVçF–öæÆÇ’÷fW'7V'67&–&RF†RV÷Fâ"À¢%F†R6æ6VÆÆF–öâ'&—2&R7–çF†WF–2æBFòæ÷B&W&W6VçB&öGV7F–öâv÷&¶ÆöBâ"À¢%V²%52—2&ö6W72†–v‚×vFW"Ö&²æB—2æ÷BW"ÖÆv÷&—F†Ò–æ7&VÖVçFÂÖVÖ÷'’÷"E$ÒG&ff–2â"À¢$f—fR&WWF—F–öç2&RFW67&—F—fS²æò6öæf–FVæ6R–çFW'fÇ2÷"vVæW&Â7VVGW6Æ–×2&RÖFRâ"À¢$öæÇ’7FF–266†VGVÆ–æræBöæRf—†VB'F—F–öæ–ær&÷Fö6öÂvW&RFW7FVBâ"À¢ÒÀ¢Ğ¦–bõöæÖUõòÓÒ%õöÖ–åõò# ¢&W7VÇBÒ'Vâ‚¢–ÆöBÒ§6öâæGV×2‡&W7VÇBÂ6÷'Eö¶W—3ÕG'VRÂ6W&F÷'3Ò‚"Â"Â#¢"’ÂVç7W&Uö66–“ÔfÇ6R’æVæ6öFR‚'WFbÓ‚"¢÷WGWBÒ$Uõõ$ôõBò&FF"ò&æöVÖÓR"ò''VãƒÖ÷Væ××&ræ§6öâ ¢÷WGWBçw&—FUö'—FW2‡–ÆöB²"%Æâ"¢6ö×&W76VBÒw¦—æ6ö×&W72‡–ÆöB²"%Æâ"Â6ö×&W76ÆWfVÃÓ’Â×F–ÖSÓ¢6ö×&W76VEö÷WGWBÒ$Uõõ$ôõBò&FF"ò&æöVÖÓR"ò''VãƒÖ÷Væ××&ræ§6öâæw¢ ¢6ö×&W76VEö÷WGWBçw&—FUö'—FW2†6ö×&W76VB¢Öæ–fW7BÒ°¢&W‡W&–ÖVçEö–B#¢&W7VÇE²&W‡W&–ÖVçEö–B%ÒÀ¢'&u÷&W÷'B#¢÷WGWBææÖRÀ¢'&u÷&W÷'E÷6†#Sb#¢†6†Æ–"ç6†#Sb‡–ÆöB²"%Æâ"’æ†W†F–vW7B‚’À¢&6ö×&W76VEö'F–f7B#¢6ö×&W76VEö÷WGWBææÖRÀ¢&6ö×&W76VEö'F–f7E÷6†#Sb#¢†6†Æ–"ç6†#Sb†6ö×&W76VB’æ†W†F–vW7B‚’À¢&–çWE÷6†#Sb#¢¶—FVÕ²&Æ–÷WB%Ó¢—FVÕ²'6†#Sb%Òf÷"—FVÒ–â&W7VÇE²&–çWG2%×ÒÀ¢'&÷w5ö–æ6ÇVF–æu÷v&×W2#¢ÆVâ‡&W7VÇE²'&÷w2%Ò’À¢&ÖV7W&VE÷&÷w2#¢7VÒƒf÷"&÷r–â&W7VÇE²'&÷w2%Ò–b&÷u²'†6R%ÒÓÒ&ÖV7W&VB"’À¢&ÖV7W&VEöW†7EöÖF6†W2#¢7VÒƒf÷"&÷r–â&W7VÇE²'&÷w2%Ò–b&÷u²'†6R%ÒÓÒ&ÖV7W&VB"æB&÷u²&W†7EöÖF6‚%Ò’À¢'v&×W÷&÷w2#¢7VÒƒf÷"&÷r–â&W7VÇE²'&÷w2%Ò–b&÷u²'†6R%ÒÓÒ'v&×W"’À¢'v&×WöW†7EöÖF6†W2#¢7VÒƒf÷"&÷r–â&W7VÇE²'&÷w2%Ò–b&÷u²'†6R%ÒÓÒ'v&×W"æB&÷u²&W†7EöÖF6‚%Ò’À¢&7GVÅ÷v÷&¶W%ö6÷VçG2#¢&W7VÇE²&ö'6W'fVEö7GVÅ÷v÷&¶W%ö6÷VçG2%ÒÀ¢Ğ¢…$Uõõ$ôõBò&FF"ò&æöVÖÓR"ò''VãƒÖ÷Væ×ÖÖæ–fW7Bæ§6öâ"’çw&—FU÷FW‡B†§6öâæGV×2†Öæ–fW7BÂ–æFVçCÓ"Â6÷'Eö¶W—3ÕG'VR’²%Æâ"ÂVæ6öF–æsÒ'WFbÓ‚"¢&–çB†§6öâæGV×2†Öæ–fW7BÂ–æFVçCÓ"Â6÷'Eö¶W—3ÕG'VR’ 