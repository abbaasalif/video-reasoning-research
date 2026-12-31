"""Independent, standard-library recount of the main E37 measurement from raw next-token scores.

This module imports no experiment code. It parses the actual event tables, reconstructs
the numbers from the original timestamps and tracks code changes and paired outcomes.
"""
from pathlib import Path
from collections import Counter,defaultdict
import math,csv,json,re,hashlib,itertools

MAIN=('forward','reverse','renamed','reverse_renamed')
FIELDS=('start','length','count')
FORMATS=('id','row','letter','given_id','given_row','given_letter','recipe')
PROBES=('field','operator','input1','input2')
NAMES=FORMATS+('field','operator','args','ordered','exact','program','all_forms','all_given')
PAIRS={'A':'row','B':'letter','C':'given_id','D':'recipe','E':'program'}
TIE='X'
def expect(x,what):
    if not x:raise ValueError('E37 verification failed for '+str(what))
def load(p):return json.loads(Path(p).read_bytes())
def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb')as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def exact(vector):
    """Subset-sum distribution. Each recording has an independent sign under the null."""
    v=[abs(z)for z in vector if z!=0]
    mid=sum(v);margin=abs(sum(vector))
    counts=[1]+[0]*mid
    high=0
    for val in v:
        for j in range(high,-1,-1):counts[j+val]+=counts[j]
        high+=val
    expect(sum(counts)==2**len(v),'sign-flip mass')
    return sum(w for j,w in enumerate(counts)if abs(2*j-mid)>=margin)/sum(counts)
def independently_label(raw,n):
    # Round published microsecond timestamps with the nominal capture rate.
    # Count action records, sum lengths and find first start after reversing each interval.
    items={}
    for role in 'abc':
        title=raw[role];spans=[]
        for action in raw['events']:
            if action['label']!=title:continue
            ab=[round(t*raw['metadata']['frame_rate']/1e6)for t in action['timestamps']]
            expect(ab==action['frame_ids'] and 0<=ab[0]<=ab[1]<n,'annotation endpoints')
            spans.append(ab)
        spans.sort();expect(all(x[1]<y[0]for x,y in zip(spans,spans[1:])),'overlap within type')
        items[title]=(spans[0][0],n-1-spans[-1][1],sum(b-a+1 for a,b in spans),len(spans))
    expect(len(items)==3,'three action titles')
    return items
def parse(text,original,rev):
    lines=text.splitlines()
    index=lines.index('Row | ID | Choice | start | length | count | Source action')
    events={};titles={}
    for line,number in zip(lines[index+1:index+4],'123',strict=True):
        row,key,token,start,length,count,title=line.split(' | ')
        a,b,c,d=original[title]
        expect(number==row and (int(start),int(length),int(count))==(b if rev else a,c,d),'verified log table')
        events[key]={'id':key,'row':row,'letter':token,'start':int(start),'length':int(length),'count':int(count)}
        titles[key]=title
    expect(len(events)==3 and len(set(titles.values()))==3 and set(x['letter']for x in events.values())==set('ABC'),'ID, title or letter')
    match=re.fullmatch(r'Compare ID ([A-Z]) with ID ([A-Z])\. (.*)',lines[index+4])
    expect(bool(match),'query line')
    a,b,question=match.groups()
    expect(a!=b and a in events and b in events,'arguments')
    return events,titles,a,b,question
def decision(logits,options,end):
    slots=[i for i,v in enumerate(logits)if v==max(logits)]
    return options[slots[-1 if end else 0]]
def evaluate(book,arguments,column,op):
    x,y=arguments
    if x==y:return 'invalid'
    value=book[x][column]-book[y][column]
    if value==0:return TIE
    return x if (value>0)==(op=='max')else y
def check_choices(group,ev,labels,a,b,column,op,last):
    goal=evaluate(ev,(a,b),column,op)
    expect(goal in (a,b),'non-tie reference')
    answer={part:decision(item['logits'],item['options'],last)for part,item in group.items()}
    parts={}
    for part in FORMATS:
        token='id' if part=='recipe'else part.split('_')[-1]
        d=group[part]
        expect(d['options']==sorted(r[token]for r in ev.values())+[TIE],'code options')
        parts[part]=answer[part]==ev[goal][token]
        if part.startswith('given_'):expect('The supplied selection is "'+labels[goal]+'".'in d['prompt'],'name reveal')
        if part=='recipe':expect('calculation is '+op+' of '+column+' over IDs '+a+' and '+b+'.'in d['prompt'],'operation reveal')
    f=answer['field'];o=answer['operator'];given=answer['input1'],answer['input2']
    expect(f in FIELDS and o in ('min','max')and set(given)<=set(ev),'legal outputs')
    parts['field']=f==column;parts['operator']=o==op;parts['args']=set(given)=={a,b}
    parts['ordered']=given==(a,b)
    parts['exact']=parts['field']and parts['operator']and parts['args']
    parts['program']=evaluate(ev,given,f,o)==goal
    parts['all_forms']=all(parts[x]for x in FORMATS[:3])
    parts['all_given']=all(parts[x]for x in FORMATS[3:6])
    expect(not parts['exact']or parts['program'],'exact program')
    return parts
def group_totals(answers):
    sums=Counter();strict={};questions=Counter()
    for (ix,mode,m),q in answers.items():
        expect(set(q)=={'min','max'},'both opposites')
        for k in NAMES:
            x=q['min'][k];y=q['max'][k]
            for label in (m,'all'):
                sums[label,k]+=int(x and y);questions[label,k]+=int(x)+int(y)
            strict.setdefault((ix,m,k),[]).append(int(x and y))
    joint=Counter()
    for (_,m,k),arr in strict.items():
        expect(len(arr)==4,'four primary presentations')
        for label in ('all',m):joint[label,k]+=all(arr)
    return sums,questions,joint
def differences(answers):
    out={}
    for code,k in PAIRS.items():
        gains=losses=0;changes=Counter()
        for (ix,mode,m),d in answers.items():
            x=all(z['id']for z in d.values());y=all(z[k]for z in d.values())
            gains+=int(y and not x);losses+=int(x and not y);changes[ix]+=int(y)-int(x)
        expect(all(-12<=v<=12 for v in changes.values()),'recording-level range')
        out[code]=dict(fixed=gains,lost=losses,p=exact(list(changes.values())),delta_pp=100*(gains-losses)/len(answers))
    last=0
    for j,k in enumerate(sorted(out,key=lambda u:out[u]['p'])):
        last=max(last,min(1.,out[k]['p']*(len(out)-j)));out[k]['holm']=last
    return out
def check(folder,rawpath=None,partial=None):
    folder=Path(folder)
    partial_mode=partial is not None
    raw=Path(rawpath)if rawpath else folder/'predictions.jsonl'
    videos=load(folder/'selected.json')
    samples=load(folder/'samples.json')
    runs=load(folder/'inputs.json')
    lock=load(folder/'preflight.json')
    expect(lock['passed']and len(videos)==len(runs)==144,'panel')
    n=partial if partial_mode else 144
    cases=[defaultdict(dict),defaultdict(dict)]
    meters=Counter();hashes=hashlib.sha256()
    templates={
    'Which event type starts earlier?':('start','min'),'Which event type starts later?':('start','max'),
    'Which event type lasts for fewer frames in total?':('length','min'),'Which event type lasts for more frames in total?':('length','max'),
    'Which event type occurs fewer times?':('count','min'),'Which event type occurs more times?':('count','max')}
    with raw.open(encoding='utf-8')as f:
        for j in range(n):
            ix=f'R{j+1:03d}'
            raw_ref=videos[ix];inp=runs[j]
            expect(ix==inp['id']and inp['frames']==samples[ix]['n'],'input links')
            original=independently_label(raw_ref,inp['frames'])
            requests=defaultdict(dict);keys=set()
            for num in range(656):
                d=json.loads(next(f))
                mode,m,op,k=d['key']
                expect((mode,m,op,k)not in keys and d['id']==ix and d['slot']==num and d['sheet']==inp['sheet'],'unique request')
                keys.add((mode,m,op,k))
                img=not k.startswith('text_');prefix='<|im_start|>user\n'+('<|vision_start|><|image_pad|><|vision_end|>'*(15 if img else 0))
                suffix='<|im_end|>\n<|im_start|>assistant\n'
                expect(d['prompt'].startswith(prefix)and d['prompt'].endswith(suffix),'chat framing')
                prompt=d['prompt'][len(prefix):-len(suffix)]
                msg=json.dumps([ix,num,d['key'],prompt,d['options']],ensure_ascii=False,separators=(',',':'))
                hashes.update(msg.encode()+b'\n')
                expect(len(d['options'])==len(d['logits'])and all(math.isfinite(x)for x in d['logits']),'finite choices')
                expect(max(d['logits'])<=d['top_logit']and d['choice']==decision(d['logits'],d['options'],False),'higher score')
                meters['tied']+=d['logits'].count(max(d['logits']))>1
                meters['with_frames'if img else'text_only']+=1
                if mode in MAIN and k in PROBES+FORMATS:requests[mode,m,op][k]=d
            expect(len(requests)==24,'complete main questions')
            assignments={}
            for (mode,m,op),g in requests.items():
                expect(set(g)==set(PROBES+FORMATS),'all main stages')
                ev,labels,a,b,query=parse(g['id']['prompt'],original,'reverse'in mode)
                expect(templates[query]==(m,op)and {labels[a],labels[b]}=={raw_ref['a'],raw_ref['b']},'same primary pair')
                prefix=g['id']['prompt'].split(query)[0]+query+'\n'
                expect(all(r['prompt'].startswith(prefix)for r in g.values()),'same evidence and question')
                expect(all('supplied selection' not in g[p]['prompt']and 'required calculation' not in g[p]['prompt'] for p in ('id','row','letter',*PROBES)),'unassisted prompts')
                codebook={name:(key,ev[key]['row'],ev[key]['letter'])for key,name in labels.items()}
                assignments.setdefault(mode,codebook)
                expect(codebook==assignments[mode],'stable codebook')
                for last in (0,1):cases[last][ix,mode,m][op]=check_choices(g,ev,labels,a,b,m,op,last)
            expect(len(keys)==656,'all requests present for '+ix)
            expect(assignments['forward']==assignments['reverse']and assignments['renamed']==assignments['reverse_renamed'],'playback preserves labels')
            orig=assignments['forward'];changed=assignments['renamed']
            for name in orig:
                expect(orig[name][1:]==changed[name][1:]and (orig[name][0]==changed[name][0])==(name==raw_ref['c']),'only two IDs exchanged')
        expect(not f.readline(),'trailing predictions')
    totals=[group_totals(x)for x in cases]
    contrasts=[differences(x)for x in cases]
    if partial_mode:return dict(videos=n,calls=n*656,checked=sum(len(v)for v in cases))
    expect(hashes.hexdigest()==lock['prompt_sha256'],'all planned prompt bytes')
    expect(meters['with_frames']==89280 and meters['text_only']==5184,'planned calls')
    output=load(folder/'primary.json')
    rows_checked=0
    for j,tag in enumerate(('primary','tie_check')):
        table={r['test']:r for r in output[tag]}
        for code,results in contrasts[j].items():
            trial=table[code]
            for name,val in results.items():
                expect(math.isclose(trial[name],val,rel_tol=1e-11),'paired '+tag+' '+code+' '+name)
            expect(bool(trial['passes_rule'])==(abs(trial['delta_pp'])>=5 and trial['lo']*trial['hi']>0 and trial['holm']<.05),'criterion')
        counts={ (x['relation'],x['method']):x for x in rows(folder/('results_alt.csv'if j else'results.csv'))if x['scope']=='core'}
        for k in totals[j][0]:
            for idx,name in enumerate(('both','correct','strict')):
                expect(int(counts[k][name])==totals[j][idx][k],('aggregate',tag,k,name));rows_checked+=1
    expect(meters['tied']==next(int(x['tied'])for x in rows(folder/'first_token.csv')if x['scope']=='total'and x['probe']=='all'),'tie count')
    return dict(meters=meters,checks=rows_checked,recordings=n,contrasts=contrasts[0],primary={f:{k:totals[0][0][f,k]for k in NAMES}for f in ('all',*FIELDS)})
