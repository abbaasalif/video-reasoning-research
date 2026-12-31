"""Render a self-contained offline HTML report from the audited results."""
from protocol import *
from matched import control_items,control_frames
import base64,csv,html
from collections import Counter
def rows(f):
    with open(f+'.csv',encoding='utf-8-sig') as v:return list(csv.DictReader(v))
def img(f):return 'data:image/png;base64,'+base64.b64encode(cv.imencode('.png',f)[1]).decode()
names={'gpt':'GPT-5.4 mini','claude':'Claude Sonnet 4.6','gemini':'Gemini 3.5 Flash-Lite','qwen25':'Qwen2.5-VL 3B','qwen3':'Qwen3-VL 2B','smol':'SmolVLM2 2.2B','muse':'Muse Glimmer 1.5 30B'}
labels=dict(frames='Ordered PNGs',video='Video',grid='Grid',fuse='Fusion',single='First only',menu='Text menu',guided='Hinted menu',native='Matched functions',auto='Short auto',required='Required')
D={(x['model'],x['arm']):x for x in rows('summary')}
models=[m for m in names if (m,'frames') in D]
pred=rows('predictions')
def tbl(head,data):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in r)+'</tr>' for r in data)+'</tbody></table></div>'
def val(m,a,k='hits',den=48):
    d=D.get((m,a))
    if not d:return '—'
    v=int(d[k])
    assert d['n']=='48'
    return f'<span class="heat" style="background:rgba(17,148,129,{0.04+v/den*.29:.3f})">{v}</span>'
def line(m,a):
    s=D[m,a]
    return [labels[a],s['code'],s['count'],s['motion'],s['both_motion'],'<b>'+s['hits']+'</b>',s['strict'],s['relaxed'],s['invalid'],s['capped']]
def frac(m,a,k):
    return sum(int(x['correct']) for x in pred if x['model']==m and x['arm']==a and x['kind']==k)
def decision(m,a,k,t):
    return sum(1 for x in pred if x['model']==m and x['arm']==a and x['kind']==k and x['tool']==t)
def total(m,a):return sum(int(x['correct']) for x in pred if x['model']==m and x['arm']==a)
def scenes():
    result=[]
    for r in items()+control_items():
        i=r['id'];f=control_frames(r) if 'matched' in r else frames(r)
        result.append(dict(id=i,kind=r['kind'],n=r['n'],copies=r['copies'],answer=r['answer'],frames=[img(im) for im in f],fused=img(fuse(f)),track=crossing(f) if r['kind']=='motion' else ''))
    return result
def j(v):return json.dumps(v,separators=(',',':')).replace('<',r'\u003c')
s=Path('layout.html.in').read_text(encoding='utf8')
def add(key,body):
    global s
    s=s.replace('@@'+key+'@@',body)
add('count',str(len(models)))
add('trials',f'{len(pred):,}')
ctrl=rows('control/summary')
extra=rows('control/predictions')
add('additional',str(len(extra)))
add('swaps',tbl(['Model','Input','Original /16','Swapped /16','Pooled /32','Both /16','All four /8'],[[names[x['model']],labels[x['arm']]]+[x[k] for k in ['original_hits_16','swapped_hits_16','pooled_hits_32','both_hits_16','all_four_8']] for x in ctrl]))
past=rows('pilot_static')
def old(m,group):return sum(int(x['correct']) for x in past if x['model']==m and x['kind'] in group)
add('pilot',tbl(['Model','Pilot codes /8','New codes /16','Pilot counts /16','New counts /16'],[[names[m],old(m,['code']),frac(m,'frames','code'),old(m,['count','split']),frac(m,'frames','count')] for m in models if any(x['model']==m for x in past)]))
primary=['frames','video','grid','fuse','menu','guided','native']
add('overview',tbl(['Model']+[labels[a] for a in primary],[[names[m]]+[val(m,a) for a in primary] for m in models]))
add('breakdown',tbl(['Model','Code','Count','Motion','Both ways','Fused code','Fused count'],[[names[m]]+[val(m,'frames',k,16 if k!='both_motion' else 8) for k in ['code','count','motion','both_motion']]+[val(m,'fuse',k,16) for k in ['code','count']] for m in models]))
add('control',tbl(['Model','8 · once','8 · twice','16 · once','16 · twice','Motion 8','Motion 16'],[[names[m]]+[sum(int(x['correct']) for x in pred if x['model']==m and x['arm']=='frames' and x['frames']==str(n) and x['copies']==str(c)) for n,c in [(8,1),(8,2),(16,1),(16,2),(8,0),(16,0)]] for m in models]))
add('tools',tbl(['Model','Interface','Fuse on code','Count on shapes','Track on motion','Direct','Correct'],[[names[m],labels[a],decision(m,a,'code','FUSE'),decision(m,a,'count','COMPONENTS'),decision(m,a,'motion','TRACK'),sum(1 for x in pred if x['model']==m and x['arm']==a and x['tool']=='direct'),total(m,a)] for m in models for a in ['menu','guided','native'] if (m,a) in D]))
tt=rows('timing_summary')
partial={(x['model'],x['arm'],x['length'],x['copies']):x for x in rows('partial_static')}
def letter_row(m):
    cells=[partial[m,'frames',str(n),str(c)]['letters_in_place'] for n in [8,16] for c in [1,2]]
    code=partial[m,'frames','all','all']
    return [names[m]]+cells+[code['letters_in_place'],code['parseable_codes'],code['count_mae'] or '—',code['parseable_counts']]
add('partial',tbl(['Model','8 · once','8 · twice','16 · once','16 · twice','All /128','Codes parsed /16','Count MAE','Counts parsed /16'],[letter_row(m) for m in models]))
add('timing',tbl(['Model','Red first','Blue first','Red first + hint','Blue first + hint'],[[names[m]]+[next(x['hits'] for x in tt if x['model']==m and x['first_listed']==b and x['explicit']==str(e)) for e in [0,1] for b in ['RED','BLUE']] for m in ['gpt','claude','gemini']]))
add('motion',tbl(['Model','PNGs /16','Video /16','Video pairs /8','Menu /16','Functions /16'],[[names[m],val(m,'frames','motion',16),val(m,'video','motion',16),val(m,'video','both_motion',8),val(m,'menu','motion',16),val(m,'native','motion',16)] for m in models]))
add('all',''.join('<details><summary>'+names[m]+'</summary>'+tbl(['Condition','Code','Count','Motion','Both ways','All','Strict','Relaxed','Unparsed','Capped'],[line(m,a) for a in labels if (m,a) in D])+'</details>' for m in models))
add('route',tbl(['Model','Model with menu','With hint','Fixed routing'],[[names[m],total(m,'menu'),total(m,'guided'),sum(int(x['correct']) for x in rows('fixed_route') if x['model']==m)] for m in models]))
add('cost',tbl(['Model','Set','Trials','Calls','Input','Output','Est. USD'],[[names[x['model']],x['experiment'],x['trials'],x['requests'],f"{int(x['input_tokens']):,}",f"{int(x['output_tokens']):,}",'$%.3f'%float(x['estimated_USD']) if x['estimated_USD'] else 'GPU'] for x in rows('usage')]))
add('bill','%.2f'%sum(float(x['estimated_USD'] or 0) for x in rows('usage')))
programs=rows('program_results')
add('programs',tbl(['Author','Merge','Merge + hint','Crossing','Crossing + hint'],[[names[m]]+[str(sum(int(x['correct']) for x in programs if x['model']==m and x['program']==task and x['hint']==h))+'/'+str(n) for task,n in [('merge',32),('cross',16)] for h in ['0','1']] for m in ['gpt','claude','gemini']]))
add('cases',j(scenes()))
add('labels',j(labels))
add('models',j({m:names[m] for m in models}))
traces={}
for m in models:
    for rec in read(Path('runs',m+'.jsonl'))+read(Path('control/runs',m+'.jsonl')):
        stages=[]
        for c in rec['calls']:
            answer=c['output'] or '(no text)'
            fn=', '.join(c.get('functions') or [])
            stages.append(c['prompt']+'\n\n'+('Requested function · '+fn+'\n' if fn else '')+'Reply · '+answer+'\nStop · '+str(c['stop']))
        traces[rec['id'],m,rec['arm']]='\n\n────────────\n\n'.join(stages)
add('predictions',j({x['id']+'|'+x['model']+'|'+x['arm']:[x['prediction'],x['via'],x['tool'],int(x['correct']),x['outcome'],traces[x['id'],x['model'],x['arm']]] for x in pred+extra}))
assert '@@' not in s
Path('Cross-frame-study.html').write_text(s,encoding='utf8')
