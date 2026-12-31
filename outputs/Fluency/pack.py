"""Seal and verify the private offline study archive with project-relative paths."""
from pathlib import Path
import io,sys,zipfile,json,re,hashlib
from panel import write,load,sha
base=Path(__file__).resolve().parent
root=base.parents[1]
manifest=base/'manifest.json'
archive=base.parent/'Fluency-study.zip'
def files():
    keep=['.csv','.gz','.jpg','.json','.log','.md','.py','.cjs','.js','.html','.css','.zip']
    for f in base.rglob('*'):
        if not f.is_file()or f==manifest or '__pycache__'in f.parts:continue
        assert f.resolve().is_relative_to(base) and f.suffix in keep and not f.name.startswith('.'),f
        if f.suffix=='.zip':assert 'raw'in f.parts and re.fullmatch('block[0-9]{2}[.]zip',f.name)
        if f.suffix=='.log':assert f.name in ('dev.log','test.log')
        yield f
    yield root/'research'/'fluency_check.py'
def seal():
    assert load(base/'verification.json')['verified']
    listing={f.relative_to(root).as_posix():sha(f.read_bytes()) for f in sorted(files(),key=lambda x:x.as_posix())}
    assert sum('/raw/'in f and f.endswith('.zip')for f in listing)==88
    assert sum('/cases/'in f for f in listing)==161
    assert sum(x.endswith('.jpg')for x in listing)==176
    if manifest.exists()and '--refresh'not in sys.argv:assert load(manifest)==listing
    else:write(manifest,listing)
    print('Sealed',len(listing),'files.')
def verify(path):
    entries=load(manifest);entries[manifest.relative_to(root).as_posix()]=sha(manifest.read_bytes())
    with zipfile.ZipFile(path)as z:
        assert len(z.namelist())==len(entries)and set(z.namelist())==set(entries)
        for k,h in entries.items():
            assert sha(z.read(k))==h and sha((root/k).read_bytes())==h,k
    print('Verified archive',len(entries),'entries',path.stat().st_size,'bytes',sha(path.read_bytes()))
def package():
    if archive.exists()and '--refresh'not in sys.argv:
        verify(archive);return
    tmp=archive.with_suffix('.partial')
    items=[*load(manifest),manifest.relative_to(root).as_posix()]
    with zipfile.ZipFile(tmp,'w')as z:
        for k in items:
            info=zipfile.ZipInfo(k,date_time=(2026,12,31,0,0,0));info.create_system=0
            method=zipfile.ZIP_STORED if k.endswith(('.jpg','.zip','.gz'))else zipfile.ZIP_DEFLATED
            z.writestr(info,(root/k).read_bytes(),method,compresslevel=5 if method==zipfile.ZIP_DEFLATED else None)
    verify(tmp);tmp.replace(archive)
if __name__=='__main__':
    if '--verify'in sys.argv:verify(archive)
    else:
        seal()
        if '--manifest'not in sys.argv:package()
