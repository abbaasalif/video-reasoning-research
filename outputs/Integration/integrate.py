"""Time-local reconstruction for videos with moving black strips. No labels or filenames."""
from pathlib import Path
import numpy as np,cv2 as cv
cv.setNumThreads(1)
def visibility(im):
    g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    # Ignore near-black codec ringing. Look for rows/columns with sustained support.
    active=(g>16).astype(np.uint8)
    return [cv.reduce(active,dim,cv.REDUCE_AVG,dtype=cv.CV_32F).ravel() for dim in (0,1)]
def restore(window,times,anchor):
    """Use the closest available column/row to the anchor, with earlier samples winning ties."""
    ix=sorted(range(len(window)),key=lambda j:(abs(times[j]-anchor),times[j]))
    mid=window[ix[0]]
    signals=[visibility(im) for im in window]
    scores=[np.median([np.std(v[a]) for v in signals]) for a in (0,1)]
    ax=int(np.argmax(scores))
    view=lambda f:f if ax==0 else f.transpose(1,0,2)
    out=view(mid).copy()
    seen=np.zeros(out.shape[1],bool); source=np.full(len(seen),-1,int)
    for j in ix:
        ok=signals[j][ax]>.035
        put=ok & ~seen
        out[:,put]=view(window[j])[:,put]
        source[put]=times[j]
        seen|=ok
        if seen.all():break
    blank=~seen
    # No out-of-window imputation. Pass the unmodified center through for dense video.
    raw=signals[ix[0]][ax]>.035
    if raw.mean()>.92 or max(scores)<.045:
        out=view(mid).copy(); seen=raw; source[:]=-1;source[seen]=anchor
    offsets=np.abs(source[seen]-anchor)
    return view(out).copy(),dict(frame=int(anchor),axis='vertical' if ax==0 else 'horizontal',
        center_support=float(raw.mean()),local_support=float(seen.mean()),max_age_frames=int(offsets.max(initial=0)),
        used_frames=sorted(set(source[seen].tolist())),missing=int((~seen).sum()))
def read_video(path,n=8,limit=12):
    """Same anchors for raw and reconstructed arms. Buffer no more than one local window at once."""
    cap=cv.VideoCapture(str(path))
    if not cap.isOpened():raise ValueError('Cannot open video')
    try:
        fps=cap.get(cv.CAP_PROP_FPS); length=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
        if length<1 or fps<=0:raise ValueError('Missing timing metadata')
        n=min(n,length)
        anchors=np.floor((np.arange(n)+.5)*length/n).astype(int)
        half=min(limit,max(1,round(.24*fps)),max(0,(length//n-1)//2))
        raw=[];local=[];maxima=[];traces=[];pos=0
        for t in anchors:
            window=[];times=[]
            while pos<=min(length-1,t+half):
                if not cap.grab():raise IOError(f'Truncated at frame {pos}')
                if pos>=t-half:
                    ok,f=cap.retrieve()
                    if not ok:raise IOError('Decode failed')
                    window.append(f);times.append(pos)
                pos+=1
            f,trace=restore(window,times,int(t))
            raw.append(window[times.index(t)]);local.append(f);maxima.append(np.maximum.reduce(window));traces.append(trace)
        return dict(raw=raw,local=local,maxima=maxima),dict(fps=fps,length=length,half_window=half,anchors=traces)
    finally:cap.release()
def encode(f):
    ok,b=cv.imencode('.jpg',f,[cv.IMWRITE_JPEG_QUALITY,95,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    assert ok
    return b.tobytes()
