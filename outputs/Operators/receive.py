"""Reconcile independent Colab chunks, every prompt and legal choice. No scoring by reference."""
import json,math,zipfile,sys,hashlib,os
from pathlib import Path
from panel import work,sha,load,write
from questions import schedule,prompt,given_frames,prefix as continuation
def check(meta):
    m=load('ops38-upload.json')
    assert meta['hashes']=={k:h for k,h in m['entries'].items()if not k.endswith('.jpg')}
    for k,h in meta['hashes'].items():assert sha(Path(k).read_bytes())==h
    assert meta['model']=='Qwen/Qwen3-VL-2B-Instruct' and meta['revision']=='89644892e4d85e24eaac8bacfd4f463576704203'
    assert meta['dtype']=='torch.bfloat16'and meta['attention']=='sdpa'and meta['batch']==8
    assert meta['frozen']and not meta['training']and not meta['cache']and meta['decisions']==meta['videos']*720
    vocab=meta['vocab']
    assert set(vocab)==set(load('preflight.json')['answer_tokens'])and len(set(vocab.values()))==len(vocab)
    assert any(x in meta['gpu'].lower()for x in ('l4','a100','h100','rtx pro 6000'))
def import_records(partial=False):
    source='backup.json'if partial else'runtime.json'
    meta=load(work/source);check(meta)
    if not partial:assert meta['complete']and meta['videos']==256
    jobs=load('inputs.json');seen=0;total=0;chars=0;part=work/'stream.jsonl';design=list(schedule())
    checks=[];times=[];extra=0;counts=set()
    with part.open('wb')as f:
        for i,(k,info)in enumerate(meta['blocks'].items()):
            assert k==f'block{i+1:02d}.zip'
            assert sha((work/k).read_bytes())==info['sha256']
            with zipfile.ZipFile(work/k)as z:
                assert z.testzip()is None and len(z.namelist())<=16
                for path in z.namelist():
                    obj=json.loads(z.read(path));job=jobs[seen];seen+=1
                    assert path=='records/'+job['id']+'.json'and obj['id']==job['id']and obj['sheet']==job['sheet']
                    assert obj['hashes']==meta['hashes']
                    checks.append(sha(z.read(path)))
                    for rank,(args,d) in enumerate(zip(design,obj['decisions'],strict=True)):
                        w,tok=prompt(job,*args)
                        assert d['key']==list(args)and d['slot']==rank and tok==d['options']
                        full=d['prompt']
                        count=15 if given_frames(args[1])else 0
                        assert full.count('<|image_pad|>')==count and full.count(w)==1
                        prefix,suffix=full.split(w)
                        expected=continuation(args[-1])
                        if expected:
                            assert suffix.endswith(expected)
                            suffix=suffix[:-len(expected)]
                        assert prefix.endswith(('user\n','<|vision_end|>')) and suffix.startswith('<|im_end|>')
                        counts.add((count,prefix,suffix))
                        assert d['tokens']>count*24
                        logits=d['logits'];assert len(logits)==len(tok)and all(map(math.isfinite,logits))
                        assert math.isfinite(d['top_logit']) and d['top_logit']>=max(logits)
                        assert d['choice']==tok[logits.index(max(logits))]
                        assert isinstance(d['top_id'],int)and isinstance(d['top_text'],str)
                        if d['top_id'] in meta['vocab'].values():
                            assert meta['vocab'][d['top_text']]==d['top_id']
                            if d['top_text']in tok:assert logits[tok.index(d['top_text'])]==d['top_logit']
                        out=(json.dumps(dict(id=job['id'],sheet=job['sheet'],**d),ensure_ascii=False,separators=(',',':'))+'\n').encode()
                        f.write(out);chars+=len(out);total+=1
                assert seen==info['last']
    assert seen==meta['videos'] and total==meta['decisions']and len(counts)==2
    print('Verified',seen,'recordings',total,'decisions',chars,'bytes',flush=True)
    if partial:return
    raw=Path('predictions.jsonl')
    if raw.is_file():assert sha(raw.read_bytes())==sha(part.read_bytes())
    else:part.replace(raw)
    Path('runtime.json').write_bytes((work/source).read_bytes())
    lines=(work/'run.log').read_text(encoding='utf-8').splitlines()
    clean=[s for s in lines if s.startswith(('Device ','Answer vocabulary ','Frozen ','CHECKPOINT ','Scored ','FINISHED '))]
    assert clean[-1]=='FINISHED E38'and not any('http'in line for line in clean)
    Path('run.log').write_bytes(('\n'.join(clean)+'\n').encode())
    write('receipt.json',dict(verified_videos=seen,decisions=total,bytes=chars,sha256=sha(raw.read_bytes()),
         source_sha256=checks,wrapper=[dict(images=n,prefix=a,suffix=b)for n,a,b in sorted(counts)]))
if __name__=='__main__':import_records('--partial'in sys.argv)
