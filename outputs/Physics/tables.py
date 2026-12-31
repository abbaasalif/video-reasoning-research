"""Build the measurement appendix solely from the saved trial logs and scores."""
from diagnose import *
def main():
    raw=readcsv('summary');stats={(r['model'],r['query'],r['arm']):r for r in raw}
    groups=['all','hosted','open'];available=[t for t in tags if(t,'all','direct')in stats]
    groups=[g for g in groups if (g,'all','direct')in stats];lookup={**models,'all':'All models','hosted':'Hosted','open':'Open weights'}
    def scores(t,q='all',key='correct'):return [stats[t,q,m][key]for m in arms]
    def table(head,rows):
        rows=list(rows);assert all(len(v)==len(head)for v in rows)
        p('\n'.join('| '+' | '.join(map(str,l))+' |'for l in [head,['---']+['---:']*(len(head)-1),*rows]))
    parts=[]
    def p(s):parts.append(s)
    p('# The physics pilot in numbers')
    p('[Interpretation](Findings.md) · [Paired replay](Study.html) · [Design](protocol.md) · [Methods and reproduction](README.md)')
    p('Each checkpoint evaluates 24 races, organized as 12 pairs. A single race changes a checkpoint’s accuracy by 4.17 percentage points. Both variants in a pair ask the same question with different correct answers. ID 12 adds color initials to Event 12. Timeline contains eight ordered measurements.')
    p('## Full panel')
    audits={(r['model'],r['arm']):r for r in readcsv('sensitivity')}
    for g in groups:
        p('### '+lookup[g])
        table(['Condition','Correct','Accuracy','Invalid','Audit correct','Both correct','Same choice','Coverage'],[[name,r['correct']+'/'+r['n'],r['pct']+'%',r['invalid'],audits[g,m]['audited'],r['both']+'/'+r['pairs'],r['same'],r['coverage']+'%'if r['coverage']else '—'] for m,name in zip(arms,names)for r in [stats[g,'all',m]]])
    p('Same choice counts pairs where a valid letter was repeated. Coverage measures what percentage of the eight crossing times had an indexed image within 25 ms. This does not guarantee visible or readable evidence. The audit parser recovers explicit terminal answers. The primary parser and tool decisions stay unchanged.')
    for key,text,denom in [('correct','Correct races','n'),('both','Pairs with both correct','pairs')]:
        p('## '+text+' by model')
        table(['Checkpoint',*names,'Out of'],[[lookup[t],*scores(t,key=key),stats[t,'all','blind'][denom]]for t in available+groups])
        p('## '+text+' by question')
        table(['Cohort','Question',*names,'Out of'],[[lookup[t],q,*scores(t,q,key),stats[t,q,'blind'][denom]]for t in groups for q in questions])
    p('## Paired differences')
    p('All changes are in percentage points. Fixed and lost count changes in correctness for the same model on the same clip. Intervals use 20,000 resamples of four whole pairs within each question type, carrying all model responses with them. They describe this small panel. Model variation, repeated generation, task selection and multiplicity are outside the interval.')
    mm=dict(zip(arms,names))
    for g in groups:
        p('### '+lookup[g])
        table(['Baseline → alternative','Fixed','Lost','Change','95% range'],[[mm[v['base']]+' → '+mm[v['new']],v['fixed'],v['lost'],v['delta'],v['lower']+' to '+v['upper']]for v in readcsv('paired_changes')if v['model']==g])
    p('## Persistent failure')
    p('The six visual conditions include uniform 12 and 36, adaptive 12, both privileged image conditions and memory. “Rescued” means every visual condition missed but the verified sensor log enabled a correct answer. “Persistent” means the timeline missed too. This classification is descriptive.')
    cc=readcsv('cross_method')
    table(['Checkpoint','All six missed','Rescued','Persistent','All six correct'],[[lookup[t],*[sum(int(x[k])for x in cc if t in ('all',x['cohort'],x['tag']))for k in ['all_visual_fail','rescued','persistent','perfect_visual']]]for t in available+groups])
    p('## Supplemental control')
    p('Three hosted checkpoints reached the ceiling under Direct 12. Each received two additional conditions after primary scores were observed. The direct sheet was re-encoded with only its corner panels or with all panels removed. The same prompt was used. Invalid replies count as misses.')
    table(['Checkpoint','Control','Correct','Out of','Invalid'],[[models[r['tag']],r['arm'],r['correct'],r['n'],r['invalid']]for r in readcsv('control_scores')])
    p('## Paired cases')
    p('The values below are numbers of checkpoints that got both variants correct. Select a pair to load it in the viewer.')
    twins=readcsv('pairs')
    lines=[]
    for pair in sorted(set(r['pair']for r in twins)):
        s=[r for r in twins if r['pair']==pair];a=s[0]['a'];b=s[0]['b']
        shift=round(1000*np.linalg.norm(np.array(labels[a]['start_y'])-labels[b]['start_y']))
        lines.append([f'[{pair}](Study.html?clip={a})',a+' + '+b,labels[a]['changed'],shift,*[sum(int(r['both'])for r in s if r['arm']==m)for m in arms]])
    table(['Pair','Clips','Changed','mm',*names],lines)
    Path('Tables.md').write_text('\n\n'.join(parts),encoding='utf8')
if __name__=='__main__':main()
