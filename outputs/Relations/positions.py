"""Exploratory coding and question-order diagnostics on locked predictions, no new probes."""
from collections import Counter,defaultdict
from panel import read,load,table
from questions import CORE,alias
from examples import key
from pathlib import Path
NAMES=('id','row','letter','recipe','given_id','given_row','given_letter','input1','input2')
def run(n=144):
    books={r['id']:r for r in load('inputs.json')[:n]}
    positions=defaultdict(Counter);moves=defaultdict(Counter);repeat=Counter()
    entries={}
    for r in read('programs.csv'):
        code,v,m,o=key(r)
        if v.startswith('tie'):continue
        facts,(a,b)=alias(books[code],v)
        assert (facts[a]['id'],facts[b]['id'])==(r['first'],r['second'])
        lookup={f['id']:f for f in facts}
        by_code=sorted(lookup)
        def coordinates(event):
            if event=='X':return ('X',)*5
            mark=lookup[event]
            return (mark['title'],event,mark['row'],str(1+by_code.index(event)),mark['letter'])
        query={}
        for stage in NAMES:
            target=r['first']if stage=='input1'else r['second']if stage=='input2'else r['truth']
            col='row'if stage.endswith('row')else'letter'if stage.endswith('letter')else'id'
            tok=r['tok_'+stage]
            pred=next((f['id']for f in facts if f[col]==tok),'X')
            assert tok=='X'or pred in lookup
            desired=coordinates(target);asked=coordinates(pred)
            query[stage]=(desired,asked)
            def mention(t):
                return 'tie' if t=='X'else 'first'if t==r['first']else'second'if t==r['second']else'other'
            if v in CORE:
                for f in ('all',m):
                    for axis,y,x in [('table_row',desired[2],asked[2]),('sorted_id',desired[3],asked[3]),
                            ('letter',desired[4],asked[4]),('mention',mention(target),mention(pred))]:
                        for value,role in [(y,'expected'),(x,'observed')]:
                            c=positions[f,stage,axis,value];c[role]+=1
                            if role=='observed':c['correct']+=int(target==pred)
        entries[code,v,m,o]=query
        if v in CORE:
            x,y=r['op_a'],r['op_b']
            if x==y:
                for f in ('all',m):repeat[f,mention(x),lookup[x]['row'],by_code.index(x)+1]+=1
    assert len(entries)==n*48
    for (k,v,m,o),after in entries.items():
        if v=='forward':continue
        before=entries[k,'forward',m,o]
        for stage in NAMES:
            (e1,p1),(e2,p2)=before[stage],after[stage]
            both=(e1[0]==p1[0]and e2[0]==p2[0])
            for f in ('all',m):
                vals=moves[f,stage,v]
                vals.update(dict(n=1,correct_before=int(p1==e1),correct_after=int(p2==e2),both_correct=int(both),
                        target_event_changes=int(e1[0]!=e2[0]),target_id_changes=int(e1[1]!=e2[1]),
                        prediction_event_changes=int(p1[0]!=p2[0]),prediction_id_changes=int(p1[1]!=p2[1]),
                        both_select_events=int('X'not in (p1[0],p2[0])),same_non_tie_event=int(p1[0]==p2[0]!='X'),
                        same_non_tie_id=int(p1[1]==p2[1]!='X'),same_non_tie_row=int(p1[2]==p2[2]!='X'),
                        same_non_tie_letter=int(p1[4]==p2[4]!='X')))
    rows=[dict(relation=m,probe=s,axis=a,position=v,expected=c['expected'],chosen=c['observed'],correct=c['correct'])
          for(m,s,a,v),c in sorted(positions.items())]
    assert all(sum(r['chosen']for r in rows if(r['relation'],r['probe'],r['axis'])==('all',s,'mention'))==n*24 for s in NAMES)
    table('positions.csv',rows)
    table('position_changes.csv',[dict(relation=m,probe=s,edit=v,**c)for(m,s,v),c in sorted(moves.items())])
    # Empty tables are possible under a perfect reader.
    lines=[dict(relation=m,mention=l,row=r,sorted_id=i,count=c)for(m,l,r,i),c in sorted(repeat.items())]
    if lines:table('duplicate_ids.csv',lines)
    else:Path('duplicate_ids.csv').write_bytes(b'relation,mention,row,sorted_id,count\n')
    print('Reconciled position and edit diagnostics',len(entries),'cases')
if __name__=='__main__':run()
