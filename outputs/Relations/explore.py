"""Construct a fully offline browser of the measured prompts, 15 views and decisions."""
from pathlib import Path
import json,csv,hashlib
from itertools import groupby
from questions import schedule,alias,prompt,reverse,CORE
from examples import key, FILTERS, href
from panel import read,load
ROOT=Path(__file__).resolve().parent
def stream(name):
    with Path(name).open(encoding='utf-8',newline='')as f:yield from csv.DictReader(f)
def pack(x):return json.dumps(x,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
def build(n=144):
    preview=n!=144
    if not preview:assert load('verification.json')['verified']
    samples=load('samples.json');source={r['id']:r for r in read('sources.csv')}
    cases=read('case_notes.csv')
    tag={key(r):r['flags'].split()for r in read('case_flags.csv')}
    groups={key(r):r for r in read('programs.csv')}
    joint={key(r):[r[t]for t in ('chosen_a','chosen_b','result','ok_joint_exact','equal_best')]for r in read('binding_choices.csv')if r['tie']=='first'}
    assert len(joint)==n*24
    assert len(tag)==len(groups)==n*52 and set(tag)==set(groups)
    # De-duplicate repeated lines without changing the raw prompts.
    texts={};options={};tops={};prompts={};modes={};order=[];mapping={}
    def keep(d,t):return d.setdefault(t,len(d))
    plan=list(schedule())
    for slot,(v,f,o,k)in enumerate(plan):
        q='/'.join((v,f,o))
        if q not in mapping:
            mapping[q]={};order.append(q)
        assert k not in mapping[q]
        mapping[q][k]=slot
        modes[v]=None
    assert len(order)==52
    records={};wrappers={};lines=stream('choices.csv')
    if not preview:raw=Path('predictions.jsonl')
    else:raw=Path('../stream.jsonl')
    with raw.open(encoding='utf8')as f:
        for r in load('inputs.json')[:n]:
            code=r['id'];src=source[code];s=samples[code];events=r['events']
            sheets=Path('sheets')/(code+'.jpg')
            assert hashlib.sha256(sheets.read_bytes()).hexdigest()==r['sheet']
            identities=[dict(name=e['title'],spans=e['spans'])for e in events]
            versions={}
            for mode in modes:
                book,indices=alias(r,mode)
                versions[mode]=[[j,a['id'],a['row'],a['letter'],a['start'],a['length'],a['count']]for j,a in enumerate(book)]
            qs={}
            for question in order:
                case=(code,*question.split('/'));u=groups[case]
                qs[question]=[u[k]for k in ('truth','first','second','result','pattern','binding')]+[tag[case],joint.get(case)]
            data=[]
            for i,args in enumerate(plan):
                row=next(lines);rawrow=json.loads(next(f));v,m,o,k=args
                assert rawrow['id']==code==row['id']and rawrow['slot']==i==int(row['slot'])
                assert list(args)==rawrow['key']and tuple(args)==key(row)[1:]+(row['stage'],)
                q,answers=prompt(r,*args)
                assert answers==rawrow['options']
                prefix,suffix=rawrow['prompt'].split(q)
                kind=str(0 if k.startswith('text_')else 15)
                assert wrappers.setdefault(kind,[prefix,suffix])==[prefix,suffix]
                req=tuple(keep(texts,line)for line in q.split('\n'))
                seq=keep(prompts,req)
                assert rawrow['choice']==row['chosen']
                top=keep(tops,(rawrow['top_id'],rawrow['top_text']))
                data.append([seq,keep(options,tuple(answers)),row['chosen'],row['target'],top,rawrow['top_logit'],rawrow['tokens'],*rawrow['logits']])
            records[code]=dict(source=src['source'],frames=r['frames'],events=identities,book=versions,
                              indices=s['indices'],seconds=[s['timestamps'][str(t)]for t in s['indices']],
                              moving=int(src['camera_moving']),queries=qs,raw=data)
        assert not f.readline() and next(lines,None)is None
    js=dict(stage=mapping,order=order,cases=[[r['pattern'],r['description'],int(r['cases']),int(r['eligible']),r['probe']]for r in cases],
          data=records,options=list(options),prompts=list(prompts),text=list(texts),vocab=list(tops),wrapper=wrappers,
          preview=preview)
    report=(ROOT/'explorer.html.in').read_text(encoding='utf-8')
    page=report.replace('<!--OFFLINE_DATA-->',pack(js))
    assert page!=report
    Path('Explore.html').write_bytes(page.encode('utf-8'))
    print('Explorer',len(records),'recordings',len(groups),'questions',sum(len(v['raw'])for v in records.values()),'decisions',len(page),'characters')
if __name__=='__main__':build()
