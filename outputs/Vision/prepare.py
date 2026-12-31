"""Sanitize the previous video tiles. Only source membership and relative time indices remain."""
from pathlib import Path
import json,zipfile,hashlib
root=Path('../../work/visual')
rows=[]
with zipfile.ZipFile('../../work/reader/train.zip') as old,zipfile.ZipFile(root/'train.zip','w',zipfile.ZIP_STORED) as z:
    for r in json.loads(old.read('ssl.json')):
        h=r['hashes'][0]
        name=h+'.jpg';b=old.read(name)
        assert hashlib.sha256(b).hexdigest()==h
        z.writestr(name,b)
        f=r['frames']
        assert len(set(f))==6
        when={'near':f[2],'direction':2*f[2]-f[1],'gap':(f[1]+f[2])/2}[r['kind']]
        distances=[abs(x-when) for x in f[3:]]
        assert distances.count(min(distances))==1
        rows.append(dict(hash=h,source=r['source'],frames=f,task=r['kind'],split=r['split']))
    Path('ssl.json').write_text(json.dumps(rows))
    z.write('ssl.json')
assert len({r['hash']for r in rows})==len(rows)==1159
assert not {r['source']for r in rows}&{v['source']for v in json.loads(Path('labels.json').read_bytes()).values()}
print('Verified',len(rows),'exercises')
