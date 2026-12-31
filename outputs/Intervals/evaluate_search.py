"""Offline evaluation of the exploratory retrieval pass plus comparison against separate interval estimates."""
from score import *
from intervals import iou
def main():
    req=index('extra')
    scheduled=index('retrieval')
    next_scores={};tokens=[]
    for tag in names:
        z=data('followup/'+tag)
        if len(z)!=104:continue
        assert {x['id'] for x in z}==set(req)
        tokens.extend(usage(tag,z))
        for x in z:
            assert all(x[k]==v for k,v in req[x['id']].items())
            next_scores[tag,x['id']]=parse(x['output'])
    rows=[]
    for x in read('decisions'):
        i=x['tag'],x['id']
        if i not in next_scores:continue
        x['semantic']=next_scores[i]
        x['retry_semantic']=x['semantic'] if x['eligible']=='1' else x['direct']
        rows.append(x)
    if rows:
        csvout('search_decisions',rows);csvout('search_usage',tokens)
        output(rows,'search_scores',['all','original','authored','both','NExT-QA','Video-MME','before','after','original before','original after','original NExT-QA','original Video-MME','authored NExT-QA','authored Video-MME'],['direct','focus','extent','persist','semantic','retry_focus','retry_extent','retry_persist','retry_semantic'],[('semantic','direct'),('semantic','persist'),('semantic','focus'),('retry_semantic','direct'),('retry_semantic','retry_focus')])
    extra={v['group']:v for v in scheduled.values()}
    third={x['key']:x for x in read('third')}
    stamps={t['key']:t['seconds'] for t in data('clocks')}
    iv=[];marks=[]
    for x in data('intervals'):
        g=x['group'];k=x['key'];c=x['point'];v=extra[g]
        if x['status']=='defined start':continue
        targets=dict(claude=x['a'],sonnet=x['b'],agreed=x['consensus'])
        if g.startswith('P'):
            t=third[k];start,end=int(t['first32']),int(t['last32'])
            if start:targets['review']=[(start-1)*4,end*4-1]
        for source,z in targets.items():
            if not z:continue
            if source=='review':
                marks.append(dict(key=k,reference=z,quality=third[k]['confidence'],seconds=[stamps[k][i] for i in z],a_iou=round(iou(z,x['a']),4),b_iou=round(iou(z,x['b']),4)))
            for method,center,span in [('point',c,[c,c]),('fixed',c,[max(c-4,0),min(127,c+4)]),('adaptive',c,x['span']),('semantic',v['center'],v['span'])]:
                iv.append(dict(group=g,key=k,source=source,method=method,inside=int(z[0]<=center<=z[1]),tiou=round(iou(span,z),4),over50=int(iou(span,z)>=.5),error=round(mean(abs(a-b) for a,b in zip(z,span)),4),seconds=round(mean(abs(stamps[k][a]-stamps[k][b]) for a,b in zip(z,span)),4)))
    csvout('review_intervals',marks);csvout('timing_comparison',iv)
    summary=[]
    for source,rs in split(iv,'source').items():
        for method,part in split(rs,'method').items():
            summary.append(dict(source=source,method=method,n=len(part),inside=sum(x['inside'] for x in part),tiou=round(mean(x['tiou'] for x in part),4),over50=sum(x['over50'] for x in part),error=round(mean(x['error'] for x in part),2),seconds=round(mean(x['seconds'] for x in part),3)))
    csvout('timing_summary',summary)
    checks=json.loads(Path('similarities.json').read_text())['check']
    z=read('reentry_audit')
    for x in z:
        x['similarity']=round(checks[x['id']],4)
        x['retained']=int(checks[x['id']]>=.75)
    csvout('reentry_filter',z)
    print(len(rows),'secondary study rows',Counter(x['status'] for x in z if x['retained']))
if __name__=='__main__':main()
