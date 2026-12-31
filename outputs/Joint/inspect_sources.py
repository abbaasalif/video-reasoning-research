from frames import *
rows=load('test.json')
for g in range(0,len(rows),51):
    page=np.zeros((9*105,6*166,3),dtype=np.uint8)
    for j,r in enumerate(rows[g:g+51]):
        im=cv.imread('images/'+r['video']+'.jpg')
        tile=im[256:384,:192]
        y,x=divmod(j,6);y*=105;x*=166
        page[y:y+105,x:x+160]=cv.resize(tile,(160,105))
        cv.rectangle(page,(x,y),(x+32,y+17),(0,0,0),-1)
        cv.putText(page,str(g+j),(x+1,y+14),0,.45,(255,255,255),1,cv.LINE_AA)
    cv.imwrite(str(base/('screen'+str(g)+'.jpg')),page)
