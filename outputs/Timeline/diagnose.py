"""Error accounting and display policy comparisons."""
from viewer import *
def diagnose():
    dist=[];detail=[];summary=[];real=[]
    for stage in ['','fixed_','expanded_']:
        if not Path(stage+'decisions.csv').exists():continue
        name=stage.rstrip('_') or 'first'
        for tag,v in groups(read(stage+'decisions'),'tag').items():
            syn=[r for r in v if r['source']=='controlled']
            for a in arms+['target']:
                cnt=Counter(x[a] for x in syn)
                dist.append(dict(protocol=name,tag=tag,arm=a,n=len(syn),**{c:cnt[c] for c in 'ABCDE?' if c!='?'},invalid=cnt['?']))
            for kind,z in [('all',syn),*groups(syn,'kind').items()]:
                valid=[x for x in z if x['ordered']!='?' and x['lookup']!='?']
                failed=[x for x in valid if x['ordered']!=x['target']]
                rescued=[x for x in failed if x['lookup']==x['target']]
                paired=[x for x in valid if x['image']!=x['target'] and x['image']!='?']
                detail.append(dict(protocol=name,tag=tag,kind=kind,n=len(z),valid=len(valid),ordered_miss=len(failed),lookup_correct_among_misses=len(rescued),lookup_and_ordered_wrong=len(failed)-len(rescued),image_miss_all_valid=len(paired),image_miss_ordered_correct=sum(r['ordered']==r['target'] for r in paired),image_miss_ordered_miss_lookup_correct=sum(r['ordered']!=r['target'] and r['lookup']==r['target'] for r in paired)))
    d=read('order_decisions')
    ep={r['key']:r for r in data('direction_timelines')}
    for tag,z in groups(d,'tag').items():
        for kind,v in [('both',z),*groups(z,'kind').items()]:
            c=contrast(tag,kind,v,'ascending','aligned')
            wrong=[r for r in v if r['opposed'] not in ['?',r['target']]]
            c.update(opposed_valid_errors=len(wrong),matches_fourth_in_display=sum(r['choices']['ABCD'.index(r['opposed'])]==ep[r['key']]['events'][3 if r['kind']=='before' else 6][1] for r in wrong))
            summary.append(c)
    table('distributions',dist);table('residuals',detail);table('policy',summary)
if __name__=='__main__':diagnose()
