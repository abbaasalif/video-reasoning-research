from score import *
def table(header,values):
    strings=['| '+' | '.join(str(v).replace('|','/').replace('\n',' ')for v in row)+' |' for row in [header,['---']*len(header)]+list(values)]
    return '\n'.join(strings)
def signed(v):return '%+.1f'%float(v)
def ci(r):return f"{signed(r['delta'])} [{signed(r['low'])}, {signed(r['high'])}]"
def main():
    totals,contrasts,route_rows,models,items,ds,trials=[csvrows(s)for s in ['accuracy','contrasts','routing','models','items','diagnostics','trials']]
    keys=load('keys.json')
    parts=['# Results by model and question','[Study viewer](Study.html) · [Findings](Findings.md) · [Methods](Methods.md) · [Design](protocol.md)',
       '## Correct answers','Counts use the denominator in N. The top three rows include repeated readings of the same 64 questions. All systems completed all five conditions. SSL means self-supervised learning.',
       table(['Reader','N']+names,[[r['group'],r['total']]+[r[a]for a in arms]for r in totals]),
       '## Paired differences','Interactive SSL minus each reference, in percentage points with 95% intervals. Whole recordings are resampled across all questions and models. The first row against uniform is primary. Intervals for the available comparisons are exploratory. A positive difference favors interactive SSL.']
    for ref,name in zip(arms,names):
        if ref=='active':continue
        parts.extend(['### Against '+name.lower(),table(['Reader','Difference [95% interval]','Gained','Lost','Unchanged'],[[r['group'],ci(r),r['wins'],r['losses'],int(r['n'])-int(r['wins'])-int(r['losses'])]for r in contrasts if r['reference']==ref])])
    parts+=['## Did both questions retrieve different images?',
        'The first two columns count recording–model pairs, with 32 per reader. A different first action reflects a change in requested window. Changed sheets compares exact media hashes across both turns. Shared extras is the mean count of common supplemental frame IDs out of eight, irrespective of crop. The final three columns count answer rows. Conditional comparisons on changed inputs are descriptive.',
        table(['Reader','First action differs','Changed sheets','Shared extras','Active correct / changed','Replay correct / changed','Disagree / identical'],[[r['group'],r['first_different'],str(r['pairs_changed'])+' / '+str(int(r['N'])//2),r['mean_shared'],r['changed_active']+' / '+str(int(r['N'])-int(r['repeat_n'])),r['changed_partner']+' / '+str(int(r['N'])-int(r['repeat_n'])),r['repeat_disagree']+' / '+r['repeat_n']]for r in route_rows]),
        '## Planning and persistent errors','Rows show interactive SSL decisions. Switched includes a move to a spatial action. Tracked counts tiles where a linked proposal was available, without judging its correctness. All wrong means the same model missed that question in all five conditions.',
        table(['Reader','N','Switched','Region requests','Tracked / crop tiles','All wrong'],[[r['group'],r['N'],r['switch'],r['regional'],r['tracked']+' / '+str(4*int(r['regional'])),r['all_wrong']]for r in route_rows])]
    use=[r for r in trials if r['arm']=='active']
    freq=[]
    for tag in tags:
        sub=[r for r in use if r['model']==tag]
        freq.append([titles[tag]]+[sum(r['action1']==a for r in sub)for a in 'ABCDEFGH']+[sum(r['action2']==a for r in sub)for a in 'ABCDEFGHIJKL'])
    parts+=['### Requested windows and quadrants','A–G are the seven time gaps. H spans the recording. I–L are the four quadrants. Action counts include the H fallback.',table(['Reader']+['1'+a for a in 'ABCDEFGH']+['2'+a for a in 'ABCDEFGHIJKL'],freq),
    '## Post hoc annotations','The following labels appear only after inference. Tags can overlap. The sample is especially small for many tags. Counts are correct model answers, with 12 readings per question.']
    slices=[]
    for field in ['area','reasoning','tag']:
        raw=lambda i:keys[i]['original'][field] if field=='tag'else[keys[i]['original'][field]]
        labels=collections.Counter(a for k in keys for a in raw(k))
        for label,n in labels.most_common():
            subset=[r for r in ds if label in raw(r['id'])]
            assert len(subset)==n*len(tags)
            slices.append(dict(field=field,label=label,questions=n,clips=len(set(r['clip']for r in subset)),n=len(subset),**{a:sum(int(r[a])for r in subset)for a in arms}))
        parts+=[table([field.title(),'Questions','Clips','N','Uniform','Blind','Even','Active','Replay'],[list(r.values())[1:]for r in slices if r['field']==field])]
    write('annotations',slices)
    parts+=['## Every question','Sorted by fewest interactive SSL successes and then ID. A row contains up to 12 correct answers per condition. All wrong counts readers that missed this item on all five passes. The ID opens in the viewer through its question selector.',
        table(['ID','Question','Key','Uniform','Blind','Even','Active','Replay','All wrong'],[[r['id'],r['question'],r['gold']]+[r[a]for a in arms]+[r['always_wrong']]for r in sorted(items,key=lambda r:(int(r['active']),r['id']))]),
        '## Logged model names and parse failures',table(['Reader','Logged version','Calls','Invalid planning','Invalid final'],[[r['name'],r['versions'],r['calls'],r['bad_plans'],r['bad_final']]for r in models]),
        'See [all decisions](decisions.csv), [frame IDs and outcomes](trials.csv), [model contrasts](contrasts.csv), [question totals](items.csv) and [annotation breakdown](annotations.csv).']
    parts.insert(2,'## Completion across all attempted models\n\n[Every planned outcome with missing values marked](all_outcomes.csv) · [Coverage](coverage.csv) · [Full-panel bounds](bounds.json)\n\nThe main tables below use models with all 640 responses. Shared items have all five answers. Matching here does not establish representativeness of any unfinished subset.\n\n'+table(['Reader','Responses','Missing','Final answers','Shared items','Uniform on shared','Active on shared'],[[r[k]for k in ['model','responses','missing','answers','common_items','common_uniform','common_active']] for r in csvrows('coverage')]))
    result='\n\n'.join(parts)+'\n'
    if len(tags)<12:
        result=result.replace('All systems completed all five conditions.','Only complete systems appear in these comparisons.').replace('The first row against uniform is primary.','The planned 12-model primary comparison is incomplete. ').replace('12 readings',str(len(tags))+' readings').replace('12 correct',str(len(tags))+' correct')
    Path('Tables.md').write_text(result,encoding='utf-8')
if __name__=='__main__':main()


