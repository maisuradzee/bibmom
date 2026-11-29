import argparse, csv, hashlib, json, math
from collections import defaultdict
from pathlib import Path
SOURCE = {"dataset":"World Risk Poll 2025 (Wave 4)","repository":"https://github.com/lrfoundation/world_risk_poll_data","file":"WRP_2025/WRP_2025.csv","git_blob_sha1":"9b28c00bb0677da58551d90453b67f447f77e39d","bytes":65728226,"dataset_release_date":"2026-08-31","license":"CC BY-SA 4.0","attribution":"Lloyd's Register Foundation, World Risk Poll Data (2025 wave), CC BY-SA 4.0"}
CHANNELS=[f"WP2418{i}" for i in range(1,9)]
INCOME={1:"low_income",2:"lower_middle_income",3:"upper_middle_income",4:"high_income",9:"not_classified"}
REQUIRED=["COUNTRY_ISO3","PROJWT","CountryIncomeLevel","WP24213",*CHANNELS,"WP24215","WP22443"]
MIN_N=100
def number(v):
    if v is None or str(v).strip()=="": return None
    x=float(v)
    if not math.isfinite(x): raise ValueError("non-finite numeric value")
    return x
def new():
    return dict(n=0,w=0.0,impact_n=0,impact_w=0.0,warn_n=0,warn_w=0.0,warned_n=0,warned_w=0.0,action_n=0,action_w=0.0,able_n=0,able_w=0.0,not_n=0,not_w=0.0,unknown_n=0,unknown_w=0.0,water_n=0,water_w=0.0,w1=0.0,w2=0.0,w3=0.0,w4=0.0,wdk=0.0)
def pct(a,b): return 100.0*a/b if b else None
def r6(x): return None if x is None else round(x,6)
def half_up(x): return math.floor(x+0.5+1e-9)
def blob_sha1(data): return hashlib.sha1(f"blob {len(data)}\0".encode("ascii")+data).hexdigest()
def set_blob_sha1(values): return blob_sha1("\n".join(sorted(values)).encode("ascii"))
def aggregate_rows(rows):
    total,countries,incomes=new(),defaultdict(new),defaultdict(new)
    for row in rows:
        iso=str(row.get("COUNTRY_ISO3","")).strip()
        if len(iso)!=3 or not iso.isalpha() or not iso.isupper(): raise ValueError(f"invalid ISO3: {iso!r}")
        weight,income,impact=number(row.get("PROJWT")),number(row.get("CountryIncomeLevel")),number(row.get("WP24213"))
        if weight is None or weight < 0 or income is None or int(income) != income or int(income) not in INCOME:
            raise ValueError(f"invalid required fields for {iso}")
        if impact not in {1, 2, 98, 99}:
            raise ValueError(f"unsupported WP24213 code: {impact}")
        income = int(income)
        channels = [number(row.get(k)) for k in CHANNELS]
        action, water = number(row.get("WP24215")), number(row.get("WP22443"))
        for key, value in zip(CHANNELS, channels):
            if value is not None and value not in {1, 2, 97, 98, 99}:
                raise ValueError(f"unsupported {key} code: {value}")
        if action is not None and action not in {1, 2, 98, 99}:
            raise ValueError(f"unsupported WP24215 code: {action}")
        if water is not None and water not in {1, 2, 3, 4, 98, 99}:
            raise ValueError(f"unexpected WP22443 code: {water}")
        for a in (total,countries[iso],incomes[income]):
            a["n"]+=1; a["w"]+=weight
            if impact==1: a["impact_n"]+=1; a["impact_w"]+=weight
            if channels[0] is not None:
                a["warn_n"]+=1; a["warn_w"]+=weight
                if any(v==1 for v in channels if v is not None):
                    a["warned_n"]+=1; a["warned_w"]+=weight
                    if action is not None:
                        a["action_n"]+=1; a["action_w"]+=weight
                        if action==1: a["able_n"]+=1; a["able_w"]+=weight
                        elif action==2: a["not_n"]+=1; a["not_w"]+=weight
                        else: a["unknown_n"]+=1; a["unknown_w"]+=weight
            if water is not None:
                a["water_n"]+=1; a["water_w"]+=weight
                if water==1: a["w1"]+=weight
                elif water==2: a["w2"]+=weight
                elif water==3: a["w3"]+=weight
                elif water==4: a["w4"]+=weight
                elif water in (98,99): a["wdk"]+=weight
                else: raise ValueError(f"unexpected WP22443 code: {water}")
    warning_rows=[]
    for iso,a in sorted(countries.items()):
        if a["warn_n"]<MIN_N: continue
        enough=a["action_n"]>=MIN_N
        warning_rows.append({"iso3":iso,"warning_base_n":a["warn_n"],"warning_coverage_pct":r6(pct(a["warned_w"],a["warn_w"])),"action_base_n":a["action_n"] if enough else None,"able_pct":r6(pct(a["able_w"],a["action_w"])) if enough else None,"not_able_pct":r6(pct(a["not_w"],a["action_w"])) if enough else None,"action_suppressed_below_minimum_base":not enough})
    income_rows=[]
    for code,a in sorted(incomes.items()):
        enough=a["action_n"]>=MIN_N
        income_rows.append({"income_code":code,"income_group":INCOME[code],"respondents_n":a["n"],"warning_base_n":a["warn_n"],"warning_coverage_pct":r6(pct(a["warned_w"],a["warn_w"])),"action_base_n":a["action_n"] if enough else None,"able_pct":r6(pct(a["able_w"],a["action_w"])) if enough else None,"not_able_pct":r6(pct(a["not_w"],a["action_w"])) if enough else None,"action_suppressed_below_minimum_base":not enough})
    g=total
    warning={"schema_version":1,"study_id":"NOEMA-2026-045","source":SOURCE,
      "methodology":{"weight":"PROJWT population-projection weight; WGT and PROJWT are proportional within each country","warning_question_base":"WP24181 non-missing; WP24181-WP24188 asked only of impacted respondents who named a disaster type","warning_definition":"At least one channel equals 1; DK/refused/does-not-apply count as no when asked","action_definition":"WP24215 code 1 = able, code 2 = not able; DK/refused remain in denominator","country_suppression":"Warning base n>=100; action estimates suppressed below n=100","uncertainty":"No design-based confidence intervals computed"},
      "global":{"respondents_n":g["n"],"impacted_n":g["impact_n"],"impacted_pct":r6(pct(g["impact_w"],g["w"])),"warning_base_n":g["warn_n"],"warned_n":g["warned_n"],"warning_coverage_pct":r6(pct(g["warned_w"],g["warn_w"])),"action_base_n":g["action_n"],"able_n":g["able_n"],"able_pct":r6(pct(g["able_w"],g["action_w"])),"not_able_pct":r6(pct(g["not_w"],g["action_w"])),"action_unknown_pct":r6(pct(g["unknown_w"],g["action_w"]))},
      "income_groups":income_rows,"country_rows":warning_rows,"country_set_git_blob_sha1":set_blob_sha1([r["iso3"] for r in warning_rows]),"action_country_set_git_blob_sha1":set_blob_sha1([r["iso3"] for r in warning_rows if r["action_base_n"] is not None]),
      "thresholds":{"minimum_warning_base_n":MIN_N,"countries_with_warning_estimates":len(warning_rows),"countries_with_action_estimates":sum(r["action_base_n"] is not None for r in warning_rows),"countries_with_action_suppressed":sum(r["action_suppressed_below_minimum_base"] for r in warning_rows),"countries_excluded_below_warning_base":len(countries)-len(warning_rows)},
      "limitations":["Retrospective self-report, not operational warning delivery or an observed protective-action audit.","Ability to act is conditional on warning receipt and is not a causal effect estimate.","No design-based confidence intervals or multiple-comparison adjustments were computed.","Warning country bases below n=100 are omitted; action bases below n=100 are suppressed by this NOEMA protocol.","WRP country rows alone do not make a comparable join with UNDRR MHEWS capability data.","Only aggregate estimates are stored; no respondent-level microdata or identifiers are committed."]}
    water_rows=[]
    for iso,a in sorted(countries.items()):
        c1,c3=pct(a["w1"],a["water_w"]),pct(a["w3"],a["water_w"])
        water_rows.append({"iso3":iso,"respondents_n":a["n"],"water_question_base_n":a["water_n"],"personally_harmed_pct_exact":r6(pct(a["w1"]+a["w3"],a["water_w"])),"personally_harmed_pct_lrf_rounded_sum":half_up(c1)+half_up(c3),"code1_personally_pct":r6(c1),"code3_both_pct":r6(c3)})
    c1,c3=pct(g["w1"],g["water_w"]),pct(g["w3"],g["water_w"])
    water={"schema_version":1,"study_id":"NOEMA-2026-006","source":SOURCE,
      "methodology":{"variable":"WP22443","definition":"Personally harmed = code 1 plus code 3 (both personally and someone known)","denominator":"All respondents asked, including don't-know/refused; not-asked cases excluded","weight":"PROJWT population-projection weight; within-country estimates proportional to WGT","publisher_rounding":"Round code-1 and code-3 weighted percentages separately, half up, then sum","interpretation":"Self-reported serious harm in previous two years; not measured contamination or diagnosis"},
      "global":{"respondents_n":g["n"],"water_question_base_n":g["water_n"],"code1_personally_pct":r6(c1),"code3_both_pct":r6(c3),"personally_harmed_pct_exact":r6(pct(g["w1"]+g["w3"],g["water_w"])),"personally_harmed_pct_lrf_rounded_sum":half_up(c1)+half_up(c3),"know_someone_only_pct":r6(pct(g["w2"],g["water_w"])),"no_harm_pct":r6(pct(g["w4"],g["water_w"])),"dk_refused_pct":r6(pct(g["wdk"],g["water_w"]))},
      "country_rows":water_rows,"country_set_git_blob_sha1":set_blob_sha1([r["iso3"] for r in water_rows]),
      "limitations":["Self-reported survey measure, not laboratory drinking-water quality or regulatory compliance.","Question does not identify a source, contaminant, exposure pathway or diagnosis.","No design-based confidence intervals computed; country estimates are descriptive only.","Do not use as an operational potability decision or public-health alert threshold.","Only aggregate estimates are stored; no respondent-level microdata or identifiers are committed."]}
    return warning,water

def attach_cross_format_validation(water):
    parquet_exact = 12.957197561903236
    csv_exact_rounded = r6(water["global"]["personally_harmed_pct_exact"])
    water["cross_format_validation"] = {
        "reference_parquet_git_blob_sha1": "3e785688e067ded5fdfbe9b50721023ecea87826",
        "reference_parquet_sha256": "07b4632826e13ec1975ec977b0e057b528547c6f7805c0838abc1586b78da56b",
        "reference_parquet_exact_pct": parquet_exact,
        "csv_exact_pct_rounded_6": csv_exact_rounded,
        "matches_at_6dp": csv_exact_rounded == round(parquet_exact, 6),
        "publisher_rounded_sum_pct": water["global"]["personally_harmed_pct_lrf_rounded_sum"],
    }
    water["privacy"] = {
        "raw_microdata_committed": False,
        "respondent_ids_committed": False,
    }
    return water


def aggregate_file(path):
    raw=path.read_bytes()
    if len(raw)!=SOURCE["bytes"] or blob_sha1(raw)!=SOURCE["git_blob_sha1"]: raise ValueError("WRP source fingerprint mismatch")
    with path.open("r",encoding="utf-8-sig",newline="") as handle:
        reader=csv.DictReader(handle); missing=sorted(set(REQUIRED)-set(reader.fieldnames or []))
        if missing: raise ValueError(f"missing required columns: {missing}")
        warning,water=aggregate_rows(reader)
    expected={"respondents_n":143459,"impacted_n":25244,"warning_base_n":24249,"warned_n":16996,"action_base_n":16996,"able_n":9479}
    for key,value in expected.items():
        if warning["global"][key]!=value: raise ValueError(f"frozen count mismatch: {key}")
    if warning["thresholds"]["countries_with_warning_estimates"]!=93 or warning["thresholds"]["countries_with_action_estimates"]!=55: raise ValueError("country threshold mismatch")
    if water["global"]["personally_harmed_pct_lrf_rounded_sum"]!=13 or r6(water["global"]["personally_harmed_pct_exact"])!=12.957198: raise ValueError("water-harm cross-format reproduction mismatch")
    water = attach_cross_format_validation(water)
    if not water["cross_format_validation"]["matches_at_6dp"]: raise ValueError("WRP CSV/Parquet exact percentages differ at six decimals")
    return warning,water

def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser(description="Reproduce aggregate-only WRP 2025 warning/action and water-harm results")
    p.add_argument("--input",type=Path,required=True); p.add_argument("--warning-output",type=Path,required=True); p.add_argument("--water-output",type=Path,required=True)
    a=p.parse_args(); warning,water=aggregate_file(a.input)
    write_json(a.warning_output,warning); write_json(a.water_output,water)
    print(json.dumps({"source_git_blob_sha1":SOURCE["git_blob_sha1"],"warning":str(a.warning_output),"water":str(a.water_output)}))

if __name__=="__main__": main()