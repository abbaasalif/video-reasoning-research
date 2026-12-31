from repair import *
import hosted
for t in tags[:6]:
    path=Path('corrected' if t in ['claude','gemini'] else 'runs',t+'.jsonl')
    out=Path('retries',t+'.jsonl')
    done={(r['arm'],r['id']) for r in records(out)}
    todo=[]
    for r in records(path):
        if r['phase']==3 and r['stop'] in ['MAX_TOKENS','max_tokens','incomplete'] and not r['output'].strip() and (r['arm'],r['id']) not in done:
            todo.append(({k:r[k] for k in ('id','arm','phase','prompt','hashes','allowed')},read_media(r)))
    if todo:hosted.execute(t,out,todo,extended='retry')
