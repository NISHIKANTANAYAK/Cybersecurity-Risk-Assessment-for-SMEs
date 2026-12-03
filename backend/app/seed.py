"""Deterministic, idempotent demo data: all organizations and risk records are synthetic."""
import random
from datetime import date
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Organization, Asset, Question, Assessment, Answer, Threat, Risk, Control, Source, Statistic, CaseStudy
from .catalog import QUESTIONS,THREATS,CONTROLS
from .scoring import maturity, risk

SOURCES=[
('R01','SME Digital Insights on Cybersecurity 2026','Tata Tele Business Services / CyberMedia Research','https://www.tatatelebusiness.com/whitepapers/from-reactive-to-real-time-the-strategic-imperative-for-sme-cybersecurity/',2026,'800 IT decision-makers and business leaders in Indian SMEs','Survey proportions are not annual individual-company event probabilities.'),
('R02','Assistance to States to Tackle Cyber Incidents','Government of India / CERT-In','https://www.pib.gov.in/PressReleasePage.aspx?PRID=2244504&lang=1',2026,'Cyber security incidents reported to or tracked by CERT-In, all sectors India','Administrative incident counts; not an SME-only denominator. CERT-In does not maintain estimated incident financial losses.'),
('R03','Cyber Security Breaches Survey 2025/2026','UK Government / DSIT and Home Office','https://www.gov.uk/government/statistics/cyber-security-breaches-survey-20252026/cyber-security-breaches-survey-20252026',2026,'UK businesses, including small and medium size segments','12-month survey prevalence; UK size definitions differ from India MSME investment/turnover classification.'),
('R04','NIST Cybersecurity Framework 2.0 Small Business Quick-Start Guide','NIST','https://csrc.nist.gov/pubs/sp/1300/final',2024,'Small and medium businesses','Framework guidance; SME-CRA scoring weights and thresholds are project-defined.'),
('R05','OCR HIPAA Ransomware Investigation with Neurology Practice','US Department of Health and Human Services','https://www.hhs.gov/press-room/ocr-hipaa-racap-np.html',2025,'Comprehensive Neurology, PC','Documented 2020 ransomware incident with a 2025 settlement; separate incident and publication dates.'),
('R06','OCR Cybersecurity Investigation with Vision Upright MRI','US Department of Health and Human Services','https://www.hhs.gov/press-room/hhs-hipaa-investigate-vum.html',2025,'Vision Upright MRI (small healthcare provider)','Unsecured medical imaging server breach; regulatory settlement, not financial loss measurement.'),
('R07','OCR Phishing Attack Breach with PIH Health','US Department of Health and Human Services','https://www.hhs.gov/press-room/ocr-hipaa-racap-pih.html',2025,'PIH Health (larger healthcare network)','Cross-size comparator, not an SME case; phishing and regulatory consequences.'),
('R08','OAIC Qantas 2025 data incident inquiry','Office of the Australian Information Commissioner','https://www.oaic.gov.au/news/media-centre/privacy-commissioner-completes-preliminary-inquiries-into-qantas-2025-data-incident',2026,'Qantas Airways (large enterprise, not SME)','Third-party social engineering comparator. OAIC inquiry did not find omissions or failings in Qantas pre-breach protection measures.'),
]
STATS=[
('R01','SMEs reporting cyber incident in preceding 24 months',40,'percent','2024–2026','India','Surveyed SMEs'),
('R01','SMEs identifying lack of security expertise',45,'percent','2026','India','Surveyed SMEs'),
('R01','SMEs planning increased cybersecurity investment',84,'percent','2026','India','Surveyed SMEs'),
('R01','SMEs continuously monitoring cybersecurity',12,'percent','2026','India','Surveyed SMEs'),
('R02','CERT-In cybersecurity incidents tracked',1402809,'count','2021','India','All incidents tracked'),
('R02','CERT-In cybersecurity incidents tracked',1391457,'count','2022','India','All incidents tracked'),
('R02','CERT-In cybersecurity incidents tracked',1592917,'count','2023','India','All incidents tracked'),
('R02','CERT-In cybersecurity incidents tracked',2041360,'count','2024','India','All incidents tracked'),
('R02','CERT-In cybersecurity incidents tracked',2944248,'count','2025','India','All incidents tracked'),
('R03','Small businesses reporting cyber breaches or attacks',46,'percent','2025/2026','United Kingdom','Small businesses surveyed'),
('R03','Medium businesses reporting cyber breaches or attacks',65,'percent','2025/2026','United Kingdom','Medium businesses surveyed')]
SECTORS=[('Manufacturing',6),('Retail / E-commerce',6),('Healthcare',5),('Education',4),('Professional Services',5),('IT / Technology Services',4)]
RISK_MAPPINGS=[('TH01','Email accounts','PR',0),('TH02','Finance email','PR',0),('TH03','Shared business files','RC',2),('TH04','Customer records','PR',1),('TH06','Public web application','DE',3),('TH08','Supplier integration','GV',4)]

def seed(session:Session):
    for fn, prompts in QUESTIONS.items():
        for n,p in enumerate(prompts,1):
            code=f'{fn}{n:02d}'
            if not session.get(Question,code): session.add(Question(code=code,function=fn,text=p))
    for code,name,cat in THREATS:
        if not session.get(Threat,code): session.add(Threat(code=code,name=name,category=cat,description=f'Security exposure involving {name.lower()}'))
    for code,name,threats,cost,l_step,i_step in CONTROLS:
        if not session.get(Control,code): session.add(Control(code=code,name=name,description='Illustrative SME control. Effectiveness and price depend on actual implementation.',threat_codes=threats,annual_cost_inr=cost,likelihood_step=l_step,impact_step=i_step))
    for code,title,publisher,url,year,population,note in SOURCES:
        if not session.get(Source,code): session.add(Source(code=code,title=title,publisher=publisher,url=url,year=year,population=population,methodology_note=note))
    session.flush()
    if not session.query(Statistic).first():
        for source_code,metric,value,unit,period,geography,denominator in STATS:
            session.add(Statistic(source_code=source_code,metric=metric,value=value,unit=unit,period=period,geography=geography,denominator=denominator))
    if not session.get(CaseStudy,'CASE01'):
        session.add(CaseStudy(code='CASE01',organization='Comprehensive Neurology, PC',sector='Healthcare',incident_date=date(2020,12,14),publication_date=date(2025,4,25),summary='Small NY neurology practice experienced ransomware affecting around 6,800 individuals.',consequence='HHS identified deficient risk analysis; organization entered $25,000 settlement and corrective plan. Settlement is not an admission of liability.',financial_loss=None,currency='USD',source_url='https://www.hhs.gov/press-room/ocr-hipaa-racap-np.html'))
    if not session.get(CaseStudy,'CASE02'):
        session.add(CaseStudy(code='CASE02',organization='Vision Upright MRI',sector='Healthcare — small provider',incident_date=None,publication_date=date(2025,5,15),summary='Unsecured server containing medical images of 21,778 individuals was breached.',consequence='HHS regulatory investigation and corrective settlement obligations; breach cost not reported in this source.',financial_loss=None,currency=None,source_url='https://www.hhs.gov/press-room/hhs-hipaa-investigate-vum.html'))
    if not session.get(CaseStudy,'CASE03'):
        session.add(CaseStudy(code='CASE03',organization='PIH Health',sector='Healthcare — large comparator',incident_date=None,publication_date=date(2025,4,23),summary='Phishing attack compromised email accounts and affected nearly 200,000 individuals.',consequence='HHS settlement of $600,000 and corrective action plan concerning potential HIPAA violations. Larger organization; not SME-specific evidence.',financial_loss=None,currency='USD',source_url='https://www.hhs.gov/press-room/ocr-hipaa-racap-pih.html'))
    if not session.get(CaseStudy,'CASE04'):
        session.add(CaseStudy(code='CASE04',organization='Qantas Airways',sector='Airline — large comparator',incident_date=None,publication_date=date(2026,7,16),summary='Third-party provider social engineering attack resulted in unauthorized access to personal information of approximately five million Australians.',consequence='Regulatory inquiry, privacy exposure and response effort. OAIC said preliminary inquiries did not reveal omissions or failings in Qantas safeguards; do not infer negligence.',financial_loss=None,currency=None,source_url='https://www.oaic.gov.au/news/media-centre/privacy-commissioner-completes-preliminary-inquiries-into-qantas-2025-data-incident'))
    session.flush()
    rng=random.Random(20261116)
    count=0
    for sector,total in SECTORS:
        for idx in range(total):
            count+=1
            code=f'SME{count:03d}'
            org=session.query(Organization).filter_by(code=code).first()
            if org: continue
            employees=rng.randint(14,200)
            org=Organization(code=code,name=f'{sector.split()[0].replace("/", "")} Enterprise {count:02d} (Demo)',sector=sector,employee_count=employees,annual_turnover_inr=rng.randint(70,2500)*100000,investment_inr=rng.randint(5,700)*100000,annual_it_budget_inr=rng.randint(2,20)*100000,annual_cyber_budget_inr=rng.randint(1,8)*10000,is_synthetic=True)
            session.add(org);session.flush()
            asset_list=[]
            for asset_name,atype,crit,exposed in [('Business email','SaaS',4,True),('Customer data','Database',5,False),('Operations files','File server',5,False),('Web services','Web app',3,True),('Supplier integration','Integration',4,True),('Employee devices','Endpoint',3,True)]:
                a=Asset(organization_id=org.id,name=asset_name,asset_type=atype,criticality=crit,internet_exposed=exposed)
                session.add(a);session.flush();asset_list.append(a)
            assessment=Assessment(organization_id=org.id,status='reviewed')
            session.add(assessment);session.flush()
            answers=[]
            for fn,prompts in QUESTIONS.items():
                baseline=2 if sector in ['Healthcare','IT / Technology Services'] else 1
                for i,_ in enumerate(prompts,1):
                    score=max(0,min(4,baseline+rng.choice([-1,0,0,1,1,2])))
                    an=Answer(assessment_id=assessment.id,question_code=f'{fn}{i:02d}',score=score,response_status='scored',evidence_status='self_reported',notes='Generated synthetic demo response')
                    session.add(an);answers.append(an)
            computed=maturity(session.query(Question).all(),answers)
            assessment.maturity_score=computed['maturity_score'];assessment.completeness_score=computed['completeness_score']
            answers_by_function={fn:[a.score for a in answers if a.question_code.startswith(fn)] for fn in QUESTIONS}
            for i,(threat_code,title,fn,asset_index) in enumerate(RISK_MAPPINGS):
                gap=max(1,min(5,5-sum(answers_by_function[fn])/len(answers_by_function[fn])))
                exposure=rng.randint(2,5)
                activity=rng.randint(2,5)
                impacts=[rng.randint(2,5) for _ in range(5)]
                scored=risk(exposure,gap,activity,impacts)
                rl=max(1,scored['likelihood']-1)
                ri=max(1,scored['impact']-(1 if i%3==0 else 0))
                session.add(Risk(assessment_id=assessment.id,asset_id=asset_list[asset_index].id,threat_code=threat_code,title=f'{title}: {threat_code} exposure',exposure=exposure,threat_activity=activity,control_gap=round(gap,2),impact_financial=impacts[0],impact_operational=impacts[1],impact_privacy=impacts[2],impact_legal=impacts[3],impact_reputation=impacts[4],inherent_l=scored['likelihood'],inherent_i=scored['impact'],inherent_score=scored['score'],residual_l=rl,residual_i=ri,residual_score=rl*ri,residual_status='projected',notes='Synthetic scenario assumptions; projected controls have not been independently verified.'))
    session.commit()

def main():
    with SessionLocal() as session:
        seed(session)
        print('Seed completed: 36 questions, 30 synthetic SMEs, 1080 answers, 180 risk records, 5 financial scenarios')

if __name__=='__main__': main()
