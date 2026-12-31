"""Separate curator, never imported by the learner."""
from trial import *
import csv,itertools
path=Path('../../work/vstat/vstat_qa_clean.json')
source=json.loads(path.read_text(encoding='utf-8'))['data']
selected=['book','packing_order','make_coffee','hockey','block_counting','tighten_untighten']
old={}
for name in ['General','Identity','VSTAT','Compare','Transfer','Workbench']:
    manifest=Path('..',name,'sources.csv')
    for r in csv.DictReader(manifest.open(encoding='utf-8-sig')):
        old[r['sha256']]=r.get('source',r.get('url')).split('/')[-2]
assert not set(old.values()).intersection(selected)
def key(v):return hashlib.sha256(('temporal-481082 '+str(v)).encode()).hexdigest()
pool=[]
for f in selected:
    subset=sorted([r for v in source.values()for r in v if r['video_path'].split('/')[-2]==f],key=lambda r:key(r['video_path']+r['question']))
    numeric=all(type(r['answer'])is int for r in subset)
    if numeric:
        picks=next(t for t in itertools.combinations(subset,4) if len({r['video_path']for r in t})==len({r['answer']for r in t})==4)
        choices=sorted(str(r['answer'])for r in picks)
    else:
        picks=next(t for t in itertools.product(*[[r for r in subset if r['answer']==a] for a in 'ABCD'])if len({r['video_path']for r in t})==4)
    for j,r in enumerate(picks):
        q=r['question'];correct='ABCD'[j]
        if numeric:
            opts=sorted(choices,key=lambda s:key(r['video_path']+s))
            opts.remove(str(r['answer']));opts.insert(j,str(r['answer']))
            q+='\n\n'+'\n'.join('('+letter+') '+s for letter,s in zip('ABCD',opts))
        else:
            opts=r['choices'];assert len(opts)==4 and r['answer_index']==j
        assert r['video_path'].startswith(('videos/self_recorded/','videos/synthetic/'))
        pool.append(dict(family=f,source=r['video_path'],question=q,choices=opts,answer=correct,original=r['answer'],numeric=numeric))
pool.sort(key=lambda r:key('id'+r['source']))
cases={'u%02d'%j:v for j,v in enumerate(pool)}
assert len({x['source']for x in pool})==len(pool)==24
for name,data in [('labels',cases),('questions',{k:v['question']for k,v in cases.items()}),('boundary',dict(utc=utc(),previous=old,excluded=sorted(set(old.values())),held_out=selected,metadata=hashlib.sha256(path.read_bytes()).hexdigest(),selection=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))]:
    Path(name+'.json').write_text(json.dumps(data,indent=1))
print('Unique new sources',len(cases),'previous',len(old),'numeric',sum(v['numeric'] for v in pool))

