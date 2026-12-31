import tempfile,subprocess
from trial import *
from memory import Timeline,probes,compile_requests
from compare import decide
import cv2,numpy as np
def main():
    t=Timeline([dict(slot=i,observation=str(i),seconds=i/2) for i in range(1,17)])
    assert [x['slot'] for x in t.before(4)]==[1,2,3]
    assert [x['slot'] for x in t.after(14)]==[15,16]
    assert t.render(True).splitlines()[0]=='01 (0.5s) 16'
    from harness import boundary
    assert [e['slot'] for e in t.after(boundary('the start of the video'))]==[1,2,3,4]
    assert [e['slot'] for e in t.before(boundary('end of this clip'))]==[13,14,15,16]
    assert boundary('he turns near the end of the clip') is None
    assert not t.before(1) and not t.after(16)
    assert decide(dict(A=7,B=4,pivot=5),'before')=='B'
    assert decide(dict(A=7,B=4,pivot=5),'after')=='A'
    for v in [None,5,1]:
        assert decide(dict(A=v,B=4,pivot=5),'after') is None
    probeset=list(probes())
    for x,y in zip(probeset[::2],probeset[1::2]):
        assert x['question'].replace('BEFORE','AFTER')==y['question']
        assert x['options']==y['options'] and x['phrases']==y['phrases']
    path=Path('requests.jsonl')
    saved=path.read_bytes()
    with tempfile.TemporaryDirectory(dir='.') as td:
        td=Path(td).resolve()
        p=td/'test.mp4'
        out=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'mp4v'),12,(160,96))
        assert out.isOpened()
        for i in range(96):out.write(np.full((96,160,3),30+i*2,np.uint8))
        out.release()
        subprocess.run([sys.executable,'harness.py',str(p),'--out',str(td/'demo')],check=True)
        img=cv2.imread(str(td/'demo'/'local.jpg'))
        assert img.shape==(576,896,3)
        assert np.diff([img[80+144*(i//4),112+224*(i%4)].mean() for i in range(16)]).min()>0
        for f in ('memory.jsonl','probes.tsv','tasks.jsonl','writer/matches.jsonl'):
            (td/f).parent.mkdir(exist_ok=True);(td/f).write_bytes(Path(f).read_bytes())
        cwd=Path.cwd()
        try:
            os.chdir(td)
            compile_requests()
            assert saved.splitlines()==path.read_bytes().splitlines()
        finally:os.chdir(cwd)
    print('PASS chronology, comparison, answer-flip prompts, local MP4 and label-free rebuild')
if __name__=='__main__':main()
