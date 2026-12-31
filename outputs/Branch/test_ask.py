from ask import *
folder=Path('../../work/branch/demo')
if not folder.is_dir():memory(folder,'videos/v00.mp4')
state=json.loads((folder/'memory.json').read_bytes())
expected=json.loads(Path('records/v00.json').read_bytes())
for a,r in state['routes'].items():
    assert r['frames']==expected['routes'][a]['frames'] and r['hashes']==expected['routes'][a]['hashes'],a
for c in '12345678?':
    for method in ['initial','uniform','simulation','shuffle','legacy','real','novelty','guided']:
        data=iter([c,'A']if method=='guided' else ['A'])
        ans=ask(folder,'Test',['one','two','three'],lambda *x:next(data),method)
        code=('focus'+c if c!='?'else'simulation')if method=='guided'else method
        assert ans[-1]['route']==code and ans[-1]['output']=='A'
print('15 routes and 72 callback tests passed')
