"""Exploratory diagnostics for attention allocation. Excludes incomplete models."""
from score import *
def run():
    trials=csvrows('trials')
    lookup={(r['model'],r['id'],r['arm']):r for r in trials}
    records_out=[];usage=[];variation=[]
    for t in tags:
        log=records(Path('runs',t+'.jsonl'))
        for phase in range(1,4):
            reqs=[r for r in log if r['phase']==phase]
            def token_count(r):
                u=r.get('usage',r)
                return u.get('promptTokenCount',u.get('input_tokens',0)),u.get('totalTokenCount',0)-u.get('promptTokenCount',0) if 'totalTokenCount'in u else u.get('output_tokens',0)
            tokens=[token_count(r)for r in reqs]
            usage.append(dict(model=t,phase=phase,requests=len(reqs),input_tokens=sum(x for x,y in tokens),other_tokens=sum(y for x,y in tokens)))
        count=collections.Counter()
        per=[]
        for k in load('questions.json'):
            a,u,b,e,s=[lookup[t,k,h]for h in ['active','uniform','blind','even','swap']]
            count[a['action1']]+=1
            def width(r):
                fs=sorted(float(x)for x in r['seconds'].split())
                return max(np.diff(fs))/max(fs[-1],.001)
            result=dict(model=t,id=k,first=a['action1'],second=a['action2'],active_gap=round(float(width(a)),5),uniform_gap=round(float(width(u)),5),blind_gap=round(float(width(b)),5),even_gap=round(float(width(e)),5),partner_gap=round(float(width(s)),5),same_as_blind=int(a['hashes']==b['hashes']),match_even_second=int(a['action2']==e['action2']),same_first_media_even=int(a['hashes'].split()[1]==e['hashes'].split()[1]),active=int(a['correct']),uniform=int(u['correct']),blind=int(b['correct']),even=int(e['correct']),swap=int(s['correct']))
            per.append(result)
        mode,n=count.most_common(1)[0]
        variation.extend(per)
        records_out.append(dict(model=t,most_common=mode,frequency=n,distinct=len(count),match_blind=sum(r['same_as_blind']for r in per),match_even_second=sum(r['match_even_second']for r in per),mean_active_gap=np.mean([r['active_gap']for r in per]),mean_uniform_gap=np.mean([r['uniform_gap']for r in per])))
    write('usage',usage);write('behavior',records_out);write('intervals',variation)
    print('mean max gap',*[round(np.mean([r[a+'_gap']for r in variation]),4)for a in ['uniform','active','even','blind','partner']])
if __name__=='__main__':run()
