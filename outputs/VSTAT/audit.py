from common import *
for id in ['dice-0017','dice-0034','shell_game-0001']:
    c=json.loads(Path('tracks',id+'-dense.json').read_text())
    ix=c.get('frames',[100,146,150,200,216,234,300,320,350,372,400,500])
    cap=cv.VideoCapture('videos/'+id+'.mp4')
    fs=[]
    for i in range(max(ix)+1):
        cap.grab()
        if i in ix:
            f=cap.retrieve()[1]
            if id.startswith('dice'):
                x,y,w,h=json.loads(Path('measure',id+'.json').read_text())[i][:4]
                f=cv.resize(f,(320,320))[max(0,y-15):y+h+8,max(0,x-10):x+w+10]
                f=cv.resize(f,(120,120))
            else:
                f=cv.resize(f,(384,216))
                for j,(x,y) in enumerate(c['tracks'][i//2]):
                    cv.circle(f,(int(x),int(y)),6,[(0,230,0),(220,70,25),(0,0,255)][j],2)
            fs.append(f)
    cv.imwrite(str(D/(id+'-check.jpg')),sheet(fs,5 if id.startswith('dice') else 3))
    cap.release()
