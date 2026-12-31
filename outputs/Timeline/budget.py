"""Small budget sensitivity analysis, one prespecified question per base schedule."""
from score import *
from zipfile import ZipFile
def prepare():
    jobs=data('requests')
    r=random.Random(861)
    probes=[]
    for j in range(32):
        k='S%02d%s'%(j+1,r.choice(['F','R']))
        q=k+'-'+kinds[(j+j//4)%4]
        task,=[x for x in jobs if x['arm']=='ordered' and x['id']==q]
        probes.append(task)
    assert all(not x['hashes'] for x in probes)
    with ZipFile('../Timeline-budget.zip','w',8) as z:
        for name in ['prepare_gguf','trial']:z.write(name+'.py')
        z.writestr('requests.jsonl',''.join(json.dumps(r)+'\n' for r in probes))
        for name,old,new in [('gguf.py',"else 16,seed","else 1024,seed"),('open_vl.py',"else 16\n","else 1024\n")]:
            s=Path(name).read_text(encoding='utf-8-sig');assert s.count(old)==1
            z.writestr(name,s.replace(old,new))
    Path('probes.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in probes))
def relaxed(x):
    if x['stop']!='stop':return parse(x['output'])
    text=x['output'].strip().rstrip(chr(9989)).strip()
    ans=parse(text)
    if ans=='?' and x['stop']=='stop' and text:ans=parse(text.splitlines()[0])
    return ans
def score():
    labels={r['id']:r for r in data('labels')}
    tasks={x['id']:x for x in data('probes')}
    rows=[]
    for tag in ('qwen3','qwen4'):
        base={x['id']:x for x in data('runs/'+tag) if x['arm']=='ordered'}
        fixed={x['id']:x for x in data('fixed/'+tag) if x['arm']=='fixed_ordered'}
        long=data('budget/'+tag)
        assert {x['id'] for x in long}==tasks.keys() and len(long)==32
        for x in long:
            i=x['id']
            assert x['prompt']==tasks[i]['prompt']==base[i]['prompt']==fixed[i]['prompt'] and x['cap']==1024
            y=labels[i]
            rows.append(dict(tag=tag,id=i,kind=y['kind'],target=y['target'],first=parse(base[i]['output']),fixed=parse(fixed[i]['output']),long=parse(x['output']),relaxed=relaxed(x),tokens=x['output_tokens'],stop=x['stop']))
    table('budget_answers',rows)
    for t,v in groups(rows,'tag').items():
        print(t,{a:(counts(v,a),sum(x[a]=='?' for x in v)) for a in ('first','fixed','long','relaxed')},Counter(x['stop'] for x in v))
if __name__=='__main__':
    if len(sys.argv)==1:prepare()
    else:score()


