from engine import decide
from metrics import parse
import re
def answers(direct,focus,location,q,question):
    d=parse(direct)
    f=parse(focus)
    x=decide(d,location,q)
    valid=q['letters']
    first=d if d in valid else f
    hybrid=x['execution'] if q['order_only'] and x['status']=='unique' else first
    # Additional policy tests exact execution for original questions with no direct answer.
    backup=hybrid
    if backup not in valid and x['execution'] in valid and not question.lower().startswith('why'):
        backup=x['execution']
    return dict(direct=d,focus=f,strict=x['execution'],selective=x['selective'],retry=first,hybrid=hybrid,backup=backup),x
