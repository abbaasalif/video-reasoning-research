from pathlib import Path
import requests,hashlib,zipfile,json
root=Path('../../work/tracks')
file=root/'DAVIS.zip'
url='https://data.vision.ee.ethz.ch/csergi/share/davis/DAVIS-2017-trainval-480p.zip'
if not file.exists():
 with requests.get(url,stream=True,timeout=100)as r:
    print(r.status_code,r.headers.get('Content-Length'));r.raise_for_status()
    with (root/'archive.part').open('wb')as f:
        for i,b in enumerate(r.iter_content(1048576)):
            f.write(b)
            if i%100==0:print(i)
 with zipfile.ZipFile(root/'archive.part')as z:print(len(z.namelist()),z.namelist()[:3])
 (root/'archive.part').replace(file)
with zipfile.ZipFile(file)as z:print(len(z.namelist()),z.namelist()[:4])
