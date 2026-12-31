from policy import *
from collections import Counter
import numpy as np,csv
def dump(name,rows):
    if not rows:return
    with open(name+'.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(p):return json.loads(Path(p).read_text())
def label(k):return ('S' if 'rotate' in k else 'R')+k[-2:]
positions=['Left','Center','Right']
cases=read('cases.json')
gold=read('gold.json')
tracks={k:read('tracks/'+k+'.json') for k in gold}
def position(g,l):return g['choices']['ABC'.index(l)] if l else 'Invalid'
def truth(k):return position(gold[k],gold[k]['answer'])
def diagnostic(k):
    t=tracks[k];z=t['scores'];s=t['seed']
    pos=lambda i:positions[i] if i is not None else 'Lost'
    assert s['verified']
    return dict(clip=k,short=label(k),truth=truth(k),seed=pos(s['index']),votes=s['support'],observations=s['total'],**{a:pos(z[a]) for a in ['forward','reverse','stitched','arc','appearance','gated']},arc_fraction=t['arcCoverage'],dino_links=len(t['links']),admitted=sum(v[-1] for v in t['links']),conflicts=sum(x[2] for x in t['segments']),edits=len(t['edits']),beam_support=t['beam'].count(z['stitched']),risk_frames=' '.join(map(str,t['peaks'])))
if __name__=='__main__':
    rows=[diagnostic(k)for k in sorted(gold)]
    dump('tracking',rows)
    for a in ['forward','reverse','stitched','arc','appearance','gated']:
        print(a,sum(r[a]==r['truth'] for r in rows),sum(r[a]!='Lost' for r in rows))
    print('DINOv3',sum(r['dino_links'] for r in rows),sum(r['admitted'] for r in rows))
