from pathlib import Path
import requests,sys,json,zipfile
root=Path('../../work/joint')
repo='lmms-lab/TempCompass'
s=requests.Session()
meta=s.get('https://huggingface.co/api/datasets/'+repo+'?blobs=true',timeout=24).json()
print(meta['sha'],[(x['rfilename'],x.get('size')) for x in meta['siblings']])
for part in ['multi-choice/test-00000-of-00001.parquet','tempcompass_videos.zip']:
 path=root/Path(part).name
 if path.exists():continue
 r=s.get('https://huggingface.co/datasets/'+repo+'/resolve/'+meta['sha']+'/'+part,stream=True,timeout=75)
 print(r.status_code)
 assert r.ok
 with path.with_suffix('.part').open('wb') as f:
    for b in r.iter_content(1048576):f.write(b)
 assert path.with_suffix('.part').stat().st_size==next(x['size'] for x in meta['siblings'] if x['rfilename']==part)
 path.with_suffix('.part').replace(path)
 print(path.stat().st_size)
Path('origin.json').write_text(json.dumps(meta,indent=2))
with zipfile.ZipFile(root/'tempcompass_videos.zip') as z:print(len(z.namelist()),z.namelist()[:12])
