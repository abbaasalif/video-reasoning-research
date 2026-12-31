from ask import *
from tempfile import TemporaryDirectory
from policy import arms
def test():
    torch.set_num_threads(2)
    with TemporaryDirectory() as d:
        path=Path(d)/'test'
        cache=Path('../../work/tempo/index/v00.npz')
        rec=prepare(path,'videos/v00.mp4',cache if cache.exists()else None)
        assert rec['routes']==json.loads(Path('records/v00.json').read_bytes())['routes']
        for arm in arms:
            for k in '12345678?':
                r=iter([k,'C']if arm in ('guided','adaptguide')else['C'])
                log=ask(path,'Test',['first','second','third'],lambda *args:next(r),arm)
                expected={'guided':'simulation','adaptguide':'adapter'}.get(arm,arm)
                if len(log)==2 and k!='?':expected+=k
                assert log[-1]['choice']=='C'and log[-1]['route']==expected and len(set(log[-1]['frames']))==16
        print('22 routes and 63 reader callback scenarios passed')
if __name__=='__main__':test()
