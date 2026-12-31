"""E39 pre-lock check on a near-duplicate. Compare the decoded frames to E28 clip v23."""
from panel import work,load,sha,read,write,Path
import numpy as np,cv2 as cv
def run():
    a=Path('../Resolve-complete/Resolve/videos/v23.mp4')
    b=work/'videos'/'F112.mp4'
    if (work/'screened_video_10156.mp4').exists():b=work/'screened_video_10156.mp4'
    assert sha(a.read_bytes())=='7a94100f3784e8196b246cb596e1e5160fdf8ad84754717cd2c1229910052692'
    assert sha(b.read_bytes())=='46ec73cd7c4f5958435b5404dffe6fa95cf5b9f5f42da707c896d244658eb0cf'
    a,b=[cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])for path in (a,b)]
    diffs=[];same=0
    while True:
        ok,x=a.read();yes,y=b.read()
        assert ok==yes
        if not ok:break
        assert x.shape==y.shape
        d=cv.absdiff(x,y)
        diffs.append(float(np.mean(cv.mean(d)[:3])))
        same+=int(d.max()==0)
    a.release();b.release()
    assert len(diffs)==676
    result=dict(old='E28, v23, video_5752',candidate='video_10156',decoded=len(diffs),exact_frames=same,
             mean_pixel_abs_diff=float(np.mean(diffs)),maximum_of_frame_means=max(diffs),pixel_range=[0,255])
    print(result);write('duplicate_check.json',result)
if __name__=='__main__':run()
