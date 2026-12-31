"""Build the portable offline question explorer. Deduplicate text lines and token lists losslessly."""
from pathlib import Path
from itertools import groupby
from panel import read,load,sha
from questions import schedule,prompt,prefix,PROGRAMS,WORDS,OPS
from casebook import group_rows,program
import json,csv
def pack(x):return json.dumps(x,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
def keep(d,x):return d.setdefault(x,len(d))
def build():
    sources={x['id']:x for x in read('sources.csv')}
    samples=load('samples.json');flags={x['case']:x for x in read('case_flags.csv')}
    filters=read('case_notes.csv');inputs=load('inputs.json');parts=list(schedule())
    slots={};tick={};prompts={};lines={};tops={};options={};routes={};output={}
    wrappers={str(d['images']):[d['prefix'],d['suffix']]for d in load('receipt.json')['wrapper']}
    for slot,(play,w,m,o,book,part)in enumerate(parts):
        key='/'.join((play,w,m,o))
        if key not in slots:slots[key]=[]
        slots[key].append(slot)
    questions=list(slots)
    with Path('predictions.jsonl').open(encoding='utf8')as f:
        for r,(code,cases),(again,late)in zip(inputs,group_rows('routes.csv'),group_rows('routes_last.csv'),strict=True):
            assert r['id']==code==again and len(cases)==len(questions)==64
            item=sources[code];src=samples[code]
            assert sha(Path('sheets',code+'.jpg').read_bytes())==r['sheet']
            records=[];decisions=[]
            for idx,args in enumerate(parts):
                h=json.loads(next(f));assert (h['id'],h['slot'],h['key'])==(code,idx,list(args))
                body,valid=prompt(r,*args)
                left,right=wrappers['0'if args[1]=='text'else'15']
                assert left+body+right+prefix(args[-1])==h['prompt']
                assert valid==h['options'] and h['choice']==valid[h['logits'].index(max(h['logits']))]
                p=keep(prompts,tuple(keep(lines,x)for x in body.split('\n')))
                t=keep(tops,(h['top_id'],h['top_text']))
                records.append([p,keep(options,tuple(valid)),t,h['top_logit'],h['tokens'],*h['logits']])
            for query in questions:
                full=code+'/'+query
                note=flags[full];paths=cases[full];reps=[]
                def fmt(v):
                    calc=-1 if v['method']=='direct'else PROGRAMS.index(' '.join(program(v)))
                    return [calc,v['answer'],[int(t)for t in v['slots'].split()]]
                for k,z in paths.items():
                    main=fmt(z);last=fmt(late[full][k])
                    reps.append([keep(routes,k),*main,*([]if main==last else last)])
                decisions.append([note['reference'],note['flags'].split(),reps])
            output[code]=dict(events=r['events'],frames=r['frames'],pair=r['pair'],indices=src['indices'],
                fps=src['fps'],source=item['source'],cell=item['cell'],camera=int(item['camera_moving']),raw=records,answers=decisions)
        assert not f.readline()
    qtext={}
    for q in questions:
        play,w,m,o=q.split('/')
        if w=='copy':question=f'The required operation is given. Use quantity {m} and comparison {o}.'
        else:question=WORDS['short'if w=='text'else w][m][OPS.index(o)]
        qtext[q]=question
    catalog=dict(order=questions,qs=qtext,slots=slots,plan=parts,lines=list(lines),prompts=list(prompts),tops=list(tops),
        options=list(options),programs=PROGRAMS,routes=list(routes),filters=filters,wrappers=wrappers,data=output)
    shell=Path('explorer.html.in').read_text(encoding='utf8')
    assert shell.count('<!--OFFLINE_DATA-->')==1
    page=shell.replace('<!--OFFLINE_DATA-->',pack(catalog))
    Path('Explore.html').write_bytes(page.encode('utf8'))
    print(len(output),'recordings,',len(lines),'text lines,',len(prompts),'different prompts. Page bytes',Path('Explore.html').stat().st_size)
if __name__=='__main__':build()
