from zipfile import ZipFile
import json,sys;from pathlib import Path
from collections import Counter
with ZipFile(sys.argv[1]) as z:
    assert not z.testzip()
    for name in z.namelist():
        if not name.startswith('runs/'):continue
        data=z.read(name)
        tasks=[json.loads(l) for l in data.splitlines(keepends=True) if l.endswith(b'\n')]
        tag=Path(name).stem
        assert tag in 'muse qwen4 qwen35 qwen3 qwen25 smol'.split()
        assert len(set((r['arm'],r['id']) for r in tasks))==len(tasks)
        direction=[dict(r,arm=r['arm'].removeprefix('fixed_')) for r in tasks if r['id'].startswith('D')];fixed=[r for r in tasks if 'allowed' in r and not r['id'].startswith('D')]
        other=[r for r in tasks if 'allowed' not in r]
        print(tag,len(tasks),Counter(r['output'] for r in fixed).most_common(6))
        if len(tasks)==1566:
            assert len(fixed)==1054 and len(other)==256
            for folder,arr in [('fixed',fixed),('control',other),('direction',direction)]:
                dest=Path(folder);dest.mkdir(exist_ok=True)
                (dest/(tag+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in arr),encoding='ascii')
    for f in ['gguf.log','run8.log']:
        if f in z.namelist():print(z.read(f)[-180:].decode(errors='replace'))



