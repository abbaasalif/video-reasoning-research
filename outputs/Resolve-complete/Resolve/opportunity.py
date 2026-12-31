"""Where did a temporal miss occur? Hold the actual observed path fixed."""
from score import *
def run():
    spans={r['id']:(int(r['start']),int(r['end']))for r in csvrows('audit')if r['agreement']=='local'}
    states={p.stem:load(p)for p in Path('records').glob('v*.json')}
    rows=[]
    for r in csvrows('trials'):
        k=r['id']
        if k not in spans or int(r['overview_hits']):continue
        lo,hi=spans[k];s=states[k[:-1]];frames=s['frame']
        f=list(map(int,r['frames'].split()))
        assert f[:8]==frames[::21]
        def pool(c,stage):
            j=frames.index(f[9])//21 if c in 'IJKL'else'ABCDEFGH'.index(c)
            return [frames[i]for i in range(148)if i%21 and (i%21)%2==stage%2 and (j==7 or i//21==j)]
        a=pool(r['first'],1);b=pool(r['second'],2)
        assert set(f[8:12])<=set(a)and set(f[12:])<=set(b)
        hit=lambda z:int(any(lo<=i<=hi for i in z))
        eligible=hit(a+b);head=hit(f[8:12]);tail=hit(f[12:]);found=hit(f)
        assert found==int(bool(int(r['audit_hits']))) and found<=eligible
        why='found'if found else'index_miss' if not hit(frames)else'window_miss' if not eligible else'within_window_miss'
        rows.append(dict(reader=r['model'],arm=r['arm'],id=k,key=r['key'],ok=r['ok'],status=why,first_possible=hit(a),second_possible=hit(b),first_hit=head,second_hit=tail,tracked_crop=int(r['second']in'IJKL')))
    write('opportunities',rows)
    summary=[]
    for m in ['all']+tags:
        for a in arms:
            sub=[r for r in rows if r['arm']==a and (m=='all'or r['reader']==m)]
            summary.append(dict(reader=m,arm=a,n=len(sub),**{key:sum(r['status']==key for r in sub)for key in ['index_miss','window_miss','within_window_miss','found']},correct_when_found=sum(int(r['ok'])for r in sub if r['status']=='found'),correct_when_missed=sum(int(r['ok'])for r in sub if r['status']!='found')))
    write('opportunity_summary',summary)
    print(summary[3])
if __name__=='__main__':run()
