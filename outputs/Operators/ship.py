"""Only the 256 input sheets, log and inference files are shipped to the user's Colab."""
from pathlib import Path
from panel import work,sha,load,write
import zipfile
def ship():
    lock=load('preflight.json')
    assert lock['passed'] and lock['expected']==184320
    for name,h in lock['hashes'].items():assert sha(Path(name).read_bytes())==h,name
    content={k:Path(k).read_bytes()for k in ('questions.py','reader.py','inputs.json','protocol.md','preflight.json')}
    for r in load('inputs.json'):
        b=Path('sheets/'+r['id']+'.jpg').read_bytes()
        assert sha(b)==r['sheet']
        content[r['sheet']+'.jpg']=b
    assert len(content)==261
    path=work/'ops38.zip'
    with zipfile.ZipFile(path,'w')as z:
        for k,b in content.items():
            info=zipfile.ZipInfo(k,date_time=(2026,12,30,0,0,0));info.create_system=0
            z.writestr(info,b,zipfile.ZIP_DEFLATED,compresslevel=4)
    with zipfile.ZipFile(path)as z:assert z.testzip()is None
    meta=dict(entries={k:sha(v)for k,v in content.items()},archive=sha(path.read_bytes()),parts={})
    with path.open('rb')as f:
        while b:=f.read(7*1024**2):
            name='ops38-%02d.bin'%len(meta['parts']);(work/name).write_bytes(b);meta['parts'][name]=sha(b)
    write('ops38-upload.json',meta);print('Inputs',len(content),'bytes',path.stat().st_size,'chunks',len(meta['parts']))
if __name__=='__main__':ship()
