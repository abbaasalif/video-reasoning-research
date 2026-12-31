"""Verify Colab output against the frozen design before scoring. No performance summaries."""
import json,hashlib,sys,math,zipfile
from pathlib import Path
from questions import blocks,versions,prompt
def load(k):return json.loads(Path(k).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(backup=False):
    base=Path('../../work/axes')
    path=base/('checkpoint36.zip' if backup else 'axes36.zip')
    design=load('preflight.json')
    movies=load('inputs.json')
    for k,h in {**design['hashes'],**load('assets.json')}.items():
        assert sha(Path(k).read_bytes())==h,k
    chunks=[];token_stats={}
    with zipfile.ZipFile(path)as z:
        assert z.testzip()is None
        info=json.loads(z.read('runtime.json'))
        assert info['videos']<=160 and info['videos']*592==info['decisions']
        assert info['model']=='Qwen/Qwen3-VL-2B-Instruct' and info['revision']=='89644892e4d85e24eaac8bacfd4f463576704203'
        assert info['attention']=='sdpa' and info['dtype']=='torch.bfloat16'
        assert info['frozen']and not info['training']and not info['cache']and info['batch']==4
        assert info['choice_ids']==[[32],[33]]
        assert {k:design['hashes'][k]for k in ['reader.py','questions.py','inputs.json','protocol.md']}==info['hashes']
        if not backup:assert info['complete']and info['videos']==160 and info['decisions']==design['expected']
        assert len(z.namelist())==info['videos']+1
        for item in movies[:info['videos']]:
            key=item['id']
            record=json.loads(z.read('records/'+key+'.json'))
            assert record['hashes']==info['hashes'] and record['id']==key and record['sheet']==item['sheet']
            expected={(u,t,a,order,rev)for u,t,a in blocks()for order,rev in versions()}
            for r in record['predictions']:
                assert r['id']==key and r['sheet']==record['sheet']
                pos=tuple(r[k]for k in ('axis','task','arm','order','rev'))
                expected.remove(pos)
                assert r['prompt'].count(prompt(item['ends'],*pos))==1
                images=not r['arm'].startswith('text_')
                assert r['prompt'].count('<|image_pad|>')==(15 if images else 0)
                assert r['tokens']>(360 if images else 0)
                name='images'if images else'text'
                token_stats[name]=token_stats.get(name,0)+r['tokens']
                a,b=r['scores']
                assert math.isfinite(a)and math.isfinite(b)and r['answer']=='AB'[int(b>a)]
                if not backup:chunks.append((json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf8'))
            assert not expected
        previous=0
        if not backup and (base/'checkpoint36.zip').exists():
            with zipfile.ZipFile(base/'checkpoint36.zip')as copy:
                for k in copy.namelist():
                    if k=='runtime.json':continue
                    assert copy.read(k)==z.read(k),k
                    previous+=1
        if not backup:
            assert len(chunks)==design['expected']
            for p,b in [(Path('runtime.json'),z.read('runtime.json')),(Path('predictions.jsonl'),b''.join(chunks))]:
                if p.exists():assert p.read_bytes()==b
                else:p.write_bytes(b)
            rec=dict(archive=sha(path.read_bytes()),verified_videos=info['videos'],decisions=len(chunks),
                     identical_backup_records=previous,tokens=token_stats,sha256=sha(Path('predictions.jsonl').read_bytes()))
            Path('receipt.json').write_text(json.dumps(rec,indent=1))
    print('PASS',info['videos'],'videos',info['decisions'],'A/B score pairs. Complete',info['complete'],'seconds',info['elapsed_seconds'],'backup matched',previous)
if __name__=='__main__':verify('backup'in sys.argv)
