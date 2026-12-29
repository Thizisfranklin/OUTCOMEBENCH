"""Deterministic checks for fictional records. No customer data or payment writes."""
from typing import Literal
from pydantic import BaseModel, ConfigDict


class Evidence(BaseModel):
    model_config=ConfigDict(extra='forbid')
    workflow: Literal['Duplicate','Pending','Refund']
    status: Literal['pending','posted','processing','released','reversed','two captures','unknown']
    ledger: Literal['consistent','conflict','unavailable']
    overdue: bool
    investigation: bool


def triage(case: Evidence):
    allowed={'Duplicate':{'pending','reversed'},'Pending':{'pending','released'},
             'Refund':{'processing','posted'}}
    reasons=[]
    if case.ledger!='consistent':
        reasons.append('Ledger records disagree' if case.ledger=='conflict' else 'Ledger unavailable')
    if case.overdue:
        reasons.append('Resolution deadline passed')
    if case.status=='unknown':
        reasons.append('Missing status')
    if case.investigation and case.workflow!='Duplicate':
        reasons.append('Check the existing investigation')
    if not case.investigation and case.status not in allowed[case.workflow] and case.status!='unknown':
        reasons.append('Verify '+case.status+' for this workflow')
    action='review' if reasons else ('case update' if case.investigation else case.status)
    return {'action':action,'reasons':reasons,'evidence':case.model_dump()}


if __name__=='__main__':
    import itertools, json
    from typing import get_args
    from pathlib import Path
    sets=[get_args(f.annotation) or (False,True) for f in Evidence.model_fields.values()]
    rows=[triage(Evidence(**dict(zip(Evidence.model_fields,row)))) for row in itertools.product(*sets)]
    Path('results/triage.json').write_text(json.dumps(rows,separators=(',',':')))
