"""Make a narrowly scoped frozen-inference package. Raw annotations and keys stay local."""
import hashlib,json,zipfile
from pathlib import Path
def load(k):return json.loads(Path(k).read_bytes())
def h(b):return hashlib.sha256(b).hexdigest()
def package():
    base=Path('../../work/motion')
    meta=load('../Tracks/hardware.json')
    check=load('preflight.json')
    assert check['passed']
    for name,sha in check['hashes'].items():assert h(Path(name).read_bytes())==sha
    entries={}
    def add(name,src=None):
        b=Path(src or name).read_bytes()
        assert name not in entries
        entries[name]=b
        return h(b)
    for name in ['tracks.py','tracks.safetensors','hardware.json']:
        sha=add(name,'../Tracks/'+name)
        if name in meta['hashes']:assert sha==meta['hashes'][name]
    for name in ['reader.py','guided.py','prompts.py','movies.json','diagnostic.json','protocol.md']:add(name)
    for r in load('movies.json'):
        assert set(r)=={'id','h','anchor','axes'}
        assert add(r['h']+'.jpg','images/'+r['id']+'.jpg')==r['h']
    archive=base/'exam.zip'
    with zipfile.ZipFile(archive,'w',8)as z:
        for k,b in entries.items():z.writestr(k,b)
    with zipfile.ZipFile(archive)as z:assert z.testzip()is None
    manifest=dict(entries={k:h(v)for k,v in entries.items()},archive=h(archive.read_bytes()),parts={})
    with archive.open('rb')as f:
        while block:=f.read(8*1024**2):
            name='e35-%02d.bin'%len(manifest['parts'])
            manifest['parts'][name]=h(block);(base/name).write_bytes(block)
    Path('upload.json').write_text(json.dumps(manifest,indent=1))
    print('Packed',len(entries),'files,',archive.stat().st_size,'bytes,',len(manifest['parts']),'parts')
if __name__=='__main__':package()
