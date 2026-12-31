"""Secondary experiment. Control for response format by restricting all open checkpoints to single A-D (A-E on real tasks)."""
from trial import *
from zipfile import ZipFile
jobs=records(Path('lookup.jsonl'))
for task in records(Path('requests.jsonl'))+records(Path('lookup.jsonl'))+records(Path('direction_requests.jsonl')):
    jobs.append(dict(task,arm='fixed_'+task['arm'],allowed='ABCDE' if task['id'].startswith('P') else 'ABCD'))
def patch(path,*pairs):
    s=Path(path).read_text(encoding='utf-8-sig')
    for a,b in pairs:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    compile(s,path,'exec')
    return s
a=patch('gguf.py',("            res=http.post",'''            if 'allowed' in r:
                body.update(grammar='root ::= ['+r['allowed']+']',max_tokens=1)
            res=http.post'''))
b=patch('open_vl.py',("        ids=model.generate(**b,do_sample=False,max_new_tokens=cap)",'''        kwargs={}
        if 'allowed' in group[0]:
            def token(c):
                v=proc.tokenizer.encode(c,add_special_tokens=False)
                assert len(v)==1 and proc.tokenizer.decode(v).strip()==c
                return v[0]
            choices=[[token(ch) for ch in r['allowed']] for r in group]
            kwargs['prefix_allowed_tokens_fn']=lambda idx,ids: choices[idx]
            cap=meta['cap']=1
        ids=model.generate(**b,do_sample=False,max_new_tokens=cap,**kwargs)'''),("stop='limit' if length","stop='fixed' if cap==1 else 'limit' if length"))
with ZipFile('../Timeline-control.zip','w',8) as z:
    z.writestr('requests.jsonl',''.join(json.dumps(r)+'\n' for r in jobs))
    z.writestr('gguf.py',a);z.writestr('open_vl.py',b)
    for name in ['prepare_gguf','trial','run8']:z.write(name+'.py')
print(len(jobs),'per checkpoint')

