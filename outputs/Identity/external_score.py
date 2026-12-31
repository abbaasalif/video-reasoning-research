"""Endpoint-only validation of tracker estimates on supplemental videos."""
from diagnose import *
def evaluate():
    source=Path('extra_gold.json')
    if not source.exists():
        data=read('../VSTAT/questions.json')
        source.write_text(json.dumps({r['id']:dict(answer=r['answer'],choices=r['choices']) for r in data if r['id'].startswith('shell_game') and r['id'] not in cases},indent=1))
    truthset=read(source)
    assert not set(truthset)&set(cases) and len(truthset)==46
    out=[]
    for k,g in sorted(truthset.items()):
        p=Path('extra',k+'.json')
        if not p.exists():continue
        r=read(p);s=r['seed'];z=r['scores']
        pos=lambda i:positions[i] if i is not None else 'Lost'
        out.append(dict(clip=k,scene='rotation' if 'rotate' in k else 'real',truth=position(g,g['answer']),verified=int(s['verified']),seed=pos(s['index']),votes=s['support'],observations=s['total'],**{a:pos(z[a]) for a in ['forward','reverse','stitched','arc','appearance','gated']},arc_fraction=r['arcCoverage'],dino_links=len(r['links']),admitted=sum(v[-1] for v in r['links']),conflicts=sum(x[2] for x in r['segments']),edits=len(r['edits'])))
    dump('supplemental',out)
    print('completed',len(out),'seed failures',[r['clip'] for r in out if not r['verified']])
    for scene in ('real','rotation','all'):
        sub=[r for r in out if scene=='all' or r['scene']==scene]
        print(scene,len(sub),Counter(r['truth']for r in sub))
        for key in ['forward','reverse','stitched','arc','appearance','gated']:
            print(key,sum(r[key]==r['truth'] for r in sub),sum(r[key]!='Lost' for r in sub))
if __name__=='__main__':evaluate()
