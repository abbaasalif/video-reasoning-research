"""Package the exact open-weight inputs. Excludes targets and previous model outputs."""
import json,zipfile,sys
from pathlib import Path
def build(cache,filename):
    with zipfile.ZipFile(filename,'w',8) as z:
        for f in ['trial.py','open_vl.py']:z.write(f,f)
        tasks=cache/'tasks.jsonl'
        items=[json.loads(line) for line in tasks.read_text().splitlines()]
        assert len(items)==50 and all(set(t)=={'id','question','options'} for t in items)
        z.write(tasks,'cache/tasks.jsonl')
        for t in items:
            for a in ('raw','local'):
                for j in range(8):
                    f=cache/'s256'/t['id']/f'{a}{j}.jpg'
                    z.write(f,'cache/'+f.relative_to(cache).as_posix())
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
