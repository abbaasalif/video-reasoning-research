from score import *
def tokens(x):
    u=x.get('usage',{})
    a=x.get('input_tokens',u.get('input_tokens',u.get('promptTokenCount',0)))
    b=x.get('output_tokens',u.get('output_tokens',u.get('candidatesTokenCount',0)))+u.get('thoughtsTokenCount',0)
    return a,b
def results():
    out=[]
    for tag in names:
        s=data('stress/'+tag)
        if len(s)!=120:continue
        r={x['id']:x for x in data('retries/'+tag)}
        for k in ['live','blocks']:
            a=[x for x in s if x['id'].endswith('-'+k)]
            b=[r.get(x['id'],x) for x in a]
            c=[x for x in a if x['id'] in r]
            for label,v in [('first',a),('final_responses',b),('total_including_retries',b+c)]:
                use=np.array([tokens(x) for x in v])
                out.append(dict(tag=tag,kind=k,protocol=label,calls=len(v),tasks=len(a),total_input=int(use[:,0].sum()),total_output=int(use[:,1].sum()),mean_input_per_task=round(use[:,0].sum()/len(a),1),mean_output_per_task=round(use[:,1].sum()/len(a),1),median_output_per_call=float(np.median(use[:,1]))))
    table('token_use',out)
if __name__=='__main__':results()
