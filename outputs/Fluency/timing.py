"""Investigate any large metadata mismatch by checking every frame against the published frame rate."""
from panel import load,write,sha,work,read
from references import labeled,winner
import cv2 as cv
def scan(k):
    x=load('selected.json')[k]
    r=next(v for v in load('assignment.json')if v['id']==k)
    f=work/'videos'/(k+'.mp4')
    assert sha(f.read_bytes())==next(v for v in read('downloads.csv')if v['id']==k)['sha256']
    stream=cv.VideoCapture(str(f),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    fps=stream.get(cv.CAP_PROP_FPS);hz=x['metadata']['frame_rate']
    n=int(stream.get(cv.CAP_PROP_FRAME_COUNT));ts=[]
    while stream.grab():
        ok,pixels=stream.retrieve()
        assert ok and pixels is not None
        ts.append(stream.get(cv.CAP_PROP_POS_MSEC)/1000)
    stream.release()
    nominal=x['metadata']['num_frames']
    max_error=max(abs(v*hz-i)for i,v in enumerate(ts))
    print('decoded',len(ts),'header',n,'nominal',nominal,'fps',fps,hz,'max error frames',max_error,flush=True)
    assert len(ts)==n and all(a<b for a,b in zip(ts,ts[1:])) and max_error<.5
    out=[]
    for rev in (False,True):
        a,b=[labeled(x,dict(r,frames=count),rev)for count in [nominal,n]]
        for metric in ['start','end','length','count']:
            for op in ['min','max']:
                v=winner(a,metric,op);w=winner(b,metric,op)
                assert v==w
                out.append(dict(reverse=rev,quantity=metric,comparison=op,metadata=v,decoded=w))
    print('All',len(out),'winners agree.')
    return dict(id=k,source=x['source'],reported=nominal,decoded=n,first_seconds=ts[0],last_seconds=ts[-1],
        published_fps=hz,decoder_fps=fps,all_monotonic=True,valid_frames=len(ts),max_published_rate_error_frames=max_error,
        last_action_endpoint=max(t['frame_ids'][1]for t in x['events']),winner_checks=out)
if __name__=='__main__':
    rows=[]
    for k,x in load('selected.json').items():
        cap=cv.VideoCapture(str(work/'videos'/(k+'.mp4')))
        n=int(cap.get(cv.CAP_PROP_FRAME_COUNT));cap.release()
        if x['metadata']['num_frames']!=n:rows.append(scan(k))
    write('timing.json',rows)
