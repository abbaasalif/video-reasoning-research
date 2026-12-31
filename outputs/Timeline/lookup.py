"""Matched positive control. No temporal operator required. Programmatically point to the correct frame."""
from trial import *
from zipfile import ZipFile
from hosted import execute
def prepare():
    labels={r['id']:r for r in records(Path('labels.jsonl'))}
    out=[]
    for r in records(Path('requests.jsonl')):
        x=labels[r['id']]
        if r['arm']!='ordered' or x['source']!='controlled':continue
        text=r['prompt'].replace(x['question'],f"Which color made the crossing at time {x['time']:02d}?")
        assert text!=r['prompt'] and not r['hashes']
        out.append(dict(r,arm='lookup',prompt=text))
    assert len(out)==256
    Path('lookup.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in out),encoding='ascii')
    with ZipFile('../Timeline-control.zip','w') as z:
        z.write('lookup.jsonl','requests.jsonl')
        for name in ['open_vl','gguf','prepare_gguf','trial','run8']:z.write(name+'.py')
if __name__=='__main__':
    if len(sys.argv)==1:prepare()
    else:
        tag=sys.argv[1];p=Path('control',tag+'.jsonl')
        done={r['id'] for r in records(p)}
        execute(tag,p,[(r,[]) for r in records(Path('lookup.jsonl')) if r['id'] not in done])
