"""Offline integration test using a deterministic stub. No paid calls."""
from session import *
q='Which part of the video changes most?'
def stub(job,images):
    assert images
    return {1:'D',2:'F',3:'B',4:'F10'}[job['phase']]
def unexpected(*args):raise AssertionError('Cached call repeated')
with tempfile.TemporaryDirectory() as base:
    v='videos/v116.mp4'
    assert session(v,q,base,stub,free=True)=='F10'
    xs=latest(Path(base));assert len(xs)==4
    assert xs[-1]['journal'][0]['version']==2
    assert xs[-1]['journal'][1]['version']==1
    assert 'allowed' not in xs[-1]
    assert session(v,q,base,unexpected,free=True)=='F10'
    try:session(v,'different',base,unexpected,free=True)
    except ValueError:pass
    else:raise AssertionError('Mixed scopes')
print('Single-clip session, revision, replay and scope isolation passed')

