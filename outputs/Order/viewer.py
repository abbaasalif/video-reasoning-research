"""Create private, fully offline HTML viewer for the two tasks."""
from pathlib import Path
import csv,json,base64,cv2,numpy as np
from score import names,conditions
def csvread(d,key):
    with (d/(key+'.csv')).open('r',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def read(p):
    return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines()] if p.is_file() else []
def data(d):
    dec=csvread(d,'decisions');summ=csvread(d,'summary')
    records={}
    for t in {r['model'] for r in summ}:
        for k in ['final','corrections']:
            for r in read(d/k/(t+'.jsonl')):
                records[t+r['arm']+r['id']]=r
    results={}
    for x in dec:
        k=x['model']+x['arm']+x['id']
        if k not in records:continue
        r=records[k];v=r.get('tool')
        results[k]=dict(ans=x['answer'],hit=int(x['hit']),response=r['output'],status=x['tool'],program=v['feedback'] if v else '',stop=r['calls'][-1]['stop'])
    views={}
    for g in read(d/'keys.jsonl'):
        uid=g['id'];s=str(g['scene'])
        if g['reverse']:continue
        with np.load(d/'clips'/(uid+'.npz')) as z:
            views[s]={}
            for arm in ['clean','mask']:
                strip=np.vstack([np.hstack(z[arm][i:i+5]) for i in range(0,20,5)])
                views[s][arm]=base64.b64encode(cv2.imencode('.png',strip)[1]).decode()
    return dict(results=results,summary=summ,views=views,keys=read(d/'keys.jsonl'),tracker=csvread(d,'tracking'))
obj=dict(names=names,arms=conditions,fixed=data(Path('.')),moving=data(Path('Challenge')))
page=Path('viewer.in').read_text('utf-8-sig').replace('@@DATA@@',json.dumps(obj,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c'))
Path('Study.html').write_text(page,encoding='utf8')
print(len(page))
