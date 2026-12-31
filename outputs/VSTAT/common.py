from trial import *
import cv2 as cv,numpy as np
cv.setNumThreads(1)
rows=json.loads(Path('questions.json').read_text())
D=Path('../../work/vstat')
def frames(id,native=False):
    cap=cv.VideoCapture('videos/'+id+'.mp4')
    while 1:
        ok,f=cap.read()
        if not ok:break
        yield f if native else cv.resize(f,(320,320),interpolation=cv.INTER_AREA)
    cap.release()
def sheet(fs,c=5):
    return np.vstack([np.hstack(fs[i:i+c]) for i in range(0,len(fs),c)])
if __name__=='__main__':
    for r in rows:
        id=r['id']
        if int(id[-4:])>int(sys.argv[1]):continue
        fs=list(frames(id))
        if not fs:continue
        print(id,len(fs),next(frames(id,True)).shape,r['question'].split('\n')[0][:100])
        cv.imwrite(str(D/(id+'.jpg')),sheet([cv.resize(fs[i],(200,200)) for i in np.linspace(0,len(fs)-1,20).astype(int)]))
