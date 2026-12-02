"""Relational schema for the local-first SME cybersecurity risk analytics MVP."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Date, Text, ForeignKey, UniqueConstraint, JSON
from .db import Base

def new_id(): return str(uuid.uuid4())
def utcnow(): return datetime.now(timezone.utc)

class Organization(Base):
    __tablename__ = 'organizations'
    id = Column(String(36), primary_key=True, default=new_id)
    code = Column(String(30), unique=True, nullable=False)
    name = Column(String(150), nullable=False)
    sector = Column(String(60), nullable=False)
    employee_count = Column(Integer, nullable=False)
    annual_turnover_inr = Column(Float, nullable=False, default=0)
    investment_inr = Column(Float, nullable=False, default=0)
    annual_it_budget_inr = Column(Float, nullable=False, default=0)
    annual_cyber_budget_inr = Column(Float, nullable=False, default=0)
    is_synthetic = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

class Asset(Base):
    __tablename__ = 'assets'
    id = Column(String(36), primary_key=True, default=new_id)
    organization_id = Column(String(36), ForeignKey('organizations.id'), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    asset_type = Column(String(60), nullable=False)
    criticality = Column(Integer, default=3, nullable=False)
    internet_exposed = Column(Boolean, default=False, nullable=False)

class Question(Base):
    __tablename__ = 'questionnaire_items'
    code = Column(String(8), primary_key=True)
    function = Column(String(12), nullable=False)
    text = Column(Text, nullable=False)
    version = Column(String(15), nullable=False, default='1.0')

class Assessment(Base):
    __tablename__ = 'assessments'
    id = Column(String(36), primary_key=True, default=new_id)
    organization_id = Column(String(36), ForeignKey('organizations.id'), nullable=False, index=True)
    status = Column(String(20), default='draft', nullable=False)
    model_version = Column(String(15), default='1.0', nullable=False)
    maturity_score = Column(Float, nullable=True)
    completeness_score = Column(Float, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

class Answer(Base):
    __tablename__ = 'assessment_answers'
    id = Column(String(36), primary_key=True, default=new_id)
    assessment_id = Column(String(36), ForeignKey('assessments.id'), nullable=False, index=True)
    question_code = Column(String(8), ForeignKey('questionnaire_items.code'), nullable=False)
    score = Column(Integer, nullable=True)
    response_status = Column(String(12), nullable=False, default='scored')
    evidence_status = Column(String(20), nullable=False, default='self_reported')
    notes = Column(Text, default='', nullable=False)
    __table_args__ = (UniqueConstraint('assessment_id','question_code',name='uq_assessment_question'),)

class Threat(Base):
    __tablename__ = 'threats'
    code = Column(String(10), primary_key=True)
    name = Column(String(100), nullable=False)
    category = Column(String(75), nullable=False)
    description = Column(Text, nullable=False)

class Risk(Base):
    __tablename__ = 'risks'
    id = Column(String(36), primary_key=True, default=new_id)
    assessment_id = Column(String(36), ForeignKey('assessments.id'), nullable=False, index=True)
    asset_id = Column(String(36), ForeignKey('assets.id'), nullable=False)
    threat_code = Column(String(10), ForeignKey('threats.code'), nullable=False)
    title = Column(String(180), nullable=False)
    exposure = Column(Integer, nullable=False)
    threat_activity = Column(Integer, nullable=False)
    control_gap = Column(Float, nullable=False)
    impact_financial = Column(Integer, nullable=False)
    impact_operational = Column(Integer, nullable=False)
    impact_privacy = Column(Integer, nullable=False)
    impact_legal = Column(Integer, nullable=False)
    impact_reputation = Column(Integer, nullable=False)
    inherent_l = Column(Integer, nullable=False)
    inherent_i = Column(Integer, nullable=False)
    inherent_score = Column(Integer, nullable=False)
    residual_l = Column(Integer, nullable=True)
    residual_i = Column(Integer, nullable=True)
    residual_score = Column(Integer, nullable=True)
    residual_status = Column(String(20), default='none', nullable=False)
    status = Column(String(20), default='open', nullable=False)
    notes = Column(Text, default='', nullable=False)

class Control(Base):
    __tablename__ = 'controls'
    code = Column(String(10), primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    threat_codes = Column(JSON, nullable=False)
    annual_cost_inr = Column(Float, nullable=False)
    likelihood_step = Column(Integer, nullable=False, default=0)
    impact_step = Column(Integer, nullable=False, default=0)

class Source(Base):
    __tablename__ = 'sources'
    code = Column(String(10), primary_key=True)
    title = Column(Text, nullable=False)
    publisher = Column(String(140), nullable=False)
    url = Column(Text, nullable=False)
    year = Column(Integer, nullable=False)
    population = Column(Text, nullable=False)
    methodology_note = Column(Text, nullable=False)

class Statistic(Base):
    __tablename__ = 'source_statistics'
    id = Column(String(36), primary_key=True, default=new_id)
    source_code = Column(String(10), ForeignKey('sources.code'), nullable=False)
    metric = Column(String(140), nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String(40), nullable=False)
    period = Column(String(25), nullable=False)
    geography = Column(String(45), nullable=False)
    denominator = Column(String(160), nullable=False)

class CaseStudy(Base):
    __tablename__ = 'case_studies'
    code = Column(String(12), primary_key=True)
    organization = Column(String(160), nullable=False)
    sector = Column(String(90), nullable=False)
    incident_date = Column(Date, nullable=True)
    publication_date = Column(Date, nullable=True)
    summary = Column(Text, nullable=False)
    consequence = Column(Text, nullable=False)
    financial_loss = Column(Float, nullable=True)
    currency = Column(String(3), nullable=True)
    source_url = Column(Text, nullable=False)

class ScenarioRun(Base):
    __tablename__ = 'scenario_runs'
    id = Column(String(36), primary_key=True, default=new_id)
    scenario_code = Column(String(10), nullable=False)
    inputs = Column(JSON, nullable=False)
    results = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
