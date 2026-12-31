"""Qwen4 paired coverage, gains, losses and both-direction diagnostics."""
from score import *
rows=list(csv.DictReader(open('decisions.csv',encoding='utf-8-sig')))
d={(x['model'],x['id'],x['arm']):x for x in rows}
out=[]
for i,t in tasks.items():
    x=d['qwen4',i,'global32'];y=d['native',i,'native']
    a=x['result'] in ('hit','miss');b=y['result'] in ('hit','miss')
    out.append(dict(id=i,key=x['key'],origin=x['origin'],relation=x['relation'],target=x['target'],wide=x['pred'],video=y['pred'],wide_result=x['result'],video_result=y['result'],attempt='both' if a and b else 'wide' if a else 'video' if b else 'neither',delta=int(y['hit'])-int(x['hit'])))
csvout('video_changes',out)
report=[]
for sub in ['all','original','authored','before','after']:
    rr=[x for x in out if x['origin']==sub or sub=='all' or x['origin']=='authored' and x['relation']==sub]
    for g in ['both','wide','video','neither']:
        a=[x for x in rr if x['attempt']==g]
        report.append(dict(subset=sub,attempt=g,n=len(a),wide=sum(x['wide_result']=='hit' for x in a),video=sum(x['video_result']=='hit' for x in a),gains=sum(x['delta']==1 for x in a),losses=sum(x['delta']==-1 for x in a)))
csvout('video_attempts',report)
ar=[]
for k in ['qwen4','native']:
    for pair in csv.DictReader(open('pairs.csv',encoding='utf-8-sig')):
        if pair['model']==k and pair['arm'] in ('native','global32'):
            ar.append(dict(arm=pair['arm'],key=pair['key'],id=pair['key'],model='qwen4',hit=int(pair['both'])))
csvout('video_pairs',[contrast(ar,'global32','native','both correct','qwen4')])
