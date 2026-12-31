from tracker import *
from pathlib import Path
ks=[k for k in keys if not real(k)]
while ks:
    for k in ks.copy():
        p=Path('paths',k+'.json')
        if p.is_file():ks.remove(k);continue
        if not Path('measure',k+'.json').exists():continue
        r=run(k)
        p.write_text(json.dumps(r))
        print(k,'done',flush=True)
        ks.remove(k)
    if ks:time.sleep(7)
