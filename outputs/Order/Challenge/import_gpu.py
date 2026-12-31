"""Import complete Colab JSONL logs without overwriting dissimilar prior runs."""
import zipfile,sys
from protocol import *
def ingest(archive):
    with zipfile.ZipFile(archive) as z:
        assert not z.testzip()
        h=json.loads(z.read('hardware.json'))
        assert any(k in h['device'].upper() for k in ['A100','H100','L4','RTX PRO 6000'])
        for tag in TAGS[6:]:
            p=Path('final',tag+'.jsonl');name=p.as_posix()
            if name not in z.namelist():print(tag,'unavailable');continue
            raw=z.read(name)
            items=[json.loads(line) for line in raw.splitlines()]
            want=set(jobs(tag))
            if len(items)!=len(want):
                print(tag,'partial',len(items),'missing arms',set(a for _,a in want-{(x['id'],x['arm']) for x in items}));continue
            assert {(x['id'],x['arm']) for x in items}==want
            for r in items:
                assert r['hash']==digest(media(r['id'],r['arm']))
                assert all(c['device']==h['device'] and c['input_tokens']>0 for c in r['calls'])
                assert r['calls'][0]['prompt']==prompt(r['id'],r['arm'])
            assert not p.exists() or p.read_bytes()==raw
            p.parent.mkdir(exist_ok=True);p.write_bytes(raw)
            print(tag,h['device'],len(items),'verified')
        Path('hardware.json').write_bytes(z.read('hardware.json'))
if __name__=='__main__':ingest(sys.argv[1])
