from pathlib import Path
import zipfile
with zipfile.ZipFile('../VSTAT-study.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    for f in Path('.').rglob('*'):
        if f.is_file() and f.suffix in ('.js','.py','.md','.jsonl','.json','.csv','.jpg','.mp4','.html') and f.name!='inspect_features.py':
            z.write(f,'VSTAT/'+f.as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ('.jpg','.mp4') else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile('../VSTAT-study.zip') as z:
    assert z.testzip() is None
    print(len(z.namelist()),Path('../VSTAT-study.zip').stat().st_size)
