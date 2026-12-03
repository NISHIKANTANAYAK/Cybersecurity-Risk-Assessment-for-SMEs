"""SME-CRA HTTP API. All dashboard UI pages are bound to endpoints in docs/ROUTE_MATRIX.md."""
from __future__ import annotations
import csv
import io
import os
from collections import Counter,defaultdict
from dataclasses import asdict
from datetime import date, datetime
from typing import Literal
from fastapi import FastAPI, Depends, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel,Field
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.orm import Session
from sqlalchemy import func
from .db import get_db
from . import models as m
from .catalog import SCENARIOS,QUESTIONS
from .scoring import maturity, risk as risk_calc, finance, severity

app=FastAPI(title='SME Cyber Risk Analytics API',version='1.0.0',description='Local-first educational SME risk assessment API. All demonstration organizations are synthetic.')
allowed=os.getenv('CORS_ORIGINS','http://localhost:3200').split(',')
app.add_middleware(CORSMiddleware,allow_origins=allowed,allow_methods=['GET','POST','PUT','PATCH'],allow_headers=['*'])

def record(obj):
    out={}
    for c in sa_inspect(obj).mapper.column_attrs:
        v=getattr(obj,c.key)
        out[c.key]=v.isoformat() if isinstance(v,(date,datetime)) else v
    return out

def q_or_404(db,klass,id):
    obj=db.get(klass,id)
    if obj is None: raise HTTPException(404,f'{klass.__name__} not found')
    return obj

def assessment_org(db:Session,assessment_id:str):
    ass=q_or_404(db,m.Assessment,assessment_id)
    return ass,q_or_404(db,m.Organization,ass.organization_id)

class OrganizationIn(BaseModel):
    code:str=Field(min_length=2,max_length=30)
    name:str=Field(min_length=2,max_length=150)
    sector:str=Field(min_length=2,max_length=60)
    employee_count:int=Field(ge=1)
    annual_turnover_inr:float=Field(default=0,ge=0)
    investment_inr:float=Field(default=0,ge=0)
    annual_it_budget_inr:float=Field(default=0,ge=0)
    annual_cyber_budget_inr:float=Field(default=0,ge=0)

class AssetIn(BaseModel):
    name:str=Field(min_length=2)
    asset_type:str=Field(min_length=2)
    criticality:int=Field(default=3,ge=1,le=5)
    internet_exposed:bool=False

class AssessmentIn(BaseModel): organization_id:str
class AnswerIn(BaseModel):
    question_code:str
    score:int|None=Field(default=None,ge=0,le=4)
    response_status:Literal['scored','unknown','na']='scored'
    evidence_status:Literal['self_reported','verified','missing']='self_reported'
    notes:str=''
class AnswersIn(BaseModel): answers:list[AnswerIn]=Field(min_length=1)
class RiskCreateIn(BaseModel):
    assessment_id:str
    asset_id:str
    threat_code:str
    title:str=Field(min_length=3,max_length=180)
    exposure:int=Field(ge=1,le=5)
    threat_activity:int=Field(ge=1,le=5)
    control_gap:float=Field(ge=1,le=5)
    impacts:list[int]=Field(min_length=5,max_length=5)

class RiskScoreIn(BaseModel):
    exposure:int=Field(ge=1,le=5)
    threat_activity:int=Field(ge=1,le=5)
    control_gap:float=Field(ge=1,le=5)
    impacts:list[int]=Field(min_length=5,max_length=5)
    residual_l:int|None=Field(default=None,ge=1,le=5)
    residual_i:int|None=Field(default=None,ge=1,le=5)
    residual_status:Literal['none','projected','verified']='projected'
class FinancialIn(BaseModel):
    p_before:float=Field(ge=0,le=1)
    loss_before:float=Field(ge=0)
    p_after:float=Field(ge=0,le=1)
    loss_after:float=Field(ge=0)
    annual_cost:float=Field(ge=0)
class ScenarioRunIn(BaseModel):
    p_before:float|None=Field(default=None,ge=0,le=1)
    p_after:float|None=Field(default=None,ge=0,le=1)
    loss_before:float|None=Field(default=None,ge=0)
    loss_after:float|None=Field(default=None,ge=0)
    annual_cost:float|None=Field(default=None,ge=0)
    persist:bool=False

@app.get('/api/v1/health')
def health(db:Session=Depends(get_db)):
    db.execute(func.now().select()).scalar()
    return {'status':'ok','database':'connected','version':'1.0.0','demo_mode':True}

@app.get('/api/v1/organizations')
def organizations(db:Session=Depends(get_db)):
    return [record(o) for o in db.query(m.Organization).order_by(m.Organization.code).all()]

@app.post('/api/v1/organizations',status_code=201)
def create_organization(payload:OrganizationIn,db:Session=Depends(get_db)):
    if db.query(m.Organization).filter(m.Organization.code==payload.code).first(): raise HTTPException(409,'Organization code already exists')
    org=m.Organization(**payload.model_dump(),is_synthetic=False)
    db.add(org);db.commit();db.refresh(org)
    return record(org)

@app.get('/api/v1/organizations/{organization_id}')
def organization(organization_id:str,db:Session=Depends(get_db)):
    obj=q_or_404(db,m.Organization,organization_id)
    return record(obj)

@app.get('/api/v1/organizations/{organization_id}/assets')
def assets(organization_id:str,db:Session=Depends(get_db)):
    q_or_404(db,m.Organization,organization_id)
    return [record(a) for a in db.query(m.Asset).filter_by(organization_id=organization_id).all()]

@app.post('/api/v1/organizations/{organization_id}/assets',status_code=201)
def create_asset(organization_id:str,payload:AssetIn,db:Session=Depends(get_db)):
    q_or_404(db,m.Organization,organization_id)
    obj=m.Asset(organization_id=organization_id,**payload.model_dump())
    db.add(obj);db.commit();db.refresh(obj)
    return record(obj)

@app.get('/api/v1/questionnaire')
def questionnaire(db:Session=Depends(get_db)):
    questions=db.query(m.Question).order_by(m.Question.code).all()
    return {'version':'1.0','questions':[record(q) for q in questions],'response_scale':{'0':'Not implemented','1':'Informal or planned','2':'Partially implemented','3':'Implemented','4':'Verified and regularly reviewed'},'functions':{'GV':'Govern','ID':'Identify','PR':'Protect','DE':'Detect','RS':'Respond','RC':'Recover'}}

@app.get('/api/v1/assessments')
def assessments(organization_id:str|None=None,db:Session=Depends(get_db)):
    query=db.query(m.Assessment)
    if organization_id: query=query.filter_by(organization_id=organization_id)
    orgs={o.id:o.name for o in db.query(m.Organization).all()}
    return [{**record(a),'organization_name':orgs.get(a.organization_id)} for a in query.order_by(m.Assessment.created_at.desc()).all()]

@app.post('/api/v1/assessments',status_code=201)
def create_assessment(payload:AssessmentIn,db:Session=Depends(get_db)):
    q_or_404(db,m.Organization,payload.organization_id)
    obj=m.Assessment(organization_id=payload.organization_id)
    db.add(obj);db.commit();db.refresh(obj)
    return record(obj)

@app.get('/api/v1/assessments/{assessment_id}')
def assessment_detail(assessment_id:str,db:Session=Depends(get_db)):
    ass,org=assessment_org(db,assessment_id)
    answers=db.query(m.Answer).filter_by(assessment_id=assessment_id).all()
    return {**record(ass),'organization_name':org.name,'answers':[record(a) for a in answers]}

@app.put('/api/v1/assessments/{assessment_id}/answers')
def put_answers(assessment_id:str,payload:AnswersIn,db:Session=Depends(get_db)):
    ass,_=assessment_org(db,assessment_id)
    if ass.status=='finalized': raise HTTPException(409,'Finalized assessments are read-only')
    question_ids={q.code for q in db.query(m.Question).all()}
    if len({a.question_code for a in payload.answers})!=len(payload.answers):raise HTTPException(422,'Duplicate question codes')
    for a in payload.answers:
        if a.question_code not in question_ids: raise HTTPException(422,f'Unknown question code: {a.question_code}')
        if a.response_status=='scored' and a.score is None: raise HTTPException(422,'Scored answers require a value')
        if a.response_status=='na' and not a.notes.strip(): raise HTTPException(422,'N/A requires justification')
        current=db.query(m.Answer).filter_by(assessment_id=assessment_id,question_code=a.question_code).first()
        if current is None:
            current=m.Answer(assessment_id=assessment_id,question_code=a.question_code)
            db.add(current)
        current.score=a.score if a.response_status=='scored' else None
        current.response_status=a.response_status
        current.evidence_status=a.evidence_status
        current.notes=a.notes
    db.commit()
    return calculate_assessment(assessment_id,db)

@app.post('/api/v1/assessments/{assessment_id}/calculate')
def calculate_assessment(assessment_id:str,db:Session=Depends(get_db)):
    ass,_=assessment_org(db,assessment_id)
    questions=db.query(m.Question).all()
    answers=db.query(m.Answer).filter_by(assessment_id=assessment_id).all()
    result=maturity(questions,answers)
    ass.maturity_score=result['maturity_score']
    ass.completeness_score=result['completeness_score']
    db.commit()
    return {'assessment_id':assessment_id,'status':ass.status,**result,'model_version':'1.0'}

@app.get('/api/v1/threats')
def threats(db:Session=Depends(get_db)):
    return [record(t) for t in db.query(m.Threat).order_by(m.Threat.code).all()]

@app.post('/api/v1/risks',status_code=201)
def create_risk(payload:RiskCreateIn,db:Session=Depends(get_db)):
    ass,_=assessment_org(db,payload.assessment_id)
    if ass.status=='finalized': raise HTTPException(409,'Finalized assessments are read-only')
    asset=q_or_404(db,m.Asset,payload.asset_id)
    if asset.organization_id!=ass.organization_id:raise HTTPException(422,'Asset does not belong to the assessment organization')
    q_or_404(db,m.Threat,payload.threat_code)
    try:scored=risk_calc(payload.exposure,payload.control_gap,payload.threat_activity,payload.impacts)
    except ValueError as exc:raise HTTPException(422,str(exc)) from exc
    obj=m.Risk(assessment_id=ass.id,asset_id=asset.id,threat_code=payload.threat_code,title=payload.title,
        exposure=payload.exposure,threat_activity=payload.threat_activity,control_gap=payload.control_gap,
        impact_financial=payload.impacts[0],impact_operational=payload.impacts[1],impact_privacy=payload.impacts[2],
        impact_legal=payload.impacts[3],impact_reputation=payload.impacts[4],
        inherent_l=scored['likelihood'],inherent_i=scored['impact'],inherent_score=scored['score'],
        residual_status='none',notes='User-entered risk ratings require SME reviewer validation.')
    db.add(obj);db.commit();db.refresh(obj)
    return {**record(obj),'severity':scored['severity']}

@app.get('/api/v1/risks')
def list_risks(organization_id:str|None=None,severity_level:str|None=None,db:Session=Depends(get_db)):
    q=db.query(m.Risk,m.Assessment,m.Organization,m.Asset,m.Threat).join(m.Assessment,m.Assessment.id==m.Risk.assessment_id).join(m.Organization,m.Organization.id==m.Assessment.organization_id).join(m.Asset,m.Asset.id==m.Risk.asset_id).join(m.Threat,m.Threat.code==m.Risk.threat_code)
    if organization_id:q=q.filter(m.Organization.id==organization_id)
    rows=[]
    for r,ass,org,a,t in q.order_by(m.Risk.inherent_score.desc()).all():
        sev=severity(r.inherent_score)
        if severity_level and sev.lower()!=severity_level.lower():continue
        rows.append({**record(r),'severity':sev,'residual_severity':severity(r.residual_score) if r.residual_score is not None else None,'organization_id':org.id,'organization_name':org.name,'asset_name':a.name,'threat_name':t.name})
    return rows

@app.post('/api/v1/risks/{risk_id}/score')
def score_risk(risk_id:str,payload:RiskScoreIn,db:Session=Depends(get_db)):
    obj=q_or_404(db,m.Risk,risk_id)
    ass=q_or_404(db,m.Assessment,obj.assessment_id)
    if ass.status=='finalized':raise HTTPException(409,'Finalized assessments cannot be modified')
    try: scored=risk_calc(payload.exposure,payload.control_gap,payload.threat_activity,payload.impacts,payload.residual_l,payload.residual_i)
    except ValueError as exc:raise HTTPException(422,str(exc)) from exc
    obj.exposure=payload.exposure;obj.threat_activity=payload.threat_activity;obj.control_gap=payload.control_gap
    for k,v in zip(['impact_financial','impact_operational','impact_privacy','impact_legal','impact_reputation'],payload.impacts):setattr(obj,k,v)
    obj.inherent_l=scored['likelihood'];obj.inherent_i=scored['impact'];obj.inherent_score=scored['score']
    if payload.residual_l is not None and payload.residual_i is not None:
        obj.residual_l=payload.residual_l;obj.residual_i=payload.residual_i;obj.residual_score=payload.residual_l*payload.residual_i
        obj.residual_status=payload.residual_status
    else:
        obj.residual_l=obj.residual_i=obj.residual_score=None
        obj.residual_status='none'
    db.commit()
    return {'risk_id':risk_id,**scored,'residual_status':obj.residual_status}

@app.get('/api/v1/dashboard/overview')
def overview(organization_id:str|None=None,db:Session=Depends(get_db)):
    org_query=db.query(m.Organization)
    ass_query=db.query(m.Assessment)
    if organization_id:
        org_query=org_query.filter_by(id=organization_id)
        ass_query=ass_query.filter_by(organization_id=organization_id)
    orgs=org_query.all();ass=ass_query.all()
    risks=list_risks(organization_id=organization_id,db=db)
    dist=dict(Counter(r['severity'] for r in risks))
    residual_dist=dict(Counter(r['residual_severity'] for r in risks if r['residual_severity']))
    scores=[a.maturity_score for a in ass if a.maturity_score is not None]
    return {'organizations':len(orgs),'assessments':len(ass),'assets':sum(db.query(m.Asset).filter_by(organization_id=o.id).count() for o in orgs),'risks':len(risks),'critical':dist.get('Critical',0),'high':dist.get('High',0),'average_maturity':round(sum(scores)/len(scores),1) if scores else None,'severity_distribution':dist,'residual_distribution':residual_dist,'data_origin':'synthetic_demo' if all(o.is_synthetic for o in orgs) else 'mixed','model_version':'1.0'}

@app.get('/api/v1/dashboard/heatmap')
def heatmap(organization_id:str|None=None,residual:bool=False,db:Session=Depends(get_db)):
    risks=list_risks(organization_id=organization_id,db=db)
    counts=Counter((r['residual_l'],r['residual_i']) if residual else (r['inherent_l'],r['inherent_i']) for r in risks)
    return [{'likelihood':l,'impact':i,'count':counts.get((l,i),0),'score':l*i,'severity':severity(l*i)} for l in range(1,6) for i in range(1,6)]

@app.get('/api/v1/dashboard/maturity')
def maturity_dashboard(organization_id:str|None=None,db:Session=Depends(get_db)):
    assessments=db.query(m.Assessment)
    if organization_id:assessments=assessments.filter_by(organization_id=organization_id)
    chosen=assessments.order_by(m.Assessment.created_at.desc()).all()
    questions=db.query(m.Question).all()
    agg=defaultdict(list)
    for ass in chosen:
        ans=db.query(m.Answer).filter_by(assessment_id=ass.id).all()
        res=maturity(questions,ans)
        for fn,value in res['functions'].items():
            if value is not None:agg[fn].append(value)
    return [{'function':fn,'score':round(sum(agg[fn])/len(agg[fn]),1) if agg[fn] else None} for fn in ['GV','ID','PR','DE','RS','RC']]

@app.get('/api/v1/dashboard/threats')
def threat_dashboard(organization_id:str|None=None,db:Session=Depends(get_db)):
    risks=list_risks(organization_id=organization_id,db=db)
    return [{'name':name,'count':count} for name,count in Counter(r['threat_name'] for r in risks).most_common()]

@app.get('/api/v1/research/sources')
def sources(db:Session=Depends(get_db)):
    return [record(x) for x in db.query(m.Source).order_by(m.Source.code).all()]

@app.get('/api/v1/research/statistics')
def statistics(db:Session=Depends(get_db)):
    return [{**record(s),'source_title':s_obj.title,'source_url':s_obj.url} for s,s_obj in db.query(m.Statistic,m.Source).join(m.Source,m.Source.code==m.Statistic.source_code).order_by(m.Statistic.source_code,m.Statistic.period).all()]

@app.get('/api/v1/research/cases')
def cases(db:Session=Depends(get_db)):
    return [record(x) for x in db.query(m.CaseStudy).order_by(m.CaseStudy.code).all()]

@app.get('/api/v1/controls')
def controls(db:Session=Depends(get_db)):
    return [record(c) for c in db.query(m.Control).order_by(m.Control.code).all()]

@app.get('/api/v1/mitigation/recommendations')
def recommendations(organization_id:str|None=None,budget_inr:float=Query(default=150000,ge=0),db:Session=Depends(get_db)):
    active=list_risks(organization_id=organization_id,db=db)
    by_threat=defaultdict(list)
    for r in active:by_threat[r['threat_code']].append(r)
    selected=[];rejected=[];used=0
    # Transparent cost/priority heuristic. Not a proven annual financial ROI optimizer.
    candidates=[]
    for c in db.query(m.Control).all():
        relevant=[r for threat in c.threat_codes for r in by_threat.get(threat,[])]
        if not relevant:continue
        priority=sum(r['inherent_score'] for r in relevant)
        candidates.append({'code':c.code,'name':c.name,'annual_cost_inr':c.annual_cost_inr,'risks_addressed':len(relevant),'priority_points':priority,'likelihood_step':c.likelihood_step,'impact_step':c.impact_step,'score_per_cost':round(priority/max(c.annual_cost_inr,1),6),'status':'proposal_only'})
    candidates.sort(key=lambda c:(-c['score_per_cost'],-c['priority_points'],c['code']))
    for c in candidates:
        if used+c['annual_cost_inr']<=budget_inr:
            selected.append(c);used+=c['annual_cost_inr']
        else:rejected.append(c)
    return {'selected':selected,'not_selected':rejected,'total_annual_cost_inr':used,'budget_inr':budget_inr,'method':'Greedy heuristic by ordinal risk-points per annual control cost. Shared controls costed once. Results are proposals, not validated effectiveness or financial ROI.','data_origin':'synthetic_demo'}

@app.post('/api/v1/financial/calculate')
def financial_calculate(payload:FinancialIn):
    return finance(**payload.model_dump())

@app.get('/api/v1/scenarios')
def scenarios():
    return [{**s,'calculation':finance(s['p_before'],s['loss_before'],s['p_after'],s['loss_after'],s['annual_cost']),'inherent_score':s['inherent_l']*s['inherent_i'],'residual_score':s['residual_l']*s['residual_i'],'data_origin':'synthetic_demo'} for s in SCENARIOS]

@app.post('/api/v1/scenarios/{scenario_code}/run')
def run_scenario(scenario_code:str,payload:ScenarioRunIn,db:Session=Depends(get_db)):
    s=next((x for x in SCENARIOS if x['code']==scenario_code),None)
    if s is None:raise HTTPException(404,'Scenario not found')
    values={k:(getattr(payload,k) if getattr(payload,k) is not None else s[k]) for k in ['p_before','loss_before','p_after','loss_after','annual_cost']}
    result=finance(**values)
    response={'code':s['code'],'name':s['name'],'inputs':values,'calculation':result,'inherent_score':s['inherent_l']*s['inherent_i'],'projected_residual_score':s['residual_l']*s['residual_i'],'data_origin':'synthetic_demo'}
    if payload.persist:
        run=m.ScenarioRun(scenario_code=s['code'],inputs=values,results=result)
        db.add(run);db.commit();db.refresh(run)
        response['run_id']=run.id
    return response

@app.get('/api/v1/reports/assessment/{assessment_id}.csv')
def export_csv(assessment_id:str,db:Session=Depends(get_db)):
    ass,org=assessment_org(db,assessment_id)
    rows=[r for r in list_risks(organization_id=org.id,db=db) if r['assessment_id']==ass.id]
    data=io.StringIO()
    writer=csv.writer(data)
    writer.writerow(['Risk ID','SME','Threat','Asset','Likelihood','Impact','Inherent Score','Inherent Severity','Projected Residual Score','Residual Status','Data Origin'])
    for r in rows:
        writer.writerow([r['id'],org.name,r['threat_name'],r['asset_name'],r['inherent_l'],r['inherent_i'],r['inherent_score'],r['severity'],r['residual_score'],r['residual_status'],'synthetic_demo' if org.is_synthetic else 'user_provided'])
    data.seek(0)
    return StreamingResponse(iter([data.getvalue()]),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename="sme-cra-{org.code}-risk-register.csv"'})

@app.get('/api/v1/reports/assessment/{assessment_id}.xlsx')
def export_xlsx(assessment_id:str,db:Session=Depends(get_db)):
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill,Font,Alignment
    ass,org=assessment_org(db,assessment_id)
    qs=db.query(m.Question).order_by(m.Question.code).all()
    answers=db.query(m.Answer).filter_by(assessment_id=ass.id).all()
    by_code={a.question_code:a for a in answers}
    risks=[r for r in list_risks(organization_id=org.id,db=db) if r['assessment_id']==ass.id]
    wb=Workbook();intro=wb.active;intro.title='Executive Summary'
    for row in [['SME CYBER RISK ANALYTICS',''],['Organization',org.name],['Data source','Synthetic demo' if org.is_synthetic else 'User supplied'],['Assessment ID',ass.id],['Model Version',ass.model_version],['Maturity score',ass.maturity_score],['Completeness',ass.completeness_score],['NOTE','Risk figures are illustrative; not audited or certified.']]:intro.append(row)
    ws=wb.create_sheet('Risk Register');ws.append(['Threat','Asset','Likelihood','Impact','Inherent Score','Severity','Projected Score','Residual Status'])
    for r in risks:ws.append([r['threat_name'],r['asset_name'],r['inherent_l'],r['inherent_i'],r['inherent_score'],r['severity'],r['residual_score'],r['residual_status']])
    ws=wb.create_sheet('Questionnaire');ws.append(['ID','NIST Function','Question','Score','Response','Evidence','Notes'])
    for q in qs:
        a=by_code.get(q.code)
        ws.append([q.code,q.function,q.text,a.score if a else None,a.response_status if a else 'unknown',a.evidence_status if a else '',a.notes if a else ''])
    for ws in wb:
        ws.freeze_panes='A2'
        ws.auto_filter.ref=ws.dimensions if ws.title!='Executive Summary' else 'A1:B8'
        for cell in ws[1]:cell.fill=PatternFill('solid',fgColor='102A43');cell.font=Font(bold=True,color='FFFFFF');cell.alignment=Alignment(wrap_text=True)
        for c in ws.columns:
            letter=c[0].column_letter
            ws.column_dimensions[letter].width=min(70,max(15,max(len(str(x.value or '')) for x in c)+2))
    output=io.BytesIO();wb.save(output);output.seek(0)
    return StreamingResponse(output,media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',headers={'Content-Disposition':f'attachment; filename="sme-cra-{org.code}-assessment.xlsx"'})

@app.get('/api/v1/reports/assessment/{assessment_id}.pdf')
def export_pdf(assessment_id:str,db:Session=Depends(get_db)):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen.canvas import Canvas
    ass,org=assessment_org(db,assessment_id)
    risks=[r for r in list_risks(organization_id=org.id,db=db) if r['assessment_id']==ass.id]
    content=io.BytesIO();c=Canvas(content,pagesize=A4);w,h=A4
    def line(text,y,sz=10):
        c.setFont('Helvetica',sz);c.drawString(42,y,str(text)[:100]);return y-19
    y=h-58;c.setFont('Helvetica-Bold',17);c.drawString(42,y,'SME Cybersecurity Risk Assessment');y-=33
    for text in [f'Organization: {org.name}',f'Data: {"Synthetic demonstration" if org.is_synthetic else "User supplied"}',f'Assessment model: {ass.model_version}',f'Maturity: {ass.maturity_score}% | Completeness: {ass.completeness_score}%',f'Risk records: {len(risks)}']:
        y=line(text,y)
    y-=20;c.setFont('Helvetica-Bold',12);c.drawString(42,y,'Priority risks');y-=25
    for r in risks:
        if y<90:c.showPage();y=h-55
        y=line(f'{r["severity"]}: {r["threat_name"]} | Score {r["inherent_score"]}/25 | Projected {r["residual_score"]}',y,10)
    y-=25
    if y<105:c.showPage();y=h-55
    for notice in ['PROJECT DEMONSTRATION / EDUCATIONAL DECISION SUPPORT','Risk scores are project-defined, not certified NIST ratings.','Projected residual risks assume unverified control effectiveness.','Published research evidence is separate from synthetic SME records.']:
        y=line(notice,y,9)
    c.save();content.seek(0)
    return StreamingResponse(content,media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="sme-cra-{org.code}-assessment.pdf"'})
