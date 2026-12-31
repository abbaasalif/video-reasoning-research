from pathlib import Path
import os,re,hashlib,sys,json,time,datetime,random
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def append(p,row):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='ascii') as f:f.write(json.dumps(row)+'\n')
def records(p):return [json.loads(x) for x in p.read_text('utf8').splitlines() if x] if p.is_file() else []
def plan(cache,tag):
    tasks=records(cache/'tasks.jsonl')
    assert len(tasks)==50 and all(set(t)=={'id','question','options'} for t in tasks)
    todo=[]
    for var in (['s256','s64','r12','r48','horizontal','fps2','fps8'] if tag=='gemini' else ['s256']):
        arms=['raw','local']
        if var=='s256':
            arms+=['reverse']
            if tag in ['gpt','gemini','claude']:arms+=['maxima','blind']
        batch=[(var,arm,t) for arm in arms for t in tasks]
        random.Random(547).shuffle(batch)
        todo.extend(batch)
    return todo
def load(cache,var,arm,t):
    # Keep the question identical across visual conditions. The control changes only image order.
    msg=('These video samples are presented in sequence. ' if arm!='blind' else 'No video is available. ')+(
        'Answer the multiple-choice question. Choose F if there is insufficient evidence. Reply only with one letter A through F.\n'+t['question']+'?\n'+t['options'])
    name='local' if arm=='reverse' else arm
    fs=[] if arm=='blind' else [(cache/var/t['id']/f'{name}{j}.jpg').read_bytes() for j in range(8)]
    if arm=='reverse':fs.reverse()
    return dict(id=t['id'],variant=var,arm=arm,prompt=msg,hashes=[hashlib.sha256(x).hexdigest() for x in fs]),fs
def pending(cache,tag,path):
    done={(r['variant'],r['arm'],r['id']) for r in records(path)}
    return [job for job in plan(cache,tag) if (job[0],job[1],job[2]['id']) not in done]
