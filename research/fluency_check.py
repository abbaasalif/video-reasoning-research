"""Independent E39 audit from compressed Colab records. No study code, network or third party packages."""
from collections import Counter,defaultdict
from math import isclose,isfinite
from itertools import product
from pathlib import Path
if __package__:
    from . import edition
else:
    import edition
import csv,json,zipfile,hashlib,re,unicodedata,sys
def require(x,*context):
    if not x:raise ValueError('E39 '+' '.join(map(str,context)))
def read(path):
    with path.open(newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def check_file(p,h):
    require(p.is_file() and edition.original_digest(p)==h,'file changed',p)
COLS=('start','end','length','count')
OPS=('min','max')
PHRASES=['start time','finish time','duration','count']
NATURAL={k:v for k,v in zip(PHRASES,COLS)}
DIRECTION={'smaller':'min','larger':'max'}
def normalize(s):
    t=' '.join(unicodedata.normalize('NFKC',s).casefold().split())
    return t.replace('**','').strip(" .‘’“”'\"\x60")
def parse(t):
    if t['stop']!='eos':return None
    s=normalize(t['prefix']+t['reply'])
    mode,part=t['key'][-2:]
    if mode=='legacy':
        value=s.strip('() ').replace(',',' ').split()
        if part=='word_o' and len(value)==1 and value[0]in OPS:return value[0]
        if part=='word_q' and len(value)==1 and value[0]in COLS:return value[0]
        if part in ('given_min','given_max','o_first')and len(value)==2 and value[0]in OPS and value[1]in COLS and part in ('given_'+value[0],'o_first'):
            return value[1],value[0]
        return None
    for first in ('use the ','take the ','choose the ','compare the ','select the ','the ','use ','take ','choose ','compare ','select '):
        if s.startswith(first):
            s=s[len(first):];break
    if part=='order':return DIRECTION.get(s.removesuffix(' value'))
    if part=='amount'or part.startswith('ask_'):return NATURAL.get(s)
    head,_,body=s.partition(' ')
    if head in DIRECTION and body in NATURAL and part in ('joint',DIRECTION[head]):
        return NATURAL[body],DIRECTION[head]
def programs(d):
    def col(x):return x[0] if x else None
    j=parse(d['joint']);o=parse(d['order'])
    return dict(independent=(parse(d['amount']),o),conditional=(col(parse(d[o]))if o else None,o),joint=j or (None,None))
def legacy_programs(d):
    po=parse(d['word_o'])
    suffix=parse(d['given_'+po])if po else None
    u=dict(free_independent=(parse(d['word_q']),po),free_joint=parse(d['o_first'])or(None,None),free_conditional=(suffix[0]if suffix else None,po))
    for name in ['first','last']:
        def pick(key):
            r=d[key];v=r['scores']
            j=next(i for i in (range(len(v))if name=='first'else reversed(range(len(v))))if v[i]==max(v))
            return r['options'][j].strip()
        o=pick('word_o');z=pick('o_first')
        u[name+'_independent']=pick('word_q'),o
        u[name+'_joint']=pick('given_'+z),z
        u[name+'_conditional']=pick('given_'+o),o
    return u
def numbers(record,r,rev):
    cols={};hz=record['metadata']['frame_rate']
    for e in r['events']:
        ranges=sorted([round(v*hz/1e6)for v in t['timestamps']]for t in record['events']if t['label']==e['title'])
        require(ranges==e['spans']and len(ranges)>0,'interval',r['id'])
        low,high=ranges[0][0],ranges[-1][1]
        if rev:low,high=r['frames']-1-high,r['frames']-1-low
        cols[e['id']]=dict(zip(COLS,[low,high,sum(b-a+1 for a,b in ranges),len(ranges)]))
    require(len(cols)==2 and set(cols)==set(r['pair']),'pair')
    return cols
def printed(body):
    matches=re.findall(r'^([A-Z]) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (.+)$',body,re.M)
    return {v[0]:dict(zip(COLS,map(int,v[1:5]))) for v in matches}
def winner(cols,q,o):
    if q not in COLS or o not in OPS:return None
    require(len({row[q]for row in cols.values()})==2,'conflicting labels')
    return (min if o=='min'else max)(cols,key=lambda k:cols[k][q])
def records(base,split,tag):
    root=base/'raw'/split/tag
    run=load(root/'runtime.json')
    require(run['tag']==tag and run['split']==split and run['complete'] and run['frozen']and not run['training'],'runtime',split,tag)
    require(run['revision']==('89644892e4d85e24eaac8bacfd4f463576704203'if tag=='qwen'else'be92141c8d0ceb98596a923c308ac2bbb4a7c466'),'model')
    require(run['cap']==20 and run['dtype']=='torch.bfloat16','runtime config')
    for k,h in run['hashes'].items():check_file(base/k,h)
    total=0
    for index,(nm,data)in enumerate(run['blocks'].items()):
        require(nm==f'block{index:02d}.zip','block')
        archive=root/nm;check_file(archive,data['sha'])
        with zipfile.ZipFile(archive)as z:
            for filename in z.namelist():
                total+=1
                k=('D'if split=='dev'else'F')+f'{total:03}'
                rec=json.loads(z.read(filename))
                require(filename==k+'.json' and rec['id']==k and rec['tag']==tag and run['hashes']==rec['hashes'],'id or provenance',k)
                require(len(rec['rows'])==run['per_video'],'incomplete',tag,k)
                yield k,rec,run
        require(total==data['through'],'order')
    require(total==run['videos']==(16 if split=='dev'else 160),'coverage',tag,split)
def signs(d):
    # Exact distribution via subset sums, independently of E39's signed histogram.
    nums=[abs(x)for x in d if x];z=sum(nums);limit=abs(sum(d))
    count=[0]*(z+1);count[0]=1
    for i in nums:
        for j in range(z,i-1,-1):count[j]+=count[j-i]
    return sum(v for i,v in enumerate(count)if abs(2*i-z)>=limit)/(1<<len(nums))
def audit_record(k,rec,run,r,labels,proof,supplement=False):
    require(rec['sheet']==r['sheet'] and rec['other']==r['other'],'images',k)
    values={play:numbers(labels,r,play=='reverse')for play in ('forward','reverse')}
    history={};groups=defaultdict(dict);index=Counter();bad=0;raw=[]
    for slot,t in enumerate(rec['rows']):
        media,play,w,q,o,style,part=t['key'];x=t['prompt'];p=t['prefix']
        require(slot==t['slot']and q in COLS and o in OPS,'question',k,slot)
        h=None if media in ('text','names')else r['other']if media in ('other','wrong')else r['sheet']
        require(h==t['media_sha'] and (media in ('names','text')or h),'media',k,slot)
        body=[k,slot,t['key'],x,p,t['options'],h]
        proof.update((json.dumps(body,ensure_ascii=False,separators=(',',':'))+'\n').encode())
        g=groups[tuple(t['key'][:-1])]
        require(part not in g,'duplicate row',k,slot);g[part]=t
        a,b=r['pair'];require(f'Compare ID {a} with ID {b}. 'in x,'fixed arguments',k,slot)
        tok=t['generated'];require(0<len(tok)<=20 and len(tok)==len(t['values'])and all(map(isfinite,t['values'])),'generation',k,slot)
        require(all(v not in run['stop_ids']for v in tok[:-1])and ((t['stop']=='eos'and tok[-1]in run['stop_ids'])or(t['stop']=='cap'and tok[-1]not in run['stop_ids'] and len(tok)==20)),'stop',k,slot)
        bad+=int(t['stop']=='cap')
        if media not in ('bare','names','wrong'):
            key=x.split('Compare ID ')[0]
            if key not in history:history[key]=printed(x)
            require(history[key]==values[play],'printed numbers',k,slot)
        else:require(' | 'not in x,'table leak',k,slot)
        if p:
            if style=='legacy':
                require(part=='given_'+p and p in OPS,'legacy prefix')
            else:require(p==('Use the 'if style in ('sentence','last','request')else '')+('larger' if part=='max'else'smaller')and part in OPS,'natural prefix')
        if style=='legacy':
            require(len(t['options'])==len(t['scores']) and all(isfinite(v) and v<=t['values'][0]for v in t['scores']),'scores')
        else:require(not t['options']and not t['scores'],'no mask')
        index[media]+=1
    expected=Counter(matched=80)if k[0]=='D'else Counter(matched=624 if run['tag']=='qwen'else 464,text=288,other=288,bare=48,names=48,wrong=48)
    if supplement:expected=Counter(matched=160 if k[0]=='D'else 320)
    require(index==expected,'input counts',k,index)
    return groups,values,bad
def supplement_audit(root,split='test'):
    extra=root/'robust';info=load(extra/'selection.json');sample=load(root/'selected.json')
    for k,h in load(extra/'development.json')['hashes'].items():check_file(extra/k,h)
    if split=='test':
        plan=load(extra/'preflight.json')
        for k,h in plan['hashes'].items():check_file(extra/k,h)
    dev=held=0;counts={};num_scores=0
    for tag in ('qwen','smol'):
        stages=['dev'] if split=='dev'else ['dev','test']
        for stage in stages:
            inputs={r['id']:r for r in load(root/(stage+'.json'))}
            require(list(inputs.values())==load(extra/(stage+'.json')),'supplement sample')
            acc=Counter();proof=hashlib.sha256()
            for k,rec,meta in records(extra,stage,tag):
                buckets,cols,_=audit_record(k,rec,meta,inputs[k],sample[k],proof,True)
                pairs=defaultdict(list);strict=defaultdict(list)
                for (media,play,w,q,o,fmt),g in buckets.items():
                    require(media=='matched' and (w=='copy' if stage=='dev'else fmt==info['chosen'][tag]),'secondary input')
                    for m,(a,b)in programs(g).items():
                        correct=int((a,b)==(q,o));valid=int(bool(a and b))
                        acc[fmt,m,'exact']+=correct
                        acc[fmt,m,'valid']+=valid
                        if w=='copy':
                            acc[m,'copy']+=correct
                            acc[m,'valid_copy']+=valid
                        actual=winner(cols[play],a,b)
                        answer=int(actual==winner(cols[play],q,o))
                        pairs[play,w,q,m].append((correct,answer,valid))
                if stage=='dev':dev+=len(rec['rows']);continue
                held+=len(rec['rows'])
                for (play,w,q,m),answers in pairs.items():
                    require(len(answers)==2,'secondary pairs')
                    for field in (q,'all'):
                        key='copy' if w=='copy'else'natural',m,field
                        acc[key,'n']+=1
                        for label,u,v in zip(('exact','answer_ok','valid'),*answers,strict=True):
                            acc[key,label]+=u*v
                            strict[key,label].append(u*v)
                for (key,label),statuses in strict.items():acc[key,'strict_'+label]+=int(all(statuses))
            if stage=='dev':
                ranks={}
                for rank,fmt in enumerate(['last','plain','request','list']):
                    vals=[];valid=0
                    for m in ['independent','conditional','joint']:
                        d=next(r for r in info['scores']if r['reader']==tag and r['style']==fmt and r['method']==m)
                        require(d['exact']==acc[fmt,m,'exact'] and d['parsed']==acc[fmt,m,'valid'] and d['n']==128,'secondary selection')
                        vals.append(d['exact']);valid+=d['parsed']
                    ranks[fmt]=min(vals),sum(vals),valid,-rank
                win=max(ranks,key=ranks.get)
                require(win==info['chosen'][tag]and (ranks[win][0]>=116)==info['development_pass'][tag],'secondary choice')
                counts[tag]=[win,*ranks[win][:3]]
                continue
            require(proof.hexdigest()==plan['prompt_sha256'][tag],'secondary test lock')
            for r in read(extra/'scores.csv'):
                if r['reader']!=tag:continue
                num_scores+=1
                key=r['family'],r['method'],r['field']
                for col in ('n','exact','answer_ok','valid','strict_exact','strict_answer_ok','strict_valid'):
                    require(int(r[col])==acc[key,col],'supplement',tag,key,col)
            for r in read(extra/'test_copy.csv'):
                if r['reader']==tag:
                    require(int(r['exact'])==acc[r['method'],'copy']and int(r['valid'])==acc[r['method'],'valid_copy'],'copy supplement')
    require(dev==5120 and (split=='dev' or (held==102400 and num_scores==60)),'supplement counts')
    return dict(development=counts,dev_generations=dev,test_generations=held,summary_rows_recomputed=num_scores)
def recount(root,split='test'):
    dev=load(root/'development.json')
    for k,h in dev['hashes'].items():check_file(root/k,h)
    sample=load(root/'selected.json')
    prior=read(root/'prior.csv');sources=read(root/'sources.csv')
    require(len(prior)==788 and len(sources)==176 and len(sample)==176,'manifest')
    for field in ('source','sha256'):
        require(len({row[field]for row in prior+sources})==964,'reuse',field)
    require('video_10156'not in {row['source']for row in sources} and load(root/'duplicate_check.json')['exact_frames']==676,'duplicate')
    data=load(root/'inputs.json');ids={r['id']:r for r in data}
    require(len(data)==len(ids)==176 and data[:16]==load(root/'dev.json')and data[16:]==load(root/'test.json'),'split')
    for t in sources:
        k=t['id'];r=ids[k];require(r['sheet']==t['sheet']and sample[k]['source']==t['source'],'sheet or source')
        require(edition.original_digest(root/'sheets'/(k+'.jpg'))==t['sheet'],'archived image fingerprint', k)
        if k[0]=='F':
            donor=ids[r['donor']]
            require(donor['id'][0]=='F' and r['other']==donor['sheet'] and donor['id']!=k,'reassignment')
            target={e['title']for e in r['events']}
            require(not target.intersection(evt['label']for evt in sample[donor['id']]['events']),'donor has same label')
    require(len({r['other']for r in data[16:]})==160,'donor reuse')
    choice=load(root/'selection.json');counts={};total=0
    for tag in ('qwen','smol'):
        count=Counter();proof=hashlib.sha256()
        for k,z,meta in records(root,'dev',tag):
            buckets,_,bad=audit_record(k,z,meta,ids[k],sample[k],proof)
            for (_,play,w,q,o,fmt),d in buckets.items():
                require(w=='copy'and play=='forward','development condition')
                for m,(a,b)in programs(d).items():
                    count[fmt,m,'pass']+=int((a,b)==(q,o))
                    count[fmt,m,'valid']+=int(bool(a and b))
            total+=len(z['rows'])
        require(proof.hexdigest()==dev['prompt_sha256'],'dev prompts',tag)
        ranks={}
        for fmt in ('phrase','sentence'):
            vals=[]
            parsed=0
            for m in ('independent','conditional','joint'):
                v=next(r for r in choice['scores']if (r['reader'],r['style'],r['method'])==(tag,fmt,m))
                require((v['exact'],v['parsed'],v['n'])==(count[fmt,m,'pass'],count[fmt,m,'valid'],128),'dev analysis')
                vals.append(v['exact']);parsed+=v['parsed']
            ranks[fmt]=(min(vals),sum(vals),parsed,int(fmt=='phrase'))
        win=max(ranks,key=ranks.get)
        require(win==choice['chosen'][tag]and choice['development_pass'][tag]==(ranks[win][0]>=116),'dev choice')
        counts[tag]=[win,*ranks[win][:3]]
    require(total==2560,'dev total')
    result=dict(development=counts,dev_generations=total)
    if split=='dev':return result
    lock=load(root/'preflight.json')
    for name,h in lock['hashes'].items():check_file(root/name,h)
    main=[];scores=read(root/'scores.csv');test_count=0;caps=Counter();aux={}
    for tag in ('qwen','smol'):
        proof=hashlib.sha256();aggregate=Counter();per_video=defaultdict(list);fix=Counter();checks=0
        for k,z,meta in records(root,'test',tag):
            buckets,values,bad=audit_record(k,z,meta,ids[k],sample[k],proof)
            test_count+=len(z['rows']);caps[tag]+=bad
            pair=defaultdict(dict);strict=defaultdict(list)
            require(meta['style']==choice['chosen'][tag],'style')
            for (media,play,w,q,o,fmt),d in buckets.items():
                if fmt=='id':
                    text=d['direct'];s=normalize(text['prefix']+text['reply'])if text['stop']=='eos'else ''
                    idtext=re.sub(r'^id\s*[:=]?\s*','',s).strip().upper()
                    pred={'direct':(None,None)}
                elif fmt=='legacy':
                    pred=legacy_programs(d)
                else:
                    require(fmt==meta['style'],'changed style',k)
                    pred=programs(d)
                    if 'ask_min'in d:
                        current=pred['independent'][1]
                        pred['followup']=(parse(d['ask_'+current]) if current else None,current)
                table=values[play];truth=winner(table,q,o)
                for method,(a,b)in pred.items():
                    answer=idtext if method=='direct'else winner(table,a,b)
                    code='legacy'if fmt=='legacy'else 'copy'if w=='copy'else 'natural'
                    key=(media,code,method,play,w,q)
                    pair[key][o]=((a,b)==(q,o),answer==truth,answer in ids[k]['pair'])
            for key,d in pair.items():
                media,code,m,play,w,q=key
                require(set(d)==set(OPS),'paired questions')
                ok=tuple(int(a and b) for a,b in zip(d['min'],d['max']))
                for group in (q,'all'):
                    sig=media,code,m,group
                    aggregate[sig,'n']+=1
                    for index,metric in enumerate(('exact','answer_ok','valid')):
                        aggregate[sig,metric]+=ok[index]
                        strict[sig,metric].append(ok[index])
                if media=='matched'and q=='start'and code=='natural'and m=='conditional':
                    prev=pair[media,code,'independent',play,w,q]
                    for index in (0,1):
                        old=int(prev['min'][index] and prev['max'][index])
                        fix[index,old,ok[index]]+=1
                        per_video[index,k].append(ok[index]-old)
            for (sig,measure),vals in strict.items():aggregate[sig,'strict_'+measure]+=min(vals)
        require(proof.hexdigest()==lock['prompt_sha256'][tag],'locked requests',tag)
        for s in scores:
            if s['parser']!='main' or s['reader']!=tag:continue
            sig=s['media'],s['family'],s['method'],s['field']
            for measure in ('n','exact','answer_ok','valid','strict_exact','strict_answer_ok','strict_valid'):
                if not s[measure]:continue
                require(int(s[measure])==aggregate[sig,measure],'recount',tag,sig,measure,aggregate[sig,measure],s[measure])
            checks+=1
        require(checks==len([1 for key in aggregate if key[-1]=='n']),'missing scores')
        for i,metric in enumerate(('exact','answer_ok')):
            d=[sum(t)for (j,k),t in per_video.items()if j==i]
            require(len(d)==160 and sum(n for (j,_,_),n in fix.items()if j==i)==960,'denominator')
            before=fix[i,1,1]+fix[i,1,0];after=fix[i,1,1]+fix[i,0,1]
            main.append(dict(reader=tag,endpoint=metric,n=960,before=before,after=after,fixed=fix[i,0,1],lost=fix[i,1,0],
                             p=signs(d),delta_pp=100*sum(d)/960))
        aux[tag]=checks
    running=0.
    for i,row in enumerate(sorted(main,key=lambda r:r['p'])):
        running=max(running,min(1.,(len(main)-i)*row['p']))
        row['holm']=running
    for row,v in zip(main,read(root/'primary.csv'),strict=True):
        for name,item in row.items():
            require(item==v[name] if type(item)==str else isclose(item,float(v[name]),rel_tol=1e-10,abs_tol=1e-15),'test',name,item,v[name])
    require(test_count==404480,'test total')
    result.update(test_generations=test_count,caps=dict(caps),summary_rows_recomputed=aux,primary=main,supplement=supplement_audit(root))
    return result
if __name__=='__main__':
    print(json.dumps(recount(Path(__file__).resolve().parents[1]/'outputs'/'Fluency','dev' if '--dev'in sys.argv else 'test'),indent=1))
