"""Index observed examples and counterexamples. No classification changes the measured scores."""
from collections import defaultdict
from itertools import groupby
from pathlib import Path
import csv
from panel import load,read,table
from questions import FIELDS
def address(r):
    return '/'.join(r[k]for k in ('id','play','wording','field','operator'))
def how(r):return r['book']+'-'+r['method']
FILTERS={
   'later_length':('Later start read as duration','For the later start, independent words selected length.'),
   'later_end':('Later start read as finish','For the later start, independent words selected end.'),
   'letters_fix':('Joint letter fixed the operation','Map A. The two separate letters gave a wrong program. One letter was exact.'),
   'letters_loss':('Joint letter lost the operation','Map A. Both independent letter choices were correct. One letter gave a wrong program.'),
   'words_fix':('Quantity first fixed the operation','Both words were correct together after an independent component failed.'),
   'words_loss':('Quantity first lost the operation','Independent words were correct but the quantity-first path was wrong.'),
   'order':('Word order changed the operation','Putting the comparison before the quantity changed the selected operation.'),
   'reverse_fix':('Comparison first fixed the operation','The comparison-first response was exact after independent words missed.'),
   'reverse_loss':('Comparison first lost the operation','The comparison-first response missed after correct independent words.'),
   'incidental':('Right answer, wrong operation','Independent words produced the winning ID using a different calculation.'),
   'cancel':('Two errors cancelled','Independent words got both components wrong and returned the correct ID.'),
   'shortcut':('The wrong quantity failed','Independent words selected a wrong quantity with the correct comparison and lost the answer.'),
   'reassign':('Different letters changed the meaning','The full operation differs after only the mapping of the letters changes.'),
   'unchanged':('Same letter, different operation','Qwen returned the same joint letter despite a complete reassignment.'),
   'copy_error':('Could not copy the operation','With the calculation specified, the joint letter gave a different program on map A.'),
   'tree_gain':('Full search fixed the operation','Searching all quantity-first paths recovered the correct operation.'),
   'tree_loss':('Full search lost the operation','Searching all quantity-first paths lost a correct greedy operation.'),
   'direct_only':('Direct answer alone succeeded','Direct ID succeeded while the two letter and three plain-word main methods failed.'),
   'all_wrong':('All main answers failed','The direct answer and the five main executed answers were wrong.'),
   'all_exact':('All main operations were exact','Both letter methods with map A and all three main word methods selected the requested operation.'),
   'new_wording':('Rephrasing changed the operation','Independent words chose a different operation on the alternate wording.'),
   'playback':('Reversal changed the operation','Independent words selected a different operation on reverse playback.'),
   'text_change':('Removing frames changed the operation','The same short text without images produced a different operation using independent words.'),
   'conflict':('All other quantities conflict','The later starting action finished earlier, lasted fewer frames and occurred fewer times.'),
   'nested':('Start and finish disagree','The later start belongs to the action that finished earlier.')
}
def group_rows(name):
    with Path(name).open(encoding='utf8',newline='')as f:
        for code,block in groupby(csv.DictReader(f),key=lambda x:x['id']):
            cases=defaultdict(dict)
            for r in block:
                case=cases[address(r)]
                assert how(r)not in case
                case[how(r)]=r
            assert len(cases)==64
            yield code,cases
def program(r):return (r['quantity'],r['comparison'])
def flags(key,cases):
    paths=cases[key];code,play,w,q,op=key.split('/')
    main=w in ('short','alternate')
    mark=[]
    def add(k,check):
        assert k in FILTERS
        if check:mark.append(k)
    def same(z):return z['exact']=='1'
    def hit(z):return z['answer_ok']=='1'
    s,j=paths['A-separate'],paths['A-joint']
    if 'B-joint'in paths:
        b=paths['B-joint']
        add('reassign',program(j)!=program(b))
        if w=='copy':add('copy_error',not same(j))
    if q=='start'and main:
        add('conflict',all(j['conflict_'+f]=='1'for f in FIELDS[1:]))
        add('nested',j['conflict_end']=='1')
    if not main:return mark
    p,t,u,v=[paths['words-'+m]for m in ('plain','q_first','o_first','q_tree')]
    add('later_length',q=='start'and op=='max'and p['quantity']=='length')
    add('later_end',q=='start'and op=='max'and p['quantity']=='end')
    for tag,a,b in [('letters',s,j),('words',p,t),('reverse',p,u),('tree',t,v)]:
        add(tag+'_fix'if tag!='tree'else'tree_gain',not same(a)and same(b))
        add(tag+'_loss',same(a)and not same(b))
    add('order',program(t)!=program(u))
    add('incidental',hit(p)and not same(p))
    add('cancel',hit(p)and p['quantity_ok']==p['comparison_ok']=='0')
    add('shortcut',not hit(p)and p['quantity_ok']=='0'and p['comparison_ok']=='1')
    add('all_exact',all(same(z)for z in (p,t,u,s,j)))
    if not any(hit(z)for z in (p,t,u,s,j)):
        add('all_wrong'if not hit(paths['words-direct'])else'direct_only',True)
    def get(newplay,neww):return cases['/'.join((code,newplay,neww,q,op))]['words-plain']
    if w=='short':
        add('new_wording',program(get(play,'alternate'))!=program(p))
        add('text_change',program(get(play,'text'))!=program(p))
    if play=='forward':add('playback',program(get('reverse',w))!=program(p))
    return mark
def build():
    rows=[];found=defaultdict(list)
    for (code,cases),(alt,other)in zip(group_rows('routes.csv'),group_rows('routes_last.csv'),strict=True):
        assert code==alt
        menus=next(x['menus']for x in BOOK if x['id']==code)
        for key,paths in cases.items():
            first=paths['A-joint']
            labels=flags(key,cases)
            if 'B-joint'in paths:
                a=' '.join(program(first));b=' '.join(program(paths['B-joint']))
                if menus['A']['program'][a]==menus['B']['program'][b]:
                    assert a!=b;labels.append('unchanged')
            ties=[route for route,z in paths.items()if (program(z),z['answer'])!=(program(other[key][route]),other[key][route]['answer'])]
            for v in labels:found[v].append(key)
            rows.append(dict(case=key,flags=' '.join(labels),tie_changes=' '.join(ties),reference=first['reference']))
    table('case_flags.csv',rows)
    notes=[]
    for k,(label,meaning)in FILTERS.items():
        cases=found[k]
        notes.append(dict(pattern=k,label=label,description=meaning,questions=len(cases),recordings=len({x[:4]for x in cases}),
                    example=('Explore.html#'+cases[0])if cases else''))
    table('case_notes.csv',notes)
    print('Indexed',len(rows),'questions.',sum(bool(x['example'])for x in notes),'patterns with examples.')
if __name__=='__main__':
    BOOK=load('inputs.json')
    build()
