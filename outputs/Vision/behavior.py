"""Describe which answers change when the evidence or answer order changes."""
from score import *
keys=load('keys.json')
orig={r['id']:r for r in lines('predictions.jsonl') if r['arm']=='adapter'}
bad={r['id']:r for r in lines('other_video.jsonl')}
order={(r['id'],r['reader']):r for r in csv.DictReader(open('rotated_answers.csv',encoding='utf8'))}
rows=[]
assert len(bad)==128 and len({x['foil']for x in bad.values()})==64
assert len({x['visual']for x in lines('predictions.jsonl')})==1
print('visual tokens',orig['v00x']['visual'])
for k,v in keys.items():
    y=v['answer']
    row=dict(id=k,truth=y,foil=bad[k]['foil'])
    for m in models:
        b=orig[k][m];p=np.array(orig[k][m+'_logits'])
        assert np.isfinite(p).all()
        chosen='ABC'.index(b);truth='ABC'.index(y)
        raw=p[truth]-np.logaddexp.reduce(p)
        row.update({m+'_answer':b,m+'_foil_answer':bad[k][m],m+'_changes_on_swap':int(b!=bad[k][m]),m+'_logp':round(raw,5),m+'_margin':round(p[chosen]-np.sort(p)[1],4),m+'_order_correct':order[k,m]['hits']})
    rows.append(row)
save('behavior',rows)
for m in models:
    w=[r for r in rows if r[m+'_answer']!=r['truth']]
    print(m,'errors',len(w),'invariant wrong with foil',sum(r[m+'_changes_on_swap']==0 for r in w),'log loss',-np.mean([r[m+'_logp']for r in rows]))
print('different answers')
for r in rows:
    if r['original_answer']!=r['tuned_answer']:print(r['id'],r['truth'],r['original_answer'],r['tuned_answer'],r['original_order_correct'],r['tuned_order_correct'])
