"""Exploratory recording-level ranges for all recombinations, including nulls and losses."""
from collections import defaultdict,Counter
import csv
from itertools import groupby,product
import numpy as np
from panel import table,read
from inference import blocks

def analysis():
    panels=sorted((r['id'],r['cell'])for r in read('sources.csv'))
    ids=[k for k,_ in panels]
    assert len(panels)==len(set(ids))==256
    ix=blocks(panels)
    counts=np.array([np.bincount(row,minlength=len(ids))for row in ix],dtype=np.int32)
    assert counts.shape==(20000,256)
    stats=defaultdict(Counter)
    by_video=defaultdict(lambda:defaultdict(Counter))
    recorded={}
    def ident(r):return tuple(r[k]for k in ('id','play','wording','field','order','tie'))
    with open('word_traces.csv',encoding='utf8',newline='')as f:
        for key,items in groupby(csv.DictReader(f),key=ident):
            d={u['path']:u for u in items}
            assert len(d)==4 and key not in recorded
            recorded[key]=True
            vid,play,w,q,order,tie=key
            for alt,metric in product(['first_only','second_only'],['exact','answer_ok']):
                x,y=[int(d[v][metric])for v in ('independent',alt)]
                for scope,field in product(['main',play,w],['all',q]):
                    k=(tie,order,alt,scope,field,metric)
                    stats[k][x,y]+=1
                    by_video[k][vid].update(n=1,base=x,changed=y)
    assert len(stats)==400 and len(recorded)==16384
    reference={(r['tie'],r['order'],r['alternative'],r['scope'],r['field'],r['endpoint']):r for r in read('word_steps.csv')if r['base']=='independent'}
    groups=sorted(stats)
    delta=np.array([[by_video[k][v]['changed']-by_video[k][v]['base']for v in ids]for k in groups],dtype=np.int32)
    assert delta.shape==(400,256)
    # All counts are small exact integers in float64 and every item is a whole recording.
    histogram=counts.astype('float64')@delta.astype('float64').T
    out=[]
    for i,k in enumerate(groups):
        c=stats[k];s=by_video[k]
        assert len(s)==256 and len(set(x['n']for x in s.values()))==1
        n=sum(c.values())
        assert delta[i].sum()==c[0,1]-c[1,0]
        low,high=np.percentile(histogram[:,i]*100/n,[2.5,97.5])
        vals=dict(pairs=n,before=c[1,1]+c[1,0],after=c[1,1]+c[0,1],fixed=c[0,1],lost=c[1,0])
        if k[3]in ('main','short','alternate'):
            assert all(int(reference[k][col])==v for col,v in vals.items())
        s1=sum(x['n']==x['base']for x in s.values())
        s2=sum(x['n']==x['changed']for x in s.values())
        out.append(dict(zip(['tie','order','alternative','scope','field','endpoint'],k),recordings=len(s),
            **vals,delta_pp=100*(c[0,1]-c[1,0])/n,lo=low,hi=high,strict_before=s1,strict_after=s2,
            videos_up=int((delta[i]>0).sum()),videos_down=int((delta[i]<0).sum())))
    table('word_intervals.csv',out)
    print('Exploratory ranges verified for',len(out),'word recombinations and subsets.')
if __name__=='__main__':analysis()
