"""Verify and preserve original compressed blocks. Recheck against all prompt hashes."""
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import sys,zipfile,json,hashlib,math
from panel import work,load,sha,write
from questions import plan,material,build,expected,CAP,batch_key
def source(split,tag):
    return Path('raw')/split/tag
def read_records(split,tag,dir=None):
    dir=source(split,tag)if dir is None else dir
    meta=load(dir/'runtime.json')
    n=0
    for j,(filename,s)in enumerate(meta['blocks'].items()):
        assert filename==f'block{j:02d}.zip'
        data=dir/filename
        assert data.stat().st_size==s['bytes'] and sha(data.read_bytes())==s['sha']
        with zipfile.ZipFile(data)as z:
            for f in z.namelist():
                n+=1
                assert f==('F'if split=='test'else'D')+f'{n:03d}.json'
                row=json.loads(z.read(f))
                assert row['id']==f[:-5]and row['tag']==tag and row['hashes']==meta['hashes']
                yield row
        assert n==s['through']
    assert n==meta['videos']
def digest(proof,id,slot,args,body,pfx,opts,h):
    proof.update((json.dumps([id,slot,list(args),body,pfx,opts,h],separators=(',',':'),ensure_ascii=False)+'\n').encode())
def validate(split,tag,root=None,complete=True):
    src=source(split,tag)if root is None else root
    manifest=load('flow39b'+split+'-upload.json')
    meta=load(src/'runtime.json')
    assert meta['frozen']and not meta['training']and meta['tag']==tag and meta['split']==split
    assert meta['hashes']=={k:h for k,h in manifest['entries'].items()if not k.endswith('.jpg')}
    assert all(sha(Path(k).read_bytes())==h for k,h in meta['hashes'].items())
    style=load('selection.json')['chosen'][tag]if split=='test'else None
    assert style==meta['style']
    items=load(split+'.json')
    schedule=list(plan(tag,split,style));proof=hashlib.sha256()
    assert len(schedule)==expected(tag,split)==meta['per_video']
    if complete:assert meta['complete']and len(items)==meta['videos']
    n=prompts=0;check=[];counts=Counter();tt=Counter();pt=Counter();sizes=set();visual=set()
    for sample,rec in zip(items,read_records(split,tag,src),strict=True):
        assert rec['id']==sample['id'] and rec['other']==sample['other'] and rec['sheet']==sample['sheet']
        n+=1
        by={tuple(g['key']):g for g in rec['groups']}
        assert len(by)==len(rec['groups'])and {batch_key(key)for key in schedule}==set(by)
        for group,g in by.items():
            assert (g['visual_tokens']>0)==(material(sample,group[0])is not None)
            if g['visual_tokens']:visual.add(g['visual_tokens'])
            for c in g['checks']:
                assert c['cosine']>.98 and c['regret']<1.5
                check.append(c)
        for ix,(args,row)in enumerate(zip(schedule,rec['rows'],strict=True)):
            body,pfx,opts=build(sample,args);h=material(sample,args[0])
            assert (row['prompt'],row['prefix'],row['options'],row['media_sha'])==(body,pfx,opts,h)
            assert row['key']==list(args)and ix==row['slot']and len(row['scores'])==len(opts)
            digest(proof,rec['id'],ix,args,body,pfx,opts,h);prompts+=1
            a=row['generated'];hi=row['values']
            assert len(a)==len(hi)and 0<len(a)<=CAP and all(type(v)==int and v>=0 for v in a)
            assert all(math.isfinite(x)for x in hi+row['scores'])
            assert not set(a[:-1]).intersection(meta['stop_ids'])
            if row['stop']=='eos':assert a[-1]in meta['stop_ids']
            else:assert row['stop']=='cap'and len(a)==CAP and a[-1]not in meta['stop_ids']
            if opts:
                vocab=by[batch_key(args)]['vocab']
                for w,v in zip(opts,row['scores']):
                    assert v<=hi[0]and (v==hi[0]or vocab[w]!=a[0])
            assert 0<row['batch']<=meta['batch_limit']and row['tokens']>by[batch_key(args)]['prefix']
            assert len(row['input_sha'])==len(row['chat_sha'])==64
            counts[row['stop']]+=1;tt[args[0]]+=len(a);pt[args[0]]+=row['tokens'];sizes.add(row['batch'])
    assert len(visual)==1 and len(check)>0
    assert n==meta['videos']and prompts==meta['requests']
    if split=='test':assert proof.hexdigest()==load('preflight.json')['prompt_sha256'][tag]
    return dict(videos=n,requests=prompts,prompt_sha256=proof.hexdigest(),stops=counts,generated_tokens=tt,input_tokens=pt,
          batch_sizes=sorted(sizes),visual_tokens=sorted(visual),spot_checks=len(check),same_top=sum(c['top']==c['full_top']for c in check),
          lowest_cosine=min(c['cosine']for c in check),max_top_regret=max(c['regret']for c in check),verified=True)
def ingest(split):
    summaries={}
    for tag in ('qwen','smol'):
        origin=work/split/tag;dst=source(split,tag)
        meta=load(origin/'runtime.json');dst.mkdir(exist_ok=True,parents=True)
        for k in ['runtime.json',*meta['blocks']]:
            a=(origin/k).read_bytes()
            if (dst/k).is_file():assert (dst/k).read_bytes()==a
            else:(dst/k).write_bytes(a)
        summaries[tag]=validate(split,tag)
    Path(split+'.log').write_bytes((work/(split+'.log')).read_bytes())
    write(split+'_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),readers=summaries));print(summaries)
if __name__=='__main__':ingest(sys.argv[1])
