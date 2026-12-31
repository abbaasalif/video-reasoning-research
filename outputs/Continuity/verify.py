"""Offline invariance, optimization and memory replay checks."""
from memory import *
from tempfile import TemporaryDirectory
from itertools import combinations
from prepare import verify
import shutil
def main():
    verify();rng=np.random.default_rng(91)
    for n in range(4,10):
        d=rng.random((n,n));d=d+d.T;np.fill_diagonal(d,0)
        w=np.exp(rng.random(n))
        for k in range(3,n):
            def objective(p):
                e=np.abs(np.arange(n)[:,None]-np.array(p))
                return ((d[np.arange(n),np.array(p)[e.argmin(1)]]/np.percentile(d,75)+.25*e.min(1)*(k-1)/(n-1))*w).sum()
            best=min(objective([0,*c,n-1])for c in combinations(range(1,n-1),k-2))
            assert abs(objective(compress(d,k,w))-best)<1e-8
    bank=json.loads(Path('bank.json').read_text())
    with TemporaryDirectory()as tmp:
        path=Path(tmp);nets=models()
        for key in ['shutter0','spring3','u01','u04']:
            f=bank[key]['file'];other=path/'unrelated.mp4';shutil.copyfile(f,other)
            b=build(other,nets)
            assert b['picks']==bank[key]['picks'] and b['trace']['omit']==bank[key]['trace']['omit']
            if key=='shutter0':
                root=path/key
                m=Memory(other,root);assert m.history[0]['sheet']==bank[key]['panels']['learned']
                assert len(m.window(2,39,6))==6
                hits=m.find(24);assert hits and all(a['frame']!=24 for a in hits)
                new=m.edit(2,hits[0]['frame'],(.2,.1,.7,.6))
                assert new['sheet']!=m.history[0]['sheet']
                assert m.restore(0)['sheet']==m.history[0]['sheet']
                assert len(Memory(other,root).history)==3
                try:m.edit(1,len(m.x))
                except ValueError:pass
                else:raise AssertionError
                try:Memory('test/spring1.mp4',root)
                except ValueError:pass
                else:raise AssertionError
    print('Exhaustive objectives, renamed input, replay, retrieval and edits passed.')
if __name__=='__main__':main()
