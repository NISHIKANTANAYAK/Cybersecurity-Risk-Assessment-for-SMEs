"""Curated v1 question, threat, control and scenario catalogues."""
QUESTIONS={
'GV':[
'Has management assigned an accountable owner for cybersecurity risk?',
'Does the organization have an approved cybersecurity policy?',
'Are cybersecurity risks formally assessed annually and after major technology changes?',
'Is a cybersecurity budget or spending plan documented?',
'Are responsibilities for supplier and third-party security defined?',
'Are applicable regulatory, contractual and incident-reporting obligations reviewed?'],
'ID':[
'Is there an updated inventory of laptops, servers, network devices and other IT assets?',
'Are applications, SaaS platforms and cloud services inventoried?',
'Has the organization identified sensitive customer, employee and financial information?',
'Are critical business processes and IT dependencies documented?',
'Do critical assets have identified owners and importance ratings?',
'Are major suppliers and technology dependencies assessed for risk?'],
'PR':[
'Is MFA enforced for email, administrative and critical business accounts?',
'Are access rights restricted according to employees’ responsibilities?',
'Are employee accounts reviewed when people join, change roles or leave?',
'Are operating systems, software and devices patched on a schedule?',
'Are endpoints protected by centrally managed security tools?',
'Is sensitive business data protected by access controls and encryption?'],
'DE':[
'Are relevant security logs collected and retained for review?',
'Are endpoint or security alerts monitored and investigated?',
'Can suspicious login attempts and unusual account activity be identified?',
'Are unusual payments, privileged actions and sensitive transactions reviewed?',
'Are critical cloud and system configuration changes monitored?',
'Is security monitoring reviewed at a documented frequency with clear ownership?'],
'RS':[
'Is there a documented cybersecurity incident response plan?',
'Are internal and external incident-response contacts identified?',
'Are incidents classified, prioritized and recorded using a defined procedure?',
'Are procedures available to isolate compromised accounts, devices or systems?',
'Is there a communication and reporting plan for stakeholders and regulators if required?',
'Has the organization conducted an incident-response exercise or tabletop test?'],
'RC':[
'Is there an approved backup and recovery policy?',
'Are critical backups appropriately segregated, protected or held offline?',
'Are backups periodically restored to verify recovery?',
'Are recovery time and data-loss limits defined for critical services?',
'Are business continuity or manual alternative procedures available?',
'Are recovery plans reviewed after incidents and exercises?']}
THREATS=[
('TH01','Phishing and credential theft','Identity'),('TH02','Business email compromise','Fraud'),
('TH03','Ransomware','Malware'),('TH04','Data leakage or exfiltration','Data'),
('TH05','Cloud misconfiguration','Cloud'),('TH06','Application/API exploitation','Application'),
('TH07','Insider misuse','Insider'),('TH08','Third-party compromise','Supply chain'),
('TH09','Denial of service','Availability'),('TH10','Endpoint malware','Malware'),
('TH11','Privileged-account misuse','Identity'),('TH12','Business continuity failure','Recovery')]
CONTROLS=[
('C01','Multifactor authentication',['TH01','TH02','TH11'],35000,1,0),
('C02','Payment callback verification',['TH02'],5000,1,1),
('C03','Phishing awareness training',['TH01','TH02'],15000,1,0),
('C04','Managed endpoint protection',['TH03','TH10'],75000,1,0),
('C05','Patch management',['TH03','TH06','TH10'],30000,1,0),
('C06','Segregated tested backups',['TH03','TH12'],75000,0,1),
('C07','Data encryption and access controls',['TH04','TH05'],55000,1,0),
('C08','Quarterly access reviews',['TH04','TH07','TH11'],25000,1,0),
('C09','Centralized logging and alerting',['TH01','TH04','TH11'],40000,1,0),
('C10','Web application protection',['TH06','TH09'],50000,1,0),
('C11','Incident response tabletop exercise',['TH03','TH08','TH12'],20000,0,1),
('C12','Supplier risk review',['TH08'],35000,1,0),
('C13','Cloud configuration reviews',['TH05'],30000,1,0),
('C14','Recovery time planning',['TH03','TH12'],30000,0,1),
('C15','Privileged account monitoring',['TH07','TH11'],35000,1,0)]
SCENARIOS=[
{'code':'SC01','name':'Business Email Compromise','company':'Shakti Trading Services','sector':'Wholesale','employees':60,'threat_code':'TH02','control_codes':['C01','C02','C03'], 'inherent_l':4,'inherent_i':4,'residual_l':2,'residual_i':3,'p_before':.30,'loss_before':800000,'p_after':.12,'loss_after':600000,'annual_cost':40000,'description':'Compromised email and fraudulent vendor banking instructions.'},
{'code':'SC02','name':'Manufacturing Ransomware','company':'Bharat Precision Components','sector':'Manufacturing','employees':110,'threat_code':'TH03','control_codes':['C04','C05','C06'], 'inherent_l':5,'inherent_i':5,'residual_l':3,'residual_i':4,'p_before':.20,'loss_before':2500000,'p_after':.08,'loss_after':1400000,'annual_cost':180000,'description':'Malware interrupts production systems and shared files.'},
{'code':'SC03','name':'Healthcare Data Exposure','company':'CareBridge Diagnostic Centre','sector':'Healthcare','employees':45,'threat_code':'TH04','control_codes':['C07','C08','C09'], 'inherent_l':4,'inherent_i':5,'residual_l':2,'residual_i':4,'p_before':.18,'loss_before':1800000,'p_after':.07,'loss_after':1000000,'annual_cost':120000,'description':'Misconfigured systems expose sensitive patient data.'},
{'code':'SC04','name':'E-commerce Account Compromise','company':'NovaKart Online Retail','sector':'E-commerce','employees':75,'threat_code':'TH11','control_codes':['C01','C10','C15'], 'inherent_l':4,'inherent_i':4,'residual_l':2,'residual_i':3,'p_before':.25,'loss_before':900000,'p_after':.10,'loss_after':600000,'annual_cost':75000,'description':'Administrative access to sales platform compromised.'},
{'code':'SC05','name':'Third-party Supply Chain Compromise','company':'Aster Professional IT Services','sector':'IT services','employees':95,'threat_code':'TH08','control_codes':['C08','C11','C12'], 'inherent_l':3,'inherent_i':4,'residual_l':2,'residual_i':3,'p_before':.15,'loss_before':1000000,'p_after':.08,'loss_after':700000,'annual_cost':70000,'description':'External integration introduces client service exposure.'}]
