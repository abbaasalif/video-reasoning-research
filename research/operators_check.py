"""Independent E38 recount. Standard library only. No imports from the study or model calls."""
from collections import Counter,defaultdict
from itertools import product,groupby
from pathlib import Path
if __package__:
    from . import edition
else:
    import edition
from math import fsum,exp,isclose,isfinite
import csv,json,hashlib,sys,re,zipfile
COLS='start end length count'.split()
OPS=['min','max']
PROGRAMS=[f+' '+o for f,o in product(COLS,OPS)]
DESIGNS=[('letters','separate','joint'),('quantity_first','plain','q_first'),('comparison_first','plain','o_first')]
def check(condition,*reason):
    if not condition:raise ValueError('E38 '+' '.join(map(str,reason)))
def load(path):return json.loads(path.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(path):
    h=hashlib.sha256()
    with path.open('rb')as f:
        while b:=f.read(1<<20):h.update(b)
    return h.hexdigest()
def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='')as f:yield from csv.DictReader(f)
def numbers(record,r,back):
    n=r['frames'];hz=record['metadata']['frame_rate'];info={}
    for e in r['events']:
        offers=sorted(t['timestamps']for t in record['events']if t['label']==e['title'])
        ranges=[[round(t*hz/1e6)for t in z] for z in offers]
        check(ranges==e['spans']and bool(ranges),'timestamp mismatch',r['id'])
        lo,hi=ranges[0][0],ranges[-1][1]
        if back:lo,hi=n-hi-1,n-lo-1
        vals=[lo,hi,sum(b-a+1 for a,b in ranges),len(ranges)]
        info[e['id']]=dict(zip(COLS,vals))
    check(set(info)==set(r['pair'])and len(info)==2,'event pair')
    return info
def solve(values,q,o):
    a,b=values
    check(q in COLS and o in OPS and values[a][q]!=values[b][q],'nonunique target')
    return (min if o=='min'else max)([a,b],key=lambda k:values[k][q])
def select(scores,last):
    items=list(scores)
    return max(items[::-1]if last else items,key=lambda k:scores[k])
def probabilities(sc):
    z={k:exp(x-max(sc.values()))for k,x in sc.items()}
    return {k:v/fsum(z.values())for k,v in z.items()}
def decode_all(s,last):
    # Inputs are dictionaries of operation meanings read literally from the model's prompts.
    pick=lambda d:select(d,last)
    out={}
    for code,d in s.items():
        if code in ('A','B'):
            pair=pick(d['quantity'])+' '+pick(d['comparison'])
            out[code,'separate']=pair
            out[code,'joint']=pick(d['program'])
            p=probabilities(d['program'])
            q={v:fsum(p[v+' '+o]for o in OPS)for v in COLS}
            o={v:fsum(p[f+' '+v]for f in COLS)for v in OPS}
            out[code,'marginal']=pick(q)+' '+pick(o)
        else:
            check(code=='words','unknown menu')
            out[code,'plain']=pick(d['word_q'])+' '+pick(d['word_o'])
            if 'direct'not in d:continue
            out[code,'direct']=pick(d['direct'])
            for name,flip in [('q',False),('o',True)]:
                first=name+'_first'
                root=probabilities(d[first]);a=pick(d[first]);b=pick(d['given_'+a])
                out[code,first]=' '.join([b,a]if flip else[a,b])
                joint={}
                for v,x in root.items():
                    for w,y in probabilities(d['given_'+v]).items():
                        joint[' '.join([w,v]if flip else[v,w])]=x*y
                out[code,name+'_tree']=pick(joint)
    if 'B'in s:out['AB','combined']=pick({k:s['A']['program'][k]+s['B']['program'][k]for k in PROGRAMS})
    return out
def raw_items(root,run,receipt):
    digest_pred=hashlib.sha256();members=[];t=0
    with edition.expanded(root/'predictions.jsonl').open('rb')as f:
        for k,item in run['blocks'].items():
            path=root/'raw'/k
            check(item['sha256']==digest(path),'corrupt block',k)
            with zipfile.ZipFile(path)as z:
                for filename in z.namelist():
                    payload=z.read(filename);members.append(sha(payload));r=json.loads(payload)
                    check(filename==f"records/O{len(members):03d}.json" and filename=='records/'+r['id']+'.json','block order')
                    check(r['hashes']==run['hashes']and len(r['decisions'])==720,'recording',filename)
                    for i,row in enumerate(r['decisions']):
                        t+=1;line=f.readline();digest_pred.update(line)
                        check(row['slot']==i and json.loads(line)==dict(id=r['id'],sheet=r['sheet'],**row),'row differs from runtime',t)
                        yield r['id'],r['sheet'],row
            check(item['last']==len(members),'block end')
        check(not f.read(1) and t==184320 and digest_pred.hexdigest()==receipt['sha256'],'stream')
    check(len(members)==256 and members==receipt['source_sha256'],'original digests')
def parse(r,records,wrappers,values,run,dh,language):
    k=r['id'];groups={};order=[];anchors={};ties=0
    for i,(_,sheet,trial)in enumerate(records):
        play,style,q,o,book,stage=trial['key'];options=trial['options'];raw=trial['prompt']
        check(play in ('forward','reverse')and style in ('short','alternate','copy','text')and q in COLS and o in OPS,'unexpected question')
        count=0 if style=='text'else 15
        check(sheet==r['sheet']and raw.count('<|image_pad|>')==count,'images',k,i)
        force=stage.split('_',1)[1]if stage.startswith('given_')else''
        start,end=wrappers[count];end+=force
        check(raw.startswith(start)and raw.endswith(end),'prefix mismatch',k,i)
        text=raw[len(start):-len(end)]
        data=[k,i,trial['key'],text,force,options]
        dh.update(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
        lines=text.splitlines();offset=lines.index('ID | start | end | length | count | Source action')
        table=values[play]
        for j,e in enumerate(r['events']):
            parts=lines[offset+1+j].split(' | ')
            check(parts==[e['id']]+[str(table[e['id']][f])for f in COLS]+[e['title']],'table facts',k,i)
        ask=lines[offset+3];a,b=r['pair'];pre=f'Compare ID {a} with ID {b}. '
        check(ask.startswith(pre),'ID instruction')
        question=ask[len(pre):]
        if style=='copy':check(question==f'The required operation is given. Use quantity {q} and comparison {o}.','copy control')
        else:
            lp=('short'if style=='text'else style,q,o)
            check(question==language.setdefault(lp,question) and question.endswith('?'),'question changed',lp)
        anchor=(play,style,q,o)
        check(lines[:offset+4]==anchors.setdefault(anchor,lines[:offset+4]),'unmatched data')
        if book in ('A','B'):
            entries=[line.split(' = ')for line in lines[offset+5:]]
            check([x[0]for x in entries]==options,'letters',k,i)
            meanings=[x[1]for x in entries]
            check(dict(zip(meanings,options))==r['menus'][book][stage],'menu mismatch',k)
            check(set(meanings)==set({'program':PROGRAMS,'quantity':COLS,'comparison':OPS}[stage]),'option space')
        else:
            check(book=='words','unexpected output')
            if stage=='direct':want=sorted([a,b])
            elif stage in ('word_o','o_first'):want=OPS
            elif stage in ('word_q','q_first'):want=COLS
            else:
                check(force in COLS+OPS,'unknown forced token')
                want=[' '+s for s in (OPS if force in COLS else COLS)]
            check(want==options,'word options',stage,k,i)
            meanings=[v.strip()for v in options]
        logits=trial['logits'];top=trial['top_logit']
        check(len(options)==len(set(options))==len(logits) and all(isfinite(x)for x in logits+[top]),'nonfinite')
        check(trial['choice']==options[logits.index(max(logits))]and max(logits)<=top,'logit winner')
        check(all(tok in run['vocab']for tok in options),'vocabulary')
        if trial['top_text']in options:check(logits[options.index(trial['top_text'])]==top and run['vocab'][trial['top_text']]==trial['top_id'],'unrestricted score')
        ties+=int(logits.count(max(logits))>1)
        nested=groups.setdefault(anchor,{}).setdefault(book,{})
        check(stage not in nested,'duplicate decision')
        nested[stage]=dict(zip(meanings,logits))
    check(len(groups)==64 and i==719,'question count')
    return groups,ties

def exact_probability(deltas):
    # Expand the polynomial of all possible subset sums. Complementing a subset negates its score.
    magnitudes=[abs(x)for x in deltas if x!=0]
    poly=[1]
    for n in magnitudes:
        later=[0]*n+poly
        for j,x in enumerate(poly):later[j]+=x
        poly=later
    half=sum(magnitudes);limit=abs(sum(deltas))
    return sum(c for j,c in enumerate(poly)if abs(2*j-half)>=limit)/sum(poly)
def compare_record(r,values,groups,route,pairs,last):
    k=r['id'];decoded={};both=defaultdict(dict)
    for (play,style,q,o),scores in groups.items():
        gold=solve(values[play],q,o)
        for (book,method),output in decode_all(scores,last).items():
            if method=='direct':f=t='';ans=output;exact=''
            else:
                f,t=output.split()
                ans=solve(values[play],f,t)
                exact=str(int(f==q and t==o))
            same=int(ans==gold)
            decoded[play,style,q,o,book,method]=(f,t,ans,gold,exact,str(same))
            both[play,style,q,book,method][o]=(f,t,ans,gold,exact,str(same))
    check(len(decoded)==592 and len(both)==296,'route count',k)
    for _ in range(592):
        row=next(route)
        key=tuple(row[u]for u in ('play','wording','field','operator','book','method'))
        check(row['id']==k and decoded.pop(key)==tuple(row[u]for u in ('quantity','comparison','answer','reference','exact','answer_ok')),'execution mismatch',k,key)
        check({row['left'],row['right']}==set(r['pair']),'inputs',k)
        check(row['accidental']==('' if row['method']=='direct'else str(int(row['exact']=='0'and row['answer_ok']=='1'))),'accidental result')
    out={}
    for _ in range(296):
        p=next(pairs)
        key=tuple(p[u]for u in ('play','wording','field','book','method'))
        decoded=both.pop(key)
        check(p['id']==k and set(decoded)==set(OPS),'opposite coverage')
        ex=int(all(row[4]=='1'for row in decoded.values()))if key[-1]!='direct'else None
        win=int(all(row[5]=='1'for row in decoded.values()))
        check(p['answer_ok']==str(win)and p['exact']==('' if ex is None else str(ex)),'pair mismatch',key)
        check(p['accidental']==(''if ex is None else str(int(win and not ex))),'coincidental pair',key)
        play,wording,q,book,method=key
        for op in OPS:
            check(tuple(p[op+'_'+c]for c in ('quantity','comparison','answer','reference'))==decoded[op][:4],'pair identity',key)
        for col in COLS:
            check(int(p['conflict_'+col])==int(solve(values[play],q,'min')!=solve(values[play],col,'min')),'conflict flag')
        out[key]=(ex,win)
    return out
def paired_stats(series):
    results={}
    for key,rows in series.items():
        matrix=Counter();diff=[]
        for counts in rows:
            matrix.update(counts)
            diff.append(counts[0,1]-counts[1,0])
        n=sum(matrix.values())
        results[key]=dict(recordings=len(rows),pairs=n,before=matrix[1,0]+matrix[1,1],after=matrix[0,1]+matrix[1,1],
            fixed=matrix[0,1],lost=matrix[1,0],both=matrix[1,1],neither=matrix[0,0],videos_up=sum(x>0 for x in diff),
            videos_down=sum(x<0 for x in diff),videos_same=diff.count(0),delta_pp=100*sum(diff)/n,p=exact_probability(diff))
    order=sorted(results,key=lambda key:results[key]['p'])
    adjusted=0
    for ix,key in enumerate(order):
        d=results[key]
        adjusted=min(1,max(adjusted,d['p']*(len(order)-ix)))
        d['holm']=adjusted
    return results
def recount(root):
    root=Path(root);inputs=load(root/'inputs.json');all_sources=load(root/'selected.json')
    lock=load(root/'preflight.json');run=load(root/'runtime.json');receipt=load(root/'receipt.json')
    check(len(inputs)==256 and run['complete']and run['videos']==256 and lock['expected']==run['decisions']==184320,'run coverage')
    check(run['frozen']and not run['training']and run['model']=='Qwen/Qwen3-VL-2B-Instruct'and run['revision']=='89644892e4d85e24eaac8bacfd4f463576704203','checkpoint')
    check(all(edition.original_digest(root/k)==v for k,v in {**lock['hashes'],**run['hashes']}.items()),'inputs')
    check(lock['locked_at_utc']and run['hashes']['preflight.json']==digest(root/'preflight.json'),'lock')
    wrappers={x['images']:(x['prefix'],x['suffix'])for x in receipt['wrapper']}
    check(set(wrappers)=={15,0}and all(a.count('<|image_pad|>')==n and b.startswith('<|im_end|>')and 'assistant'in b for n,(a,b)in wrappers.items()),'prompt envelope')
    sets=['first','last']
    streams=[(csvrows(root/f'routes{s}.csv'),csvrows(root/f'pairs{s}.csv'))for s in ('','_last')]
    raw=raw_items(root,run,receipt);proof=hashlib.sha256()
    series=[defaultdict(list),defaultdict(list)];summaries=defaultdict(Counter);language={};tied=0;intervals=0
    for r,(k,records)in zip(inputs,groupby(raw,key=lambda item:item[0]),strict=True):
        check(k==r['id']and edition.original_digest(root/'sheets'/f'{k}.jpg')==r['sheet'],'image',k)
        ref={play:numbers(all_sources[k],r,play=='reverse')for play in ('forward','reverse')}
        intervals+=sum(row['count']for row in ref['forward'].values())
        nonoverlap=set(r['pair']).isdisjoint('ABCDEFGH')
        check(nonoverlap and set(r['menus'])=={'A','B'},'assignment')
        for stage,lookup in r['menus']['A'].items():
            other=r['menus']['B'][stage]
            check(list(lookup)==list(other) and set(lookup.values())==set(other.values()) and all(v!=other[m]for m,v in lookup.items()),'recoding')
        groups,t=parse(r,records,wrappers,ref,run,proof,language)
        tied+=t
        for last,streams0 in enumerate(streams):
            out=compare_record(r,ref,groups,*streams0,bool(last))
            if not last:
                for (play,w,q,book,method),(exact,win)in out.items():
                    for field in [q,'all']:
                        d=summaries['/'.join(['main'if w in ('short','alternate')else w,field,method])]
                        d.update(n=1,exact=exact or 0,answers=win)
            for label,base,treat in DESIGNS:
                for scope,j in product(['all','start'],[0,1]):
                    records=Counter()
                    for (play,w,q,book,method),pair in out.items():
                        if w not in ('short','alternate') or (scope=='start'and q!='start')or method!=base:continue
                        candidate=out[play,w,q,book,treat]
                        records[pair[j],candidate[j]]+=1
                    check(sum(records.values())==(8 if label=='letters'else 4)*(4 if scope=='all'else 1),'pair population')
                    series[last][label,base,treat,scope,['exact','answer_ok'][j]].append(records)
    check(intervals==lock['intervals']and proof.hexdigest()==lock['prompt_sha256']and len(set(language.values()))==len(language)==16,'preflight')
    check(all(next(s,None)is None for v in streams for s in v),'extra scores')
    rows=list(csvrows(root/'tie_check.csv'));primary=list(csvrows(root/'primary.csv'))
    check(rows[:12]==primary and len(rows)==24 and len(primary)==12,'primary coverage')
    counts=[]
    for name,unit in zip(sets,series):
        stats=paired_stats(unit)
        for row in [r for r in rows if r['analysis']==name]:
            key=tuple(row[f]for f in ('interface','base','alternative','scope','endpoint'))
            d=stats.pop(key)
            for f,v in d.items():
                check(float(row[f])==v or isclose(float(row[f]),v,rel_tol=1e-12,abs_tol=0),'primary',name,key,f)
            passes=abs(d['delta_pp'])>=5 and (float(row['lo'])>0 or float(row['hi'])<0)and d['holm']<.05
            check(int(row['material'])==int(passes),'decision',name,key)
            if name=='first':counts.append([d['before'],d['after'],d['fixed'],d['lost']])
        check(not stats,'missing test')
    return dict(recordings=len(inputs),intervals=intervals,prompts=run['decisions'],top_score_ties=tied,question_texts=len(language),
        program_rows_per_tie_rule=len(inputs)*592,paired_rows_per_tie_rule=len(inputs)*296,contrasts=len(rows),primary=counts,totals=dict(summaries))
if __name__=='__main__':
    result=recount(Path(sys.argv[1])if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'outputs'/'Operators')
    print('E38 recount passed',json.dumps({k:v for k,v in result.items()if k!='totals'}))
