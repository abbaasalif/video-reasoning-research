"""Pack all E36 user prompts and scores for offline inspection with the original 15-view JPEGs."""
from pathlib import Path
from collections import defaultdict
from itertools import groupby
import json,re
import cv2 as cv
import numpy as np
from questions import prompt,PLAN
from score import load,read,raw,sha
def contour(mask):
    segments,_=cv.findContours(np.asarray(mask,dtype=np.uint8),cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)
    return ' '.join('M'+' '.join('%d,%d'%(x,y)for x,y in cv.approxPolyDP(p,.60,True).reshape(-1,2))+'Z'
                    for p in segments if len(p)>1)
def strip(words):
    message=words.split('<|im_start|>user\n',1)[1].split('<|im_end|>',1)[0]
    return message.replace('<|vision_start|><|image_pad|><|vision_end|>','')
def compact(words,patterns):
    values=re.findall(r'[+-]?\d+\.\d{3}',words)
    assert '~' not in words
    tpl=re.sub(r'[+-]?\d+\.\d{3}','~',words)
    ident=patterns.setdefault(tpl,len(patterns))
    slots=iter(values)
    assert re.sub('~',lambda m:next(slots),tpl)==words
    return ident,values
def prep():
    labels=load('labels.json');patterns={};data={}
    cases={(r['id'],r['axis'],r['task'],r['arm']):r for r in read('cases.csv')}
    assert len(cases)==23680
    n=0
    for i,entries in groupby(raw(),key=lambda r:r['id']):
        g=labels[i]
        assert i not in data and sha('sheets/'+i+'.jpg')==g['sheet']
        masks=np.load('masks/'+i+'.npz')['ids']
        assert masks.shape==(15,128,192)
        item={k:g[k]for k in ('source','target','cell','anchor','frames','centers','delta')}
        item['contours']=[contour(m==g['target']) for m in masks]
        assert all(item['contours'])
        item['answers']={}
        ends=g['centers'][::14]
        for p in entries:
            x='xy'[p['axis']];key=x+'.'+p['task']+'.'+p['arm']
            case=cases[i,x,p['task'],p['arm']]
            n+=1
            text=strip(p['prompt'])
            assert text==prompt(ends,p['axis'],p['task'],p['arm'],p['order'],p['rev'])
            slot=2*p['order']+p['rev']
            seq=item['answers'].setdefault(key,[None]*4)
            assert seq[slot]is None
            t,fields=compact(text,patterns)
            a,b=p['scores'];want=int(case['truth'][slot]=='B')
            assert case['answers'][slot]==p['answer']=='AB'[int(b>a)]
            seq[slot]=[t,fields,a,b,want,p['tokens']]
        assert len(item['answers'])==148 and all(all(r)for r in item['answers'].values())
        data[i]=item
    assert len(data)==160 and n==94720
    return dict(items=data,plan=PLAN,templates=list(patterns),total=n,revision=load('runtime.json')['revision'])
def build():
    d=prep()
    html=Path('viewer.html.in').read_text(encoding='utf8')
    assert html.count('@@DATA@@')==1
    packed=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    text=html.replace('@@DATA@@',packed)
    Path('Explore.html').write_text(text,encoding='utf8',newline='\n')
    print('Offline explorer',len(d['items']),'videos',len(d['templates']),'templates',d['total'],'prompts',len(text),'characters')
if __name__=='__main__':build()
