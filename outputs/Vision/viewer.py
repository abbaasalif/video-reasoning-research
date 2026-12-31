"""An offline, searchable visual audit of the exact model inputs."""
import json,csv
from pathlib import Path
def load(f):return json.loads(Path(f).read_bytes())
def lines(f):return [json.loads(x)for x in Path(f).read_bytes().splitlines()]
def csvrows(f):return list(csv.DictReader(open(f+'.csv',encoding='utf8')))
records=csvrows('items')
routes={c:{a:r['hashes'] for a,r in load('records/'+c+'.json')['routes'].items() if a in ['uniform','simulation','adapter']} for c in load('labels.json')}
times={r['id']:{k:r[k]for k in ['original','tuned','prompt']}for r in lines('timelines.jsonl')}
stats=csvrows('comparisons')[:3]
behaviors={r['id']:r for r in csvrows('behavior')}
for r in records:
    r['diagnostics']=behaviors.get(r['id'])
    r['images']=routes[r['id'][:-1]]
    r['timeline']=times.get(r['id'])
source=Path('viewer.tpl').read_text(encoding='utf8')
data=json.dumps(dict(rows=records,stats=stats)).replace('<','\\u003c')
Path('Study.html').write_text(source.replace('DATA_HERE',data),encoding='utf8')
for d in routes.values():
    for images in d.values():
        assert all(Path('cache',h+'.jpg').exists()for h in images)
print(len(records),'questions verified')
