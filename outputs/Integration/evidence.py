"""Check cache integrity and export time and mask provenance without redistributing videos."""
from prepare import *
import csv,statistics
from score import csvout
def validate(cache):
    truth={r['id']:r for r in records(Path('labels.jsonl'))}
    out=[];summary=[];traces=[]
    assert set(t['id'] for t in records(cache/'tasks.jsonl'))==set(truth)
    Path('tasks.jsonl').write_bytes((cache/'tasks.jsonl').read_bytes())
    for v in variants+['dense']:
        dims=[]
        for i in sorted(truth):
            p=cache/v/i;r=json.loads((p/'trace.json').read_text())
            assert Path(r['member']).name==truth[i]['filename']
            assert code(r['member'])==('s256' if v=='dense' else v)
            assert len(r['anchors'])==(32 if v=='dense' else 8)
            traces.append(dict(variant=v,id=i,**r))
            for a,hashes in r['images'].items():
                assert len(hashes)==len(r['anchors'])
                for j,h in enumerate(hashes):assert digest((p/f'{a}{j}.jpg').read_bytes())==h
            for j,x in enumerate(r['anchors']):
                assert x['max_age_frames']<=r['half_window']<=12
                assert all(abs(k-x['frame'])<=r['half_window'] for k in x['used_frames'])
                if j:assert x['frame']>r['anchors'][j-1]['frame']
                dims.append(dict(variant=v,id=i,anchor=j+1,source_frame=x['frame'],seconds=round(x['frame']/r['fps'],4),axis=x['axis'],
                        axis_match=int(x['axis']==('horizontal' if v=='horizontal' else 'vertical')),
                        center_pct=round(100*x['center_support'],3),local_pct=round(100*x['local_support'],3),
                        max_offset_ms=round(x['max_age_frames']/r['fps']*1000,2),contributors=len(x['used_frames'])))
        out+=dims
        summary.append(dict(variant=v,views=len(dims),**{k:round(statistics.mean(x[k] for x in dims),3) for k in ['center_pct','local_pct','max_offset_ms','contributors','axis_match']}))
    csvout('visibility',summary);csvout('anchors',out);write(Path('traces.jsonl'),traces)
    print('Checked',len(out),'anchors')
if __name__=='__main__':validate(Path(sys.argv[1]))
