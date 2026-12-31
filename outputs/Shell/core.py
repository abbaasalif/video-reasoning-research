from trial import *
import cv2 as cv,numpy as np
cv.setNumThreads(1)
src=Path('../VSTAT')
rows=[r for r in json.loads((src/'questions.json').read_text()) if r['source_task'].startswith('shell')]
real=lambda k:k.startswith('shell_game-')
dev=lambda k:int(k[-4:]) in ([2,3] if real(k) else [1,2])
panel={r['id'] for r in records(src/'requests.jsonl') if r['id'].startswith('shell') and r['arm']=='direct'}
keys=sorted([r['id'] for r in rows],key=lambda k:(not dev(k),k not in panel,k))
def read(k):
    cap=cv.VideoCapture(str(src/'videos'/(k+'.mp4')))
    while cap.grab():
        yield cap.retrieve()[1]
    cap.release()
def sheet(fs,c=4):
    return np.vstack([np.hstack(fs[i:i+c]) for i in range(0,len(fs),c)])
if __name__=='__main__':
    for k in keys[:4]:
        fs=[]
        for i,f in enumerate(read(k)):
            if i in [0,10,40,70,90,110,125,142,155,169,180,210]:
                fs.append(cv.resize(f,(384,216) if real(k) else (224,224)))
            if len(fs)==12:break
        cv.imwrite('../../work/shell/'+k+'.png',sheet(fs,3 if real(k) else 4))
