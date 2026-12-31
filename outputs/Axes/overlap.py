"""Look for shared shots, backgrounds and edits within and across the two YouTube-VOS screens.
An extra diagnostic for manual review. Never uses Qwen scores. Approximate matches are not exclusions.
"""
from panel import *
from collections import defaultdict
def desc(entry):
    label,rr=entry
    frames=[]
    detector=cv.SIFT_create(nfeatures=132)
    for j in (0,7,14):
        img=cv.resize(rgb(rr[j]),(352,208),interpolation=cv.INTER_AREA)
        k,d=detector.detectAndCompute(cv.cvtColor(img,cv.COLOR_BGR2GRAY),None)
        if d is None:continue
        frames.append((label,j,np.array([p.pt for p in k],dtype='f'),np.sqrt(d/(d.sum(1,keepdims=True)+1e-7))))
    return frames
def compare():
    data=load(idx);entries={}
    for tag,filename in [('P',MOTION/'review.csv'),('N',Path('candidates.csv'))]:
        for item in readcsv(filename):
            name=tag+item['position'].zfill(3)
            entries[name]=pick(data[item['source']])
    cv.setRNGSeed(SEED)
    with concurrent.futures.ThreadPoolExecutor(3)as pool:
        frames=[f for clip in pool.map(desc,entries.items())for f in clip]
    print('Indexed views',len(frames),flush=True)
    matcher=cv.FlannBasedMatcher(dict(algorithm=1,trees=6),dict(checks=60))
    matcher.add([f[-1]for f in frames]);matcher.train()
    found=defaultdict(list)
    for name,t,k,d in frames:
        if name[0]!='N':continue
        groups=defaultdict(list)
        for neighbors in matcher.knnMatch(d,k=12):
            pick2=[x for x in neighbors if frames[x.imgIdx][0]!=name]
            if len(pick2)<2:continue
            a=pick2[0]
            other=next((b for b in pick2 if frames[b.imgIdx][0]!=frames[a.imgIdx][0]),None)
            if other and a.distance<.77*other.distance:groups[a.imgIdx].append(a)
        for i,pairs in groups.items():
            title,s,j,_=frames[i]
            if len(pairs)<5:continue
            pts=np.array([k[p.queryIdx]for p in pairs])
            pts2=np.array([j[p.trainIdx]for p in pairs])
            _,ok=cv.estimateAffinePartial2D(pts,pts2,method=cv.RANSAC,ransacReprojThreshold=4.5)
            if ok is None or ok.sum()<4:continue
            area=cv.contourArea(cv.convexHull(pts[ok.ravel()==1]))/(352*208)
            found[name,title].append((int(ok.sum()),t,s,round(area,5)))
    records=[];blocks=[]
    for (name,title),votes in sorted(found.items(),key=lambda v:-max(v[1])[0]):
        hits,t,s,area=max(votes)
        records.append(dict(candidate=name,neighbor=title,matches=hits,area=area,query_frame=t,near_frame=s,
                            matched_combinations=len(votes)))
        if len(blocks)>=30:continue
        ims=[cv.resize(rgb(entries[p][i]),(194,110),interpolation=cv.INTER_AREA)for p,i in ((name,t),(title,s))]
        row=cv.copyMakeBorder(np.hstack(ims),16,0,0,0,cv.BORDER_CONSTANT)
        cv.putText(row,f'{name}   {title}   {hits}   {area:.3f}',(2,13),cv.FONT_HERSHEY_SIMPLEX,.44,(155,222,218),1,cv.LINE_AA)
        blocks.append(row)
    write_table('similarities.csv',records,keys=['candidate','neighbor','matches','area','query_frame','near_frame','matched_combinations'])
    if blocks:
        blocks+=[np.zeros_like(blocks[0])]*(-len(blocks)%3)
        grid=np.vstack([np.hstack(blocks[k:k+3])for k in range(0,len(blocks),3)])
        cv.imwrite(str(work/'neighbors.jpg'),grid)
    print(len(records),'potential pairs',records[:3])
if __name__=='__main__':compare()
