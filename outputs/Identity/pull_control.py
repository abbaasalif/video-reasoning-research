from policy import *
import zipfile
with zipfile.ZipFile('../../work/identity/visual.zip') as z:
    assert z.testzip() is None
    for t in tags[6:]:
        p=Path('control',t+'.jsonl')
        if p.as_posix() not in z.namelist():continue
        buf=z.read(p.as_posix())
        assert len(buf.splitlines())<=12
        if p.exists():assert buf.startswith(p.read_bytes())
        p.write_bytes(buf)
    print({t:len(records(Path('control',t+'.jsonl'))) for t in tags[6:]})
    Path('../../work/identity/visual.log').write_bytes(z.read('visual.log'))
