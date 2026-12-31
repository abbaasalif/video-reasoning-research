from resolve import ask
from policy import *
def test():
    for a,b in [('A','I'),('G','L'),('B','A'),('H','H'),('?','?')]:
        for mode in ['active','coverage','uniform','blind']:
            replies=iter([a,b,'C']if mode in ['active','coverage']else['C'])
            out=ask('.','What changed?',lambda *x:next(replies),['A','B','C'],mode,'v00')
            assert len(set(out[-1]['frames']))==16 and out[-1]['response']=='C'
            if len(out)>1:
                assert out[-1]['codes'][1][-1]==(a if a!='?'else'H')
                assert out[-1]['codes'][2][-1]==(b if b!='?'else'H')
    for k in json.loads(Path('questions.json').read_bytes()):
        for phase in [1,2]:
            key='permplan'if phase==1 else'inspect_shuffled'
            for physical,printed in mapping(k,phase,True).items():
                assert physical!=printed
                row=dict(output=printed,allowed='ABCDEFGHIJKL')
                assert choice({(k,key):row},k,key)==physical
    assert parse(dict(output='A or B',allowed='ABC'))is None
    print('Reader, fallbacks, frame counts and all 1,280 shuffled choices checked.')
if __name__=='__main__':test()
