"""Create two example observations once. Never replace user edits."""
from server import *
for clip,box,start,end in [(DEMOS[0],[.45,.35,.54,.47],20,84),(DEMOS[1],[.74,.47,.84,.66],0,90)]:
    f=Film(ASSETS/(clip+'.mp4'))
    w=Workspace(f,ROOT/'sessions')
    if not w.all():
        if not w.audit():w.act(dict(tool='sample',budget=12))
        evidence,_=w.act(dict(tool='frames',frames=[start,start+6,start+12]))
        r,_=w.act(dict(tool='remember',frame=start,box=box,label='Cup A',style='focus',note='Demo · inspect the starting region and check continuity before inferring identity.',confidence=.7,evidence=evidence['call']))
        track,_=w.act(dict(tool='flow',card=1,end=end))
        last=track['result']['last']
        w.act(dict(tool='edit',card=1,expected=1,fork=True,frame=last['frame'],box=last['box'],style='outline',label='Cup A · candidate',confidence=.45,note='Demo · last tracked region. Check the path in call #'+str(track['call'])+' before accepting this match.',evidence=track['call']))
        w.act(dict(tool='recall',query='Cup A',near=start))
        print(clip,track['result']['check'],last['frame'])
    w.close();f.close()
