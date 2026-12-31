"""Follow-up control with pixel-identical endpoints and exchanged crossing times."""
from scenes import *
def build_twins():
    base={r['id']:r for r in items()}
    manifest=[]
    for j in range(8):
        n=8 if j<4 else 16
        f,t=motion(j,n,True)
        for b in range(2):
            original=base[f'T{j+1:02}-{b}']
            fs=f[::-1] if b else f
            times=[n-x+1 if b else x+1 for x in t]
            assert times==original['crossings'][::-1]
            assert crossing(fs)=='First center-line crossing frame (1-based) RED %d, BLUE %d.'%tuple(times)
            key='C'+original['id'][1:]
            p=Path('control/data')/key
            p.mkdir(parents=True,exist_ok=True)
            video=cv.VideoWriter(str(p/'clip.avi'),cv.VideoWriter_fourcc(*'FFV1'),4,(N,N))
            for i,im in enumerate(fs):
                assert cv.imwrite(str(p/f'{i:02}.png'),im)
                video.write(im)
            video.release()
            cap=cv.VideoCapture(str(p/'clip.avi'))
            for im in fs:assert np.array_equal(cap.read()[1],im)
            assert not cap.read()[0];cap.release()
            hashes=[sha(x) for x in fs]
            assert [i for i in range(n) if hashes[i]==original['hashes'][i]]==[0,n-1]
            manifest.append(dict(id=key,matched=original['id'],scene=key[:3],kind='motion',n=n,copies=0,
                answer='RED' if times[0]<times[1] else 'BLUE',hashes=hashes,clip_sha=sha((p/'clip.avi').read_bytes()),reverse=bool(b),crossings=times))
    Path('control/data/manifest.json').write_text(json.dumps(manifest,indent=1))
    print('Matched',len(manifest),'additional clips')
if __name__=='__main__':build_twins()
