"""Verify the disjoint screen, hashes, raw masks and feature-independent visibility."""
from panel import *
import hashlib,io
from fractions import Fraction
from PIL import Image
def validate():
    labels=load('labels.json');movies=load('inputs.json')
    assert len(labels)==len(movies)==160 and len({r['sheet']for r in movies})==len(movies)
    assert all(set(m)=={'id','sheet','ends'}for m in movies)
    prior=np.load('prior.npz')
    fixed=set(prior['exact'])
    seen={r['source']for r in readcsv(MOTION/'review.csv')}
    codes=prior['codes'];bank=np.load('selected.npz')
    assert len(codes)==1677 and len(seen)==252
    assert len(set(bank['names']))==160 and not set(bank['names'])&seen
    records=load(idx)
    assert len(readcsv('eligible.csv'))==702
    archive_hash=hashlib.sha256()
    with tar.open('rb')as f:
        while b:=f.read(8*1024**2):archive_hash.update(b)
    assert archive_hash.hexdigest()==load(MOTION/'source.json')['sha256']
    cells=Counter();errors=[];dist=[];mins=[];digests={}
    reviewed={r['source']:r for r in readcsv('screening.csv')}
    for i,m in enumerate(movies):
        key=m['id'];g=labels[key];s=g['source']
        assert bank['names'][i]==s and reviewed[s]['id']==key and reviewed[s]['status']=='kept'
        seq=records[s]
        # Check nearest-even timestamps with exact ratios. linspace drifts above
        # the 14.5 midpoint of a 30-view source on some NumPy builds.
        time_ids=[round(Fraction(j*(len(seq)-1),14))for j in range(15)]
        frames=[seq[j]for j in time_ids];assert [p['t']for p in frames]==g['frames']
        fpq=five([rgb(frames[j])for j in (0,4,7,10,14)])
        assert np.array_equal(fpq,bank['fp'][i])
        near=min(float((codes!=a).mean(axis=(1,2)).min())for a in [fpq,fpq[::-1]])
        assert abs(near-float(reviewed[s]['distance']))<1e-9 and near>.18
        dist.append(near);codes=np.concatenate([codes,fpq[None]])
        assert not set(g['hashes'])&fixed
        fixed.update(g['hashes'])
        pts=[];w0,h0=g['dimensions'];w,h,x0,y0=g['canvas']
        assert (w,h,x0,y0)==canvas(h0,w0)
        mfile=Path('masks')/(key+'.npz')
        sheet=Path('sheets')/(key+'.jpg')
        reduced=np.load(mfile)['ids'];pix=np.zeros((15,128,192,3),np.uint8)
        for index,f in enumerate(frames):
            assert digest(blob(f['jpg']))==g['hashes'][index] and digest(blob(f['png']))==g['masks'][index]
            raw=mask(f);assert raw.shape==(h0,w0)
            yy,xx=np.where(raw==g['target'])
            assert len(xx)==g['areas'][index] and len(xx)>=w0*h0*(.002 if index in (0,7,14)else .0005)
            xy=[(xx.mean()+.5)*w/w0+x0-.5,(yy.mean()+.5)*h/h0+y0-.5]
            errors.append(float(np.max(np.abs(np.subtract(xy,g['centers'][index])))))
            pts.append(xy)
            area=cv.resize(raw,(w,h),interpolation=cv.INTER_NEAREST)
            assert np.array_equal(area,reduced[index,y0:y0+h,x0:x0+w])
            assert np.count_nonzero(reduced[index])==np.count_nonzero(area)
            pix[index,y0:y0+h,x0:x0+w]=cv.resize(rgb(f),(w,h),interpolation=cv.INTER_AREA)
        ax,ay=g['anchor']
        yy,xx=np.mgrid[0:128,0:192]
        assert (reduced[7][(xx-ax)**2+(yy-ay)**2<=16]==g['target']).all()
        cv.circle(pix[7],(ax,ay),4,(0,0,0),-1);cv.circle(pix[7],(ax,ay),3,(255,0,255),-1)
        b=sheet.read_bytes()
        assert bank_bytes(pix)==b and digest(b)==m['sheet']==g['sheet']
        assert Image.open(io.BytesIO(b)).size==(960,384)
        assert np.allclose(m['ends'],[pts[0],pts[-1]],rtol=0,atol=1e-9)
        dx,dy=np.subtract(pts[-1],pts[0])
        assert np.allclose(g['delta'],[dx,dy],atol=1e-9,rtol=0)
        cell=('R'if dx>0 else'L')+('D'if dy>0 else'U')+('x'if abs(dx)>abs(dy)else'y')
        assert cell==g['cell'] and round(abs(dx),3)!=round(abs(dy),3)
        cells[cell]+=1;mins.append(float(min(abs(dx),abs(dy))))
        digests[str(mfile.as_posix())]=digest(mfile.read_bytes());digests[str(sheet.as_posix())]=m['sheet']
        if (i+1)%40==0:print('Verified',i+1,'recordings',flush=True)
    assert len(cells)==8 and set(cells.values())=={20} and max(errors)<1e-9 and min(mins)>=9.6
    dump('assets.json',digests)
    summary=dict(videos=len(movies),raw_mask_checks=len(errors),max_center_error_pixels=max(errors),
                 min_axis_motion_pixels=min(mins),cells=dict(cells),prior_banks=len(prior['codes']),
                 previous_frame_hashes=len(prior['exact']),min_fingerprint_distance=min(dist),
                 previous_reviewed_ids=len(seen),prior_id_overlap=0,outline_inside=160,archive=archive_hash.hexdigest())
    dump('panel_checks.json',summary);print(summary)
def bank_bytes(pix):
    # Independently assemble the sheet in row-major order, as a 5 by 3 grid.
    a=pix.reshape(3,5,128,192,3).transpose(0,2,1,3,4).reshape(384,960,3)
    success,b=cv.imencode('.jpg',a,[cv.IMWRITE_JPEG_QUALITY,93,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    assert success
    return b.tobytes()
if __name__=='__main__':validate()
