import pytest
from app.scoring import maturity,risk,finance,severity,round_half_up
from types import SimpleNamespace

def test_risk_categories_and_rounding():
    assert [severity(x) for x in (4,6,16,20)]==['Low','Moderate','High','Critical']
    assert risk(4,5,4,[3,4,5,2,4])['score']==25
    assert risk(2,2,2,[1,2,3,2,2])['score']==6
    assert round_half_up(2.5)==3
    with pytest.raises(ValueError):risk(0,4,4,[1,2,3,4,5])

def test_maturity_all_high_and_unknown():
    questions=[SimpleNamespace(code=f'PR{i:02}',function='PR') for i in range(1,7)]
    answers=[SimpleNamespace(question_code=q.code,score=4,response_status='scored',evidence_status='verified',notes='evidence') for q in questions]
    r=maturity(questions,answers)
    assert r['maturity_score']==100
    assert r['completeness_score']==100
    assert not r['is_provisional']
    assert r['verified_answers']==6
    assert maturity(questions,[])['is_provisional'] is True

def test_finance_edge_cases():
    assert finance(.25,1200000,.10,700000,80000)['net_annual_benefit_inr']==150000
    assert finance(0,0,0,0,0)['roi_percent'] is None
    with pytest.raises(ValueError):finance(1.1,100,0,0,0)
