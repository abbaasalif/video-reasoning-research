"""Post hoc paired descriptions. One row per model and video, independent of any policy."""
from score import *
def csvrows(name):
    with open(name+'.csv',encoding='utf8') as f:return list(csv.DictReader(f))
def main():
    lookup=collections.defaultdict(dict)
    for r in load('viewer.json'):lookup[r['model'],r['clip']][r['method']]=r
    rows=[]
    for (t,k),g in lookup.items():
        a=g['evolve'];b=g['blind'];m=g['memory'];d=g['direct'];u=g['dense']
        v=list(g[i] for i in arms[1:])
        choice=set(r['prediction'] for r in v)
        rows.append(dict(model=t,group=a['group'],family=a['family'],clip=k,truth=a['truth'],**{i:g[i]['prediction']or '-'for i in arms},
                         visual_hits=ok(v),all_seven_missed=int(ok(v)==0),all_seven_valid_misses=int(ok(v)==0 and '' not in choice),
                         same_wrong_visual=int(ok(v)==0 and '' not in choice and len(choice)==1),
                         all_seven_hit=int(ok(v)==7),both_memory_missed=int(not(a['correct'] or m['correct'])),
                         uniform_only=int(u['correct'] and ok(v)==1),evolved_only=int(a['correct'] and ok(v)==1),
                         uniform_beats_both=int(u['correct'] and not (m['correct'] or a['correct'])),
                         both_beat_uniform=int(not u['correct'] and m['correct'] and a['correct']),
                         evolve_changed_from_blind=int(bool(b['prediction'] and a['prediction'] and b['prediction']!=a['prediction'])),
                         same_wrong_as_blind=int(bool(b['prediction'] and a['prediction']==b['prediction'] and not a['correct'])),
                         evolve_fixed_blind=int(a['correct'] and not b['correct']),evolve_broke_blind=int(b['correct'] and not a['correct']),
                         direct_to_evolved=a['correct']-d['correct'],uniform_to_evolved=a['correct']-u['correct']))
    dump('cross_method',rows)
    programs=csvrows('programs')
    repertoire=[]
    example='crop(frames(0,100),10,5,85,90)'
    for t in tags:
        pg=[x for x in programs if x['model']==t]
        if not pg:continue
        codes=[re.sub(r'\s+','',x['code'])for x in pg if x['execution']=='1']
        common=Counter(codes).most_common(1) or [('',0)]
        repertoire.append(dict(model=t,n=len(pg),ran=len(codes),unique_executions=len(set(codes)),exact_example=codes.count(example),contains_example=sum(example in x for x in codes),explicit_cv2=sum('cv2.'in x for x in codes),most_frequent=common[0][0],frequency=common[0][1]))
    dump('repertoire',repertoire)
    result=[]
    for subset in ['all','hosted','open']+fams+[t for t in tags if any(x['model']==t for x in rows)]:
        group=[x for x in rows if subset in ('all',x['group'],x['model'],x['family'])]
        result.append(dict(subset=subset,n=len(group),**{k:sum(x[k]for x in group) for k,v in rows[0].items() if isinstance(v,int)}))
    dump('persistence',result)
    rr=[]
    for t in ['all','hosted','open']+tags:
        subset=[g for g in lookup.values() if t in ('all',g['direct']['model'],g['direct']['group'])]
        for method in ['python','tools','memory','evolve']:
            g=[x[method] for x in subset]
            for key in ['all']+sorted(set(r['program'] if method=='python' else 'fallback' if r['fallback'] else 'revised' if r['revisions'] else 'retained' for r in g)):
                x=[r for r in g if key in ('all',r['program'] if method=='python' else 'fallback' if r['fallback'] else 'revised' if r['revisions'] else 'retained')]
                if x:rr.append(dict(group=t,method=method,subset=key,n=len(x),correct=ok(x),fixed=sum(r['fixed'] for r in x),broke=sum(r['broke'] for r in x),invalid=sum(r['invalid']for r in x),distinct_indices=round(statistics.mean(r['timestamps'] for r in x),1),mean_largest_gap=round(statistics.mean(r['largest_gap_sec'] for r in x),2)))
    dump('inspection',rr)
    print(len(rows),'pairs,',result[0]['all_seven_missed'],'failed in every visual arm')
if __name__=='__main__':main()

