from io import BytesIO
from openpyxl import load_workbook

def test_health_and_seed(client):
    assert client.get('/api/v1/health').json()['status']=='ok'
    orgs=client.get('/api/v1/organizations').json()
    assert len(orgs)==30
    assert all(o['is_synthetic'] for o in orgs)
    assert len(client.get('/api/v1/questionnaire').json()['questions'])==36
    assert len(client.get('/api/v1/risks').json())==180
    assert len(client.get('/api/v1/scenarios').json())==5

def test_dashboard_and_questionnaire(client):
    org=client.get('/api/v1/organizations').json()[0]
    k=client.get('/api/v1/dashboard/overview').json()
    assert k['risks']==180 and k['assessments']==30
    assert len(client.get('/api/v1/dashboard/maturity').json())==6
    assert len(client.get('/api/v1/dashboard/heatmap').json())==25
    assessments=client.get('/api/v1/assessments',params={'organization_id':org['id']}).json()
    assert len(assessments)==1
    detail=client.get('/api/v1/assessments/'+assessments[0]['id']).json()
    assert len(detail['answers'])==36
    scored=client.post(f'/api/v1/assessments/{assessments[0]["id"]}/calculate').json()
    assert scored['completeness_score']==100

def test_new_org_and_assessment(client):
    org=client.post('/api/v1/organizations',json={'code':'NEW01','name':'User-entered Demo','sector':'Services','employee_count':17,'annual_turnover_inr':5000000}).json()
    assert org['is_synthetic'] is False
    asset=client.post(f'/api/v1/organizations/{org["id"]}/assets',json={'name':'Business email','asset_type':'SaaS','criticality':4}).json()
    assert asset['organization_id']==org['id']
    assessment=client.post('/api/v1/assessments',json={'organization_id':org['id']}).json()
    ans=client.put(f'/api/v1/assessments/{assessment["id"]}/answers',json={'answers':[{'question_code':'PR01','score':3,'response_status':'scored'}]})
    assert ans.status_code==200
    assert ans.json()['is_provisional'] is True
    assert client.put(f'/api/v1/assessments/{assessment["id"]}/answers',json={'answers':[{'question_code':'GV01','response_status':'na'}]}).status_code==422

def test_financial_and_scenario(client):
    result=client.post('/api/v1/financial/calculate',json={'p_before':.3,'p_after':.12,'loss_before':800000,'loss_after':600000,'annual_cost':40000}).json()
    assert result['eal_before_inr']==240000
    assert result['eal_after_inr']==72000
    assert result['net_annual_benefit_inr']==128000
    assert result['roi_percent']==320
    assert client.post('/api/v1/financial/calculate',json={'p_before':1.8,'p_after':0,'loss_before':10,'loss_after':1,'annual_cost':1}).status_code==422
    expected={'SC01':128000,'SC02':208000,'SC03':134000,'SC04':90000,'SC05':24000}
    for code,net in expected.items():
        r=client.post(f'/api/v1/scenarios/{code}/run',json={})
        assert r.status_code==200
        assert r.json()['calculation']['net_annual_benefit_inr']==net

def test_sources_controls_mitigation(client):
    assert len(client.get('/api/v1/research/sources').json())>=5
    assert len(client.get('/api/v1/research/statistics').json())>=11
    assert len(client.get('/api/v1/research/cases').json())==4
    assert len(client.get('/api/v1/controls').json())==15
    choice=client.get('/api/v1/mitigation/recommendations',params={'budget_inr':75000}).json()
    assert choice['total_annual_cost_inr']<=75000
    assert all(c['status']=='proposal_only' for c in choice['selected'])

def test_report_exports(client):
    ass=client.get('/api/v1/assessments').json()[0]
    aid=ass['id']
    xlsx=client.get(f'/api/v1/reports/assessment/{aid}.xlsx')
    assert xlsx.status_code==200
    wb=load_workbook(BytesIO(xlsx.content),read_only=True)
    assert {'Executive Summary','Risk Register','Questionnaire'}.issubset(wb.sheetnames)
    assert wb['Questionnaire'].max_row==37
    pdf=client.get(f'/api/v1/reports/assessment/{aid}.pdf')
    assert pdf.status_code==200 and pdf.content.startswith(b'%PDF')
    csv=client.get(f'/api/v1/reports/assessment/{aid}.csv')
    assert csv.status_code==200 and 'Inherent Score' in csv.text
