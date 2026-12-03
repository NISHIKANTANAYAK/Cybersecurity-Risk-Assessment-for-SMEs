"""Explainable project-defined scoring rules (not an official NIST score)."""
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict

WEIGHTS={'GV':.15,'ID':.15,'PR':.25,'DE':.15,'RS':.15,'RC':.15}
SEVERITIES=[(4,'Low'),(9,'Moderate'),(16,'High'),(25,'Critical')]

def round_half_up(x): return int(Decimal(str(x)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def clamp(value, lower=1, upper=5): return max(lower,min(upper,value))
def severity(score):
    return next(label for threshold,label in SEVERITIES if score<=threshold)

def maturity(questions, answers):
    by_code={a.question_code:a for a in answers}
    grouped=defaultdict(list)
    complete=0
    unknown=[]
    verified=0
    for q in questions:
        a=by_code.get(q.code)
        if a and a.response_status=='na' and a.notes.strip():
            complete+=1
            continue
        if a and a.response_status=='scored' and a.score is not None and 0<=a.score<=4:
            grouped[q.function].append(a.score)
            complete+=1
            verified+=int(a.evidence_status=='verified')
        else:
            unknown.append(q.code)
    functions={key:(round(sum(grouped[key])*100/(4*len(grouped[key])),2) if grouped[key] else None) for key in WEIGHTS}
    available=sum(WEIGHTS[k] for k,v in functions.items() if v is not None)
    overall=round(sum(WEIGHTS[k]*v for k,v in functions.items() if v is not None)/available,2) if available else None
    completeness=round(100*complete/len(questions),2) if questions else 0
    return {'maturity_score':overall,'completeness_score':completeness,'functions':functions,'unknown_questions':unknown,'verified_answers':verified,'is_provisional':completeness<80 or bool(unknown)}

def risk(exposure, control_gap, threat_activity, impacts, residual_l=None, residual_i=None):
    for value in [exposure,threat_activity,*impacts]:
        if not 1<=value<=5: raise ValueError('Ratings must be in [1,5]')
    if not 1<=control_gap<=5: raise ValueError('Control gap must be in [1,5]')
    l=clamp(round_half_up(.30*exposure+.50*control_gap+.20*threat_activity))
    i=max(impacts)
    score=l*i
    result={'likelihood':l,'impact':i,'score':score,'severity':severity(score),'formula_version':'1.0'}
    if residual_l is not None and residual_i is not None:
        if not (1<=residual_l<=5 and 1<=residual_i<=5): raise ValueError('Residual ratings must be in [1,5]')
        result['residual_likelihood']=residual_l
        result['residual_impact']=residual_i
        result['residual_score']=residual_l*residual_i
        result['residual_severity']=severity(residual_l*residual_i)
    return result

def finance(p_before,loss_before,p_after,loss_after,annual_cost):
    if any(p<0 or p>1 for p in [p_before,p_after]): raise ValueError('Probabilities must be between 0 and 1')
    if any(v<0 for v in [loss_before,loss_after,annual_cost]): raise ValueError('Amounts must be nonnegative')
    eal_before=round(p_before*loss_before,2)
    eal_after=round(p_after*loss_after,2)
    reduction=round(eal_before-eal_after,2)
    net=round(reduction-annual_cost,2)
    return {'eal_before_inr':eal_before,'eal_after_inr':eal_after,'loss_reduction_inr':reduction,
            'annual_control_cost_inr':annual_cost,'net_annual_benefit_inr':net,
            'roi_percent':round(100*net/annual_cost,2) if annual_cost else None,
            'assumptions':'Illustrative scenario probabilities and loss values; not observed rates or official forecasts.'}
