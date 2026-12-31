"""Offline verification, paired analysis and costs."""
from trial import *
from collections import Counter,defaultdict

import numpy as np
import csv,math
from statistics import mean
def parse(s):
    # Entire one-letter reply, then terminal stand-alone option, then leading option and text.
    s=s.strip().replace('**','').replace('\x60','').upper()
    m=re.search(r'(?:^|\s)(?:THE )?(?:FINAL )?ANSWER (?:IS|:)\s*[(]?([A-F])[).]?\s*$',s)
    if m:return m[1]
    for line in reversed(s.splitlines()):
        m=re.fullmatch(r'\s*(?:ANSWER\s*:\s*)?[(]?([A-F])[).]?\s*',line)
        if m:return m[1]
    m=re.match(r'^(?:ANSWER:\s*)?[(]?([A-F])[).:](?:\s|$)',s)
    return m[1] if m else '?'
def csvout(name,rows):
    if not rows:return
    with open(name+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def cost(tag,rows):
    a=b=c=w=0
    for x in rows:
        u=x.get('usage',{})
        w+=u.get('input_tokens_details',{}).get('cache_write_tokens',0)
        a+=u.get('input_tokens',u.get('promptTokenCount',x.get('input_tokens',0)))+u.get('cache_read_input_tokens',0)
        b+=u.get('input_tokens_details',{}).get('cached_tokens',u.get('cachedContentTokenCount',u.get('cache_read_input_tokens',0)))
        c+=u.get('output_tokens',u.get('candidatesTokenCount',x.get('output_tokens',0)))+u.get('thoughtsTokenCount',0)
    price={'astra':(8,.40,40),'neon':(3,.15,15),'sonnet':(2,.10,10),'gpt':(.75,.075,4.5),'gemini':(.3,.03,2.5),'claude':(3,.30,15)}.get(tag)
    return dict(calls=len(rows),inputs=a,cached=b,written=w,outputs=c,estimated_usd=round(((a-b)*price[0]+b*price[1]+c*price[2]+2*w)/1e6,6) if price else '')

MODELS=['gpt','astra','claude','sonnet','gemini','neon','qwen25','qwen3','qwen35','qwen4','smol','muse','native']
def summarize(rows):
    return dict(n=len(rows),clips=len({x['key'] for x in rows}),correct=sum(r['hit'] for r in rows),accuracy=round(100*mean(r['hit'] for r in rows),2),abstain=sum(r['result']=='abstain' for r in rows),invalid=sum(r['result']=='invalid' for r in rows))
def contrast(rows,base,arm,subset,tag):
    by={(x['model'],x['id'],x['arm']):x for x in rows}
    ds=defaultdict(list)
    for x in rows:
        if x['arm']!=arm:continue
        y=by[x['model'],x['id'],base]
        ds[x['key']].append(x['hit']-y['hit'])
    d=[i for arr in ds.values() for i in arr]
    rng=np.random.default_rng(932)
    keys=sorted(ds)
    z=np.array([(sum(ds[k]),len(ds[k])) for k in keys])
    samp=z[rng.integers(len(keys),size=(5000,len(keys)))].sum(1)
    lo,hi=np.percentile(100*samp[:,0]/samp[:,1],[2.5,97.5])
    return dict(model=tag,subset=subset,base=base,arm=arm,n=len(d),clips=len(keys),gained=d.count(1),lost=d.count(-1),delta_pp=round(100*mean(d),2),lo_pp=round(float(lo),2),hi_pp=round(float(hi),2))

