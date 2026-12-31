"""Package the E36 JPEGs, endpoint values and frozen inference code, with no gold letters."""
import json,hashlib,zipfile
from pathlib import Path
work=Path('../../work/axes')
def read(k):return json.loads(Path(k).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def make():
    check=read('preflight.json')
    assert check['passed'] and check['expected']==94720
    for name,h in check['hashes'].items():assert sha(Path(name).read_bytes())==h,name
    for name,h in read('assets.json').items():assert sha(Path(name).read_bytes())==h
    names=['questions.py','reader.py','inputs.json','protocol.md']
    prepared={k:Path(k).read_bytes()for k in names}
    for m in read('inputs.json'):
        assert set(m)=={'id','ends','sheet'}
        b=Path('sheets/'+m['id']+'.jpg').read_bytes()
        assert sha(b)==m['sheet']
        prepared[m['sheet']+'.jpg']=b
    assert len(prepared)==164
    archive=work/'trial36.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
        for name,b in prepared.items():z.writestr(name,b)
    with zipfile.ZipFile(archive)as z:assert z.testzip()is None
    manifest=dict(entries={k:sha(b)for k,b in prepared.items()},archive=sha(archive.read_bytes()),parts={})
    with archive.open('rb')as f:
        while block:=f.read(8*1024**2):
            name='axes36-%02d.bin'%len(manifest['parts'])
            manifest['parts'][name]=sha(block);(work/name).write_bytes(block)
    Path('axes36-upload.json').write_text(json.dumps(manifest,indent=1))
    print('Verified',len(prepared),'files,',archive.stat().st_size,'bytes,',len(manifest['parts']),'parts')
if __name__=='__main__':make()
