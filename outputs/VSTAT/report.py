from score import *
from pathlib import Path
import html
out=results()
assert len(out)==796 and len(set((r['id'],r['arm'],r['system']) for r in out))==796
write('predictions.csv',out)
panel=[r for r in rows if subset(r)]
assert len(panel)==24
idx={(x['id'],x['arm'],x['system']):x for x in out}
def cell(r,a,t):return idx[r['id'],a,t]
def count(v,a,t):return sum(cell(r,a,t)['correct'] for r in v)
def mdtable(h,seq):
    return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in [h,['---']*len(h)]+seq)
models={t:records(Path('runs',t+'.jsonl'))[0]['model'] for t in tags}
labels=['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash-Lite','Gemini 4 Neon']
pretty=dict(zip(tags,labels));ct=['Rolling die','Rotating cups','Tilted box','Real cups']
sections=[ [r for r in panel if r['source_task']==k] for k in cats]
arms=['blind','direct','matched','dense']
tab=[[pretty[t]]+[count(panel,a,t) for a in arms] for t in tags]+[['Code','–','–',16,14]]
h=['System','Question only','Frames','60-frame log','Dense log']
allmetrics=[];cmp=[]
for name,v in list(zip(ct,sections))+[('All',panel)]:
    for t in tags:
        for a in arms+(['rules'] if name==ct[0] else []):
            z=[cell(r,a,t) for r in v]
            same=[cell(r,a,'state')['pred']==cell(r,a,t)['pred'] for r in v] if a in ['dense','matched'] else []
            allmetrics.append(dict(task=name,model=models[t],arm=a,n=len(v),correct=count(v,a,t),log_agreement=sum(same) if same else ''))
    counts=[sum(count(v,a,t) for t in tags) for a in arms]
    agree=[sum(cell(r,a,'state')['pred']==cell(r,a,t)['pred'] for r in v for t in tags) for a in ['matched','dense']]
    cmp.append([name,len(v)*6,*counts,*agree])
write('metrics.csv',allmetrics)
fig=[]
for t in tags:
    values={r['arm']:parse({'choices':[]},r['output']) for r in records(Path('examples',t+'.jsonl'))}
    fig.append([pretty[t],values['figure9'],values['figure9log'],values['figure11']])
print(tab,cmp,fig)
print('invalid',[(r['system'],r['arm'],r['id']) for r in out if r['pred']=='?'])
for a in ['matched','dense']:
    print(a,collections.Counter((cell(r,'direct',t)['correct'],cell(r,a,t)['correct']) for t in tags for r in panel))
print('retry',[(r['id'],r['stop'],r['output'][-8:]) for r in records(Path('retries/neon.jsonl'))])
print([(r['id'],[cell(r,'direct',t)['pred'] for t in tags]) for r in panel if r['agent']])

assert not any(x['pred']=='?' for x in out)
fighead=['Model','Fig. 9 frames (4)','Fig. 9 log (4)','Fig. 11 text (3)']
ch=['Task','Trials','Blind','Frames','60 log','Dense log','Agree 60','Agree dense']
def save(src,dst,params):
    s=Path(src).read_text('utf-8-sig')
    for k,v in params.items():s=s.replace('{{'+k+'}}',v)
    assert '{{' not in s
    Path(dst).write_text(s,encoding='utf8')
save('template.md','Findings.md',{'main':mdtable(h,tab),'fig':mdtable(fighead,fig),'cmp':mdtable(ch,cmp)})
def ht(head,rows):
    return '<table><tr>'+''.join('<th>'+x+'</th>' for x in head)+'</tr>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</table>'
data=[]
for r in sorted(panel,key=lambda r:(not r['agent'],r['source_task']!='shell_game',r['id'])):
    j=next(x for x in records(Path('requests.jsonl')) if x['id']==r['id'] and x['arm']=='direct')
    log=next(x['events'] for x in records(Path('solver.jsonl')) if x['id']==r['id'] and x['arm']=='dense')
    results1=[[pretty.get(t,'Code')]+[cell(r,a,t)['pred'] if t!='state' or a!='direct' else '–' for a in arms[1:]] for t in tags+['state']]
    data.append(dict(name=ct[cats.index(r['source_task'])]+' '+r['id'][-4:]+(' · Agent test' if r['agent'] else ''),id=r['id'],q=r['question'].split('\n')[0].replace('*',''),gold=gold(r),log=log,images=j['hashes'],results=results1))
save('template.html','Study.html',dict(models=ht(h,tab),scores=ht(['Task','Blind','Frames','60-frame log','Dense log'],[[c[0]]+c[2:6] for c in cmp[:-1]]),fig=ht(fighead,fig),data=json.dumps(data)))
ix=np.array([sum(cell(r,'matched',t)['correct']-cell(r,'direct',t)['correct'] for t in tags) for r in panel]).reshape(4,6)
print('interval',np.percentile(np.stack([np.random.default_rng(j).choice(x,(20000,6)) for j,x in enumerate(ix)]).mean(axis=(0,2))/6,[2.5,97.5]))
for j in records(Path('requests.jsonl'))+records(Path('examples.jsonl')):
    for key in j['hashes']:assert hashlib.sha256(Path('cache',key+'.jpg').read_bytes()).hexdigest()==key
write('sources.csv',[dict(id=r['id'],url='https://huggingface.co/datasets/nyu-visionx/vstat/resolve/main/'+r['video_path'],sha256=hashlib.sha256(Path('videos',r['id']+'.mp4').read_bytes()).hexdigest()) for r in rows])

