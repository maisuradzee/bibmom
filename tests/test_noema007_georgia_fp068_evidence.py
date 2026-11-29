from __future__ import annotations
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/noema-007/georgia-fp068-implementation-evidence-2026-11-29.json'
SCHEMA=ROOT/'data/noema-007/georgia-fp068-implementation-evidence.schema.json'

def load(): return json.loads(DATA.read_text(encoding='utf-8'))

def test_georgia_fp068_evidence_ledger_schema():
    schema=json.loads(SCHEMA.read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema,format_checker=FormatChecker()).validate(load())

def test_no_overall_readiness_score_or_unsupported_aggregate():
    data=load()
    assert 'overall_readiness_score' not in data
    assert len(data['components']) >= 8
    assert all(c['source_refs'] and c['limitations'] for c in data['components'])

def test_installed_station_count_is_not_operational_uptime():
    data=load(); c=next(x for x in data['components'] if x['component_id']=='observation_network')
    assert c['status']=='installed_reported'
    assert c['verification']=='publisher_reported_not_independently_verified'
    assert c['measures'][0]['value']==150 and c['measures'][0]['denominator']==154

def test_warning_communication_and_preparedness_remain_separate():
    data=load(); c=next(x for x in data['components'] if x['component_id']=='mhews_pillar_scorecard')
    m={x['name']:x['value'] for x in c['measures']}
    assert m['pillar_1_disaster_risk_knowledge']=='high'
    assert m['pillar_2_detection_observation_monitoring_forecasting']=='high'
    assert m['pillar_3_warning_communication']=='moderate'
    assert m['pillar_4_preparedness_response']=='moderate'

def test_lorta_baseline_is_not_an_impact_result():
    data=load(); c=next(x for x in data['components'] if x['component_id']=='lorta_impact_evaluation')
    m={x['name']:x['value'] for x in c['measures']}
    assert c['status']=='baseline_collected_endline_pending'
    assert m['baseline_households']==2103
    assert m['treatment_group']+m['control_group']==m['baseline_households']
    assert m['endline_report_expected']=='2027-07'
    assert 'No household-level data' in c['limitations'][0]


def test_seven_basin_consultation_is_not_final_adoption():
    data=load(); c=next(x for x in data['components'] if x['component_id']=='basin_risk_management_plans')
    m={x['name']:x['value'] for x in c['measures']}
    assert m['seven_basin_consultation_date']=='2026-11-25'
    assert m['basins_discussed_in_consultation']==7
    assert 'nea_seven_basin_consultation_2026_11_25' in c['source_refs']
    assert any('not final approval' in x for x in c['limitations'])

def test_cop31_showcase_is_not_delivery_evidence():
    data=load(); c=next(x for x in data['components'] if x['component_id']=='nea_ict_and_mobile_warning')
    m={x['name']:x['value'] for x in c['measures']}
    assert m['cop31_presentation_date']=='2026-11-16'
    assert 'nea_cop31_2026' in c['source_refs']
    assert any('do not quantify alert delivery' in x for x in c['limitations'])
