"""Choose English response style from the isolated copy exercise, without loading any test cases."""
from panel import load,table,write,Path,sha
from receive import read_records
from policies import groups,routes
from questions import OPTIONS as STYLES
from collections import Counter
from datetime import datetime,timezone
def select():
    rows=[];all_calls=[];chosen={};usable={};results=[]
    data=load('dev.json')
    assert len(data)==16 and all(t['id'][0]=='D'for t in data)
    for tag in ['qwen','smol']:
        stats=Counter()
        for rec in read_records('dev',tag):
            assert rec['id'][0]=='D'
            for (media,play,w,q,o,style),g in groups(rec['rows']).items():
                assert (media,play,w)==('matched','forward','copy')
                for m,x,y,event,slots in routes(g,(),style):
                    good=(x,y)==(q,o)
                    valid=bool(x and y)
                    stats[style,m,'exact']+=good
                    stats[style,m,'valid']+=valid
                    stats[style,m,'n']+=1
                    a=[rec['rows'][s]for s in slots]
                    rows.append(dict(tag=tag,id=rec['id'],style=style,quantity=q,comparison=o,method=m,got_quantity=x,got_comparison=y,
                                valid=int(valid),exact=int(good),first=a[0]['prefix']+a[0]['reply'],second=(a[1]['prefix']+a[1]['reply'])if len(a)>1 else None,
                                stopped=' '.join(t['stop']for t in a),slots=' '.join(map(str,slots))))
            for d in rec['rows']:
                all_calls.append(dict(tag=tag,id=rec['id'],slot=d['slot'],style=d['key'][-2],part=d['key'][-1],prefix=d['prefix'],reply=d['reply'],stop=d['stop']))
        ranks={}
        for style in STYLES:
            exact=[];valid=[]
            for m in ['independent','conditional','joint']:
                n=stats[style,m,'n'];assert n==128
                e=stats[style,m,'exact'];v=stats[style,m,'valid']
                exact.append(e);valid.append(v)
                results.append(dict(reader=tag,style=style,method=m,n=n,exact=e,parsed=v,invalid=n-v,misread=v-e))
            ranks[style]=(min(exact),sum(exact),sum(valid),-STYLES.index(style))
        winner=max(ranks,key=ranks.get)
        chosen[tag]=winner;usable[tag]=ranks[winner][0]>=.9*128
    assert len(all_calls)==5120 and len(rows)==3072
    table('dev_trials.csv',rows);table('dev_calls.csv',all_calls);table('dev_scores.csv',results)
    meta=dict(chosen=chosen,development_pass=usable,scores=results,proof={k:sha(Path(k).read_bytes())for k in
          ['dev.json','dev_receipt.json','dev_scores.csv','dev_calls.csv','dev_trials.csv','calibrate.py','responses.py','policies.py','protocol.md']})
    if Path('selection.json').exists():
        old=load('selection.json');old.pop('utc')
        assert old==meta
    else:
        assert not Path('preflight.json').exists()
        write('selection.json',dict(utc=datetime.now(timezone.utc).isoformat(),**meta))
    print(chosen,usable)
if __name__=='__main__':select()
