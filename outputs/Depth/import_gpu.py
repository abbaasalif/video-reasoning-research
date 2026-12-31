"""Only import expected, complete run files."""
import json,sys,zipfile
from pathlib import Path
for name in sys.argv[1:]:
    with zipfile.ZipFile(name) as z:
        assert z.testzip()==None
        main='progress.jsonl' in z.namelist()
        if main:
            for p in ['hardware.json','progress.jsonl']:Path(p).write_bytes(z.read(p))
        for tag in 'qwen4 qwen35 qwen3 qwen25 muse smol'.split():
            f='runs/'+tag+'.jsonl'
            raw=z.read(f)
            rows=list(map(json.loads,raw.splitlines()))
            print(tag,len(rows))
            assert len(rows)==len({r['id'] for r in rows})==(720 if main else 120)
            dest=Path('runs' if main else 'stress',tag+'.jsonl')
            dest.parent.mkdir(exist_ok=True)
            if dest.exists():assert dest.read_bytes()==raw
            else:dest.write_bytes(raw)
