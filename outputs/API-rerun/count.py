"""Domain-specific counting control. Assumes isolated colored objects on a neutral background."""
from benchmark import *
def count(x):
    b,g,r=cv.split(x.astype(np.int16))
    def components(mask):
        n,_,stats,_=cv.connectedComponentsWithStats(mask.astype('uint8'),8)
        return int((stats[1:,cv.CC_STAT_AREA]>150).sum())
    return str(components((r-g>60)&(r-b>60)))+','+str(components((b-g>60)&(b-r>60)))
if __name__=='__main__':
    with open('counts.jsonl','w') as f:
        for row in items():
            if row['kind'] in ('split','count'):
                frames=inputs(row,'video')
                for arm,result in [('video',','.join(map(str,np.sum([list(map(int,count(x).split(','))) for x in frames],axis=0)))),('opencv',count(recover(frames)))]:
                    f.write(json.dumps(dict(id=row['id'],model='OpenCV components',arm=arm,output=result))+'\n')
