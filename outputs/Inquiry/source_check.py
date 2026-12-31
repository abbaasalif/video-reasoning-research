from pathlib import Path
import requests,zipfile,json
base='https://storage.googleapis.com/dm-perception-test/'
work=Path('../../work/chronicle')
video=base+'zip_data/valid_videos.zip'
if __name__=='__main__':
    for name in ['zip_data/mc_question_valid_annotations.zip','misc/cut_frame_mapping_valid.json']:
        p=work/Path(name).name
        if not p.exists():
            r=requests.get(base+name,timeout=70);r.raise_for_status();p.write_bytes(r.content)
        if name.endswith('.zip'):
            z=zipfile.ZipFile(p);print(z.namelist()[:3])
            for k in z.namelist():
                if k.endswith('.json'):
                    d=json.loads(z.read(k));print(len(d),str(next(iter(d.values())))[:580]);(work/'mc.json').write_bytes(z.read(k))
        else:print(str(json.loads(p.read_bytes()))[:140])
    with requests.get(video,headers={'Range':'bytes=-128'},stream=True,timeout=30)as r:
        print(r.status_code,r.headers.get('Content-Range'),r.headers.get('Content-Length'))

