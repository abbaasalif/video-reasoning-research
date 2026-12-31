"""E39. Assemble only the selected split. Test delivery requires the preflight lock."""
from panel import sha,load,write,work,Path
import sys,zipfile
def ship(split):
    assert split in ('dev','test')
    files=['questions.py','legacy.py','engine.py','reader.py',split+'.json','protocol.md']
    if split=='test':
        lock=load('preflight.json')
        assert lock['passed'] and lock['test_generations']==102400
        for name,h in lock['hashes'].items():assert sha(Path(name).read_bytes())==h,name
        files+=['selection.json','preflight.json']
    data={k:Path(k).read_bytes()for k in files}
    rows=load(split+'.json')
    assert len(rows)==(16 if split=='dev'else 160)
    for r in rows:
        assert r['id'][0]==('D'if split=='dev'else'F')
        b=Path('../sheets/'+r['id']+'.jpg').read_bytes();assert sha(b)==r['sheet']
        data[r['sheet']+'.jpg']=b
    assert len(data)==len(files)+len(rows)
    folder='flow39b'+split
    path=work/(folder+'.zip')
    with zipfile.ZipFile(path,'w')as z:
        for k,b in data.items():
            info=zipfile.ZipInfo(k,date_time=(2026,12,30,0,0,0));info.create_system=0
            z.writestr(info,b,zipfile.ZIP_DEFLATED,compresslevel=4)
    with zipfile.ZipFile(path)as z:assert z.testzip()is None
    meta=dict(split=split,entries={k:sha(v)for k,v in data.items()},archive=sha(path.read_bytes()),parts={})
    with path.open('rb')as f:
        while b:=f.read(6*1024**2):
            name=folder+'-%02d.bin'%len(meta['parts']);(work/name).write_bytes(b);meta['parts'][name]=sha(b)
    write(folder+'-upload.json',meta)
    print(split,'entries',len(data),'bytes',path.stat().st_size,'chunks',len(meta['parts']))
if __name__=='__main__':ship(sys.argv[1])
