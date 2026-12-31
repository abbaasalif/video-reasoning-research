from score import *
def score_order():
    jobs={(x['id'],x['arm']):x for x in data('direction_requests')}
    keys=data('direction_labels')
    out=[];summaries=[];effects=[];calls=[]
    for tag in names:
        rows=data('direction/'+tag)
        if len(rows)!=len(jobs):continue
        pred={}
        for x in rows:
            key=x['id'],x['arm']
            assert all(x[k]==v for k,v in jobs[key].items()) and key not in pred
            pred[key]=parse(x['output'])
        calls.append(dict(tag=tag,calls=len(rows),inputs=sum(r.get('input_tokens',r.get('usage',{}).get('input_tokens',r.get('usage',{}).get('promptTokenCount',0))) for r in rows),outputs=sum(r.get('output_tokens',r.get('usage',{}).get('output_tokens',r.get('usage',{}).get('candidatesTokenCount',0)))+r.get('usage',{}).get('thoughtsTokenCount',0) for r in rows)))
        for x in keys:
            ans={a:pred[x['id'],a] for a in ['ascending','descending']}
            out.append(dict(tag=tag,scene=x['key'],**x,**ans,aligned=ans['descending' if x['kind']=='before' else 'ascending'],opposed=ans['ascending' if x['kind']=='before' else 'descending']))
    for tag,z in groups(out,'tag').items():
        for kind,v in [*groups(z,'kind').items(),('both',z)]:
            summaries.append(dict(tag=tag,kind=kind,n=len(v),**{a:counts(v,a) for a in ['ascending','descending','aligned','opposed']},invalid=sum(r[a]=='?' for r in v for a in ('ascending','descending'))))
            effects.append(contrast(tag,kind,v,'opposed','aligned'))
    table('order_decisions',out);table('order_scores',summaries);table('order_effects',effects);table('order_usage',calls)
if __name__=='__main__':score_order()
