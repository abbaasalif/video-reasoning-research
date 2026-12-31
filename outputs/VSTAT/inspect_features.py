from common import *
for id in ['dice-0001','tilt_v2-0001','shell_game-0002','shell_game-0003']:
    fs=[];prev=None
    for i,f in enumerate(frames(id)):
        if id.startswith('shell'):
            if i%80==0:fs.append(cv.resize(f,(240,135)))
            if len(fs)==20:break
            continue
        if i>245:break
        if id.startswith('dice'):
            mask=cv.inRange(f,(0,0,0),(82,82,82))
            x,y,w,h=cv.boundingRect(mask)
            delta=0 if prev is None else cv.countNonZero(cv.absdiff(mask,prev))
            prev=mask
            if i<75:print(i,x,y,w,h,delta)
        else:
            b,g,r=cv.split(f)
            m=((r>152)&(r.astype(float)-b>14)).astype('uint8')
            x,y,w,h=cv.boundingRect(m)
            if i%4==0:print(i,x,y,w,h,cv.countNonZero(m))
    if fs:cv.imwrite(str(D/(id+'.jpg')),sheet(fs[:len(fs)//4*4],4))
