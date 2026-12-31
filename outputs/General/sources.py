"""Trace the exact evaluation media and independent calibration inputs."""
from score import *
import shutil
def main():
    dev=load('development.json')
    d=Path('development');d.mkdir(exist_ok=True)
    devmeta=d/'sources.json'
    if not devmeta.exists():
        source=load('../VSTAT/questions.json')
        info={}
        for i,k in enumerate(dev['clips']):
            rec=next(r for r in source if r['id']==k)
            shutil.copyfile(Path('../VSTAT/videos',k+'.mp4'),d/(k+'.mp4'))
            info['dev'+str(i)]=dict(source=rec['video_path'],name=k)
        devmeta.write_text(json.dumps(info,indent=2))
    rows=[]
    for k,r in {**load(devmeta),**labels}.items():
        test=k in labels
        path=Path('videos',k+'.mp4') if test else d/(r['name']+'.mp4')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if k in case:assert digest==case[k]['sha']
        rows.append(dict(id=k,use='evaluation' if test else 'sampling and guidance' if k in case else 'sampling',file=path.as_posix(),source='https://huggingface.co/datasets/nyu-visionx/vstat/resolve/main/'+r['source'],sha256=digest,credit='VSTAT / Sihyun Yu et al.',license='https://creativecommons.org/licenses/by/4.0/',changes='Renamed. Derived sheets sample pixels, crop, transform and label frames.'))
    assert len(set(r['sha256'] for r in rows))==28
    dump('sources',rows)
if __name__=='__main__':main()
