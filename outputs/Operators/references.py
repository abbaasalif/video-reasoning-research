"""Form references with original interval masks, independently of prompt arithmetic or inference."""
from collections import Counter,defaultdict
from itertools import combinations,product
from pathlib import Path
import json,csv,hashlib
def load(p):return json.loads(Path(p).read_bytes())
def table(p):
    with Path(p).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def sha(b):return hashlib.sha256(b).hexdigest()
def labeled(x,r,rev):
    out={}
    for e in r['events']:
        times=sorted(t['frame_ids']for t in x['events']if t['label']==e['title'])
        assert times==e['spans'] and 1<=len(times)<=5
        mask={f for a,b in times for f in range(a,b+1)}
        assert all(b-a>=5 for a,b in times)and all(a[1]+2<b[0]for a,b in zip(times,times[1:]))
        if rev:mask={r['frames']-f-1 for f in mask}
        out[e['id']]=dict(start=min(mask),end=max(mask),length=len(mask),count=sum(i-1 not in mask for i in mask))
        assert out[e['id']]['count']==len(times) and min(mask)>=0 and max(mask)<r['frames']
    return out
def winner(rows,m,op):
    assert len(rows)==2 and op in ('min','max')
    a,b=sorted(rows,key=lambda k:rows[k][m])
    assert rows[a][m]<rows[b][m]
    return a if op=='min'else b
def verify_inputs():
    selected=load('selected.json');samples=load('samples.json');inputs=load('inputs.json')
    sources=table('sources.csv');prev=table('prior.csv')
    census=load('census.json')
    for file in ('prior.csv','selected.json','eligible.csv'):assert census['hashes'][file]==sha(Path(file).read_bytes())
    assert len(prev)==532 and len(sources)==len(inputs)==len(selected)==len(samples)==256
    for k in ('source','sha256'):assert len({r[k]for r in sources+prev})==788
    cells=Counter();ids=Counter();balance=Counter();positions=Counter()
    pt=[];us=[];changes={};incs=0;check={};ordering=Counter();conflicts=Counter()
    for i,(r,page)in enumerate(zip(inputs,sources,strict=True),1):
        k=r['id'];x=selected[k];s=samples[k];cell=x['cell'];n=s['n']
        assert k==f'O{i:03d}'==page['id']and x['source']==page['source']==x['metadata']['video_id']
        assert s['nominal']==x['metadata']['num_frames']and r['frames']==n
        assert sha(Path(f'sheets/{k}.jpg').read_bytes())==s['sheet']==r['sheet']==page['sheet']
        assert s['indices']==sorted(set(s['indices']))and len(s['indices'])==15
        assert s['indices'][0]==0 and s['indices'][-1]==n-1
        cells[cell]+=1
        e=r['events']
        assert {z['title']for z in e}=={x['a'],x['b']}and len({z['id']for z in e})==len(e)==2
        assert set(r['pair'])=={z['id']for z in e}and all(len(t)==1 and t not in 'ABCDEFGH'for t in r['pair'])
        names={o['title']:o['id']for o in e}
        h,t=names[x['a']],names[x['b']]
        ids[cell,h>t,e[0]['id']==h,r['pair'][0]==h]+=1
        for label in names:
            for z in x['events']:
                if z['label']!=label:continue
                a,b=z['frame_ids'];assert (a+b)//2 in s['indices']
                incs+=1
                for j,v in zip([a,b],z['timestamps'],strict=True):
                    us.append(abs(v*x['metadata']['frame_rate']/1e6-j))
                    pt.append(abs(s['timestamps'][str(j)]*s['fps']-j))
        if n!=s['nominal']:changes[k]=[s['nominal'],n]
        main=labeled(x,r,False);back=labeled(x,r,True)
        alt=labeled(x,dict(r,frames=s['nominal']),True)
        assert main[h]['count']>main[t]['count']
        assert min(abs(main[h][m]-main[t][m])for m in ('start','end','length'))>=6
        kind='_'.join([('early' if main[h]['start']<main[t]['start']else 'late'),('first' if main[h]['end']<main[t]['end']else 'last'),('long' if main[h]['length']>main[t]['length']else 'short')])
        assert kind==cell
        for f in ('start','end','length','count'):
            assert winner(back,f,'min')==winner(alt,f,'min')
            assert winner(back,f,'min')==winner(main,{'start':'end','end':'start'}.get(f,f),'max' if f in ('start','end')else'min')
        for play,data in [('forward',main),('reverse',back)]:
            for a,b in combinations(('start','end','length','count'),2):
                if winner(data,a,'min')!=winner(data,b,'min'):conflicts[f'{play}_{a}_{b}']+=1
        for l,options in [('quantity',['start','end','length','count']),('comparison',['min','max']),('program',[u+' '+v for u,v in product(['start','end','length','count'],['min','max'])])]:
            left,right=(r['menus'][b][l]for b in 'AB')
            assert list(left)==list(right) and set(options)==set(left)
            assert set(left.values())==set(right.values()) and len(set(left.values()))==len(options)
            assert all(left[m]!=right[m]for m in options)
            for book in 'AB':
                for j,(m,v)in enumerate(r['menus'][book][l].items()):
                    assert v in 'ABCDEFGH'
                    balance[cell,book,l,m,v]+=1
                    positions[cell,book,l,m,len(options),j]+=1
        check[k]={'forward':main,'reverse':back}
    assert len(ids)==64 and set(ids.values())=={4} and len(cells)==8 and set(cells.values())=={32}
    assert len(balance)==8*2*14*8 and set(balance.values())=={4}
    assert len(positions)==8*2*(4**2+2**2+8**2)and all(v*p[-2]==32 for p,v in positions.items())
    assert len(us)==len(pt)==2*incs and max(us)<.5 and max(pt)<.5,(max(us),max(pt))
    assert len(conflicts)==12 and set(conflicts.values())=={128}
    return check,dict(recordings=len(check),prior=len(prev),cells=cells,intervals=incs,endpoint_checks=len(us),sampled_views=15*len(check),
        count_discrepancies=changes,max_annotation_error=max(us),max_decode_error=max(pt),conflicts=conflicts,balanced_token_cells=len(balance),
        balanced_position_cells=len(positions),balanced_event_order_cells=len(ids))
if __name__=='__main__':print(verify_inputs()[1])
