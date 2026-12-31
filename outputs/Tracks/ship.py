import hashlib,sys,json,zipfile
from pathlib import Path
stage=sys.argv[1]
base=Path('../../work/tracks')
parts=[]
with zipfile.ZipFile(base/(stage+'.zip')) as z:
    assert z.testzip() is None
    assert ('learn.json' if stage=='learn' else 'movies.json') in z.namelist()
hashes={'tracks.py':hashlib.sha256(Path('tracks.py').read_bytes()).hexdigest()}
with (base/(stage+'.zip')).open('rb') as f:
    while data:=f.read(8*1024*1024):
        k=stage+'-'+str(len(parts))+'.bin'
        parts.append(k)
        hashes[k]=hashlib.sha256(data).hexdigest()
        (base/k).write_bytes(data)
(base/'upload.json').write_text(json.dumps(dict(stage=stage,parts=parts,hashes=hashes)))
print(parts)
