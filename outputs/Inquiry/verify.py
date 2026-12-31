from score import *
from inquire import ask
def check_reader():
    for a,b in [('A','I'),('H','H'),('G','L'),('?','?')]:
        calls=iter([a,b,'B'])
        out=ask('.','What can be seen?',lambda *args:next(calls),clip='v00')
        assert len(set(out[-1]['frames']))==16
        assert out[-1]['codes'][1][-1]==('H'if a=='?'else a)
        assert out[-1]['codes'][2][-1]==('H'if b=='?'else b)
    print('Reader replay passed')
if __name__=='__main__':
    if '--manifest'in sys.argv:
        files=load('manifest.json')
        for path,h in files.items():assert digest(path)==h,path
        print(len(files),'digests passed')
    check_reader()
    if '--reader'in sys.argv:sys.exit()
    verify_run()
    trials=csvrows('trials')
    assert len(trials)==320*len(tags) and sum(len(csvrows(t))for t in ['items','diagnostics','decisions'])==64+704*len(tags)
    assert len(csvrows('all_outcomes'))==3840
    for row in trials:
        assert len(set(row['frames'].split()))==16
        assert int(row['correct'])==int(row['prediction']==row['gold'])
    print('Causal replay, counts and frame budgets passed')
