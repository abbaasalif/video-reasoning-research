"""Visual audit preview. Side-by-side video outputs are never shown to tested models."""
from world import *
import cv2 as cv,subprocess
labels=load('labels.json')
def txt(im,s,x,y,size=.8,color=(238,242,244),weight=1):
    cv.putText(im,s,(x,y),cv.FONT_HERSHEY_DUPLEX,size,color,weight,cv.LINE_AA)
def render():
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1584x708','-r','20','-i','-','-an','-c:v','libx264','-crf','16','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart','Races.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE)as proc:
        for j,pair in enumerate(['before2','after4','duration2']):
            keys=sorted([k for k,r in labels.items()if r['pair']==pair],key=lambda k:labels[k]['variant'])
            a,b=[labels[k]for k in keys]
            shift=round(1000*np.linalg.norm(np.array(a['start_y'])-b['start_y']))
            cap=[cv.VideoCapture('videos/'+k+'.mp4')for k in keys]
            for i in range(N):
                im=np.full((708,1584,3),(28,25,18),np.uint8)
                txt(im,f'0{j+1}   /   PAIRED RACES     +     HALF SPEED',24,35,.62,(173,205,92))
                txt(im,f"Only the {a['changed']} marble starts {shift} mm away from its original position.",25,81,1.0)
                txt(im,f'{i/FPS:.3f} s',1390,78,.93)
                for n,c in enumerate(cap):
                    x=16+n*784;im[105:585,x:x+768]=c.read()[1]
                    txt(im,['ORIGINAL','CHANGED'][n]+'   /   '+keys[n].upper(),x+9,623,.72,(173,205,92))
                txt(im,a['question'].splitlines()[1],25,673,.73)
                for _ in range(21 if i==0 else 1):proc.stdin.write(im.tobytes())
            for c in cap:c.release()
            for n,v in enumerate([a,b]):
                txt(im,'Answer    '+COLORS[v['expected']].upper(),n*784+415,625,.84,(255,255,255),2)
            for _ in range(44):proc.stdin.write(im.tobytes())
    assert proc.returncode==0
if __name__=='__main__':render()
