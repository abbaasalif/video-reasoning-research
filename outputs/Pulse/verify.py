from stage_check import *
from recall import Memory
import cv2 as cv
def offline():
    check()
    dims=set()
    for p in Path('cache').glob('*.jpg'):
        assert p.stem==digest(p)
        dims.add(cv.imread(str(p)).shape)
    assert dims=={(555,888,3)}
    for k,b in bank.items():
        assert b==load('index/'+k+'.json')
        r=load('records/'+k+'.json')
        for mode,part in r['modes'].items():
            links={(e['id'],e['previous'],e['at'])for e in part['events']}
            times=dict(zip(part.get('frame',r['frame']),part.get('seconds',r['seconds'])))
            order={f:i for i,f in enumerate(times)};measured=set()
            for i,track in enumerate(part['tracks']):
                for f,t,x,y,w,h in track:
                    assert abs(times[f]-t)<.00002 and min(w,h)>0 and 0<=x<=192 and 0<=y<=128
                for a,c in zip(track,track[1:]):
                    if order[c[0]]-order[a[0]]>1:measured.add((i,a[0],c[0]))
            assert measured==links
        mem=Memory(b['file'],'records/'+k+'.json')
        for _,i,f,t in mem.find(4,[.4,.6]):
            selection=mem.retrieve(i)
            assert selection[0]==mem.tracks[i][0] and selection[-1]==mem.tracks[i][-1]
    print('Verified all tracks and retrieval.')
    if '--manifest'in sys.argv:
        hashes=load('manifest.json')
        for p,h in hashes.items():assert digest(p)==h,p
        print('Checked',len(hashes),'packaged files')
    if '--replay'in sys.argv:
        from pulse import new
        from tempfile import TemporaryDirectory
        import shutil
        with TemporaryDirectory()as d:
            b=bank['r02'];p=Path(d,'opaque.mp4');shutil.copyfile(b['file'],p)
            r=new(p,d)
            assert r['picks']==b['picks']and r['panels']==b['panels']
            print('Renamed video replay passed.')
if __name__=='__main__':offline()
