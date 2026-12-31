"""Run frozen tracking outside the model panel. No model inference or task labels."""
import track,sys
from pathlib import Path
import cv2 as cv
folder=Path('extra');folder.mkdir(exist_ok=True)
def dest(*parts):
    return Path('extra',*parts[1:]) if parts[0]=='tracks' else Path(*parts)
track.Path=dest
track.save=lambda *a,**kw:None
todo=sorted(p for p in Path('../VSTAT/videos').glob('shell_game*.mp4') if p.stem not in track.cases)
assert len(todo)==46
for p in todo[int(sys.argv[1])::2]:
    v=cv.VideoCapture(str(p));n=int(v.get(cv.CAP_PROP_FRAME_COUNT));v.release()
    track.cases[p.stem]=dict(info=dict(frames=n))
    try:track.run(p.stem)
    except Exception as e:print('FAILED',p,type(e).__name__,str(e)[:140],flush=True)
