from score import *
import statistics
def build():
    summ=rows('scores');paired=rows('paired');clips=rows('clips');trials=rows('trials')
    assert len(trials)==2160 and set(r['model']for r in trials)==set(tags)
    data={(v['model'],v['family'],v['method']):v for v in summ}
    comp={(v['model'],v['family'],v['baseline']):v for v in paired}
    out=[]
    def put(s):out.append(s+'\n')
    def table(h,values):
        put('| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(map(str,v))+' |'for v in values))
    names=['Uniform','Raw','Previous','Short','Persistent']
    label={'all':'All models','hosted':'Hosted','open':'Open weights',**models}
    def fmt(x):return f'{float(x):+.1f}' if float(x) else '0.0'
    def contrast(c):return [c.get('gained',c.get('gains')),c.get('lost',c.get('losses')),fmt(c['delta']),fmt(c['low'])+' to '+fmt(c['high'])]
    def row(m='all',f='all'):
        return [label[m] if f=='all'else f.title(),data[m,f,arms[0]]['n'],*[data[m,f,a]['correct'] for a in arms],*contrast(comp[m,f,'previous'])]
    headers=['Trials per arm',*names,'Gained','Lost','Δ pp','95% interval']
    put('# Results on 36 real videos')
    put('[Findings](Findings.md) · [Evidence viewer](Study.html) · [Methods](Methods.md) · [Every answer](trials.csv)')
    put('Each method column counts correct answers. Changes compare Persistent against Previous unless another comparator is named. Intervals are in percentage points. The 36 clips are the sampling units. Within a row, the same clips and checkpoints are used in all conditions.')
    table(['Model',*headers],[row(k)for k in label])
    put('## Accuracy and secondary comparisons')
    table(['Condition','Overall','Hosted','Open weights','Gained','Lost','Δ pp','95% interval'],[[name,*[str(data[m,'all',a]['accuracy'])+'%'for m in ('all','hosted','open')],*(contrast(comp['all','all',a])if a!=arms[-1]else ['—']*4)]for name,a in zip(names,arms)])
    put('## Transfer by question tag')
    put('Six distinct clips per tag. Labels overlap across tasks. Selection used one tag per question.')
    for k in ['all','hosted','open']:
        put('### '+label[k])
        table(['Tag',*headers],[row(k,f)for f in families])
    put('## Camera subgroups')
    sub=rows('subgroups')
    table(['Models','Camera',*headers],[[label[r['group']],r['camera'],r['n'],*[r[a]for a in arms],*contrast(r)]for r in sub if r['group'] in ('all','open','hosted')and r['baseline']=='previous'])
    put('## Where each checkpoint failed')
    put('Cells show errors out of six for Persistent. Persistent errors include invalid responses. The last column counts clips where this checkpoint missed under every condition.')
    table(['Model',*[f.title()for f in families],'Invalid','Always wrong'],[[models[t],*[6-int(data[t,f,'persistent']['correct'])for f in families],data[t,'all','persistent']['invalid'],sum(not any(int(r['correct'])for r in trials if r['model']==t and r['clip']==k)for k in labels)]for t in tags])
    put('## Every recording')
    put('Click an ID for the exact evidence, replays and predictions. Sorted by persistent score, then by net change. The last column counts exact frame indices shared by Persistent and Previous.')
    table(['Clip','Tag','Camera',*names,'Gain','Loss','Overlap /12'],[['['+r['clip']+'](Study.html#'+r['clip']+')',r['family'],r['camera'],*[r[a]for a in arms],r['gains'],r['losses'],r['overlap_previous']]for r in sorted(clips,key=lambda r:(int(r['persistent']),int(r['delta'])))])
    put('## Sensitivity')
    clean=[r for r in clips if r['clip']!='r01']
    line=lambda x:[sum(int(r[a])for r in x) for a in arms]
    total=line(clean)
    put('Excluding r01, which has a three-frame metadata discrepancy, gives '+str(total[-1])+' vs '+str(total[2])+' correct out of 420, a change of '+fmt(100*(total[-1]-total[2])/420)+' points. This exclusion is a sensitivity check only.')
    put('The official cup-game filter missed visible glass shuffles in r00 and r28. The following post-hoc checks leave the locked primary panel intact. The last row drops the entire object-permanence tag.')
    table(['Removed clips','Trials per arm',*names,'Δ pp'],[[r['removed'],r['answers'],*[r[a]for a in arms],fmt(r['delta'])]for r in rows('sensitivity')])
    table(['Removed tag','Trials per arm',*names,'Δ pp'],[[r['omitted'],r['n'],*[r[a]for a in arms],fmt(r['delta_pp'])]for r in rows('excluded')if r['group']=='all'])
    table(['Models','Cases','Same answer across five','Changed vs previous','A','B','C'],[[label[r['group']],*[r[x]for x in ['n','same','changed_previous','A','B','C']]]for r in rows('stability')])
    put('A, B and C count predictions in the persistent arm. Each correct position occurs twelve times per checkpoint. Response stability can reflect strong visual evidence, prompt priors or persistent mistakes.')
    put('## How much of the action was sampled?')
    put('Selected frames inside each of 227 official action intervals in 33 clips. Short is under one second, medium is one to under three seconds, long is at least three seconds. Intervals are pooled and may overlap.')
    table(['Length','Policy','Intervals','Missed','One frame','Two or more','Hit rate'],[[r['bin'],names[arms.index(r['method'])],r['events'],r['zero'],r['one'],r['multiple'],r['coverage']+'%']for r in rows('coverage') if r['camera']=='all'])
    put('## Region detection and identity continuity')
    put('Links are consecutive annotation instants with the same reference object. Coverage requires matched boxes at both ends. The last two columns divide the count with retained IDs by covered links and by all links, respectively. Box rows supply shuffled annotated boxes. No such information was used for QA.')
    table(['Camera','Tracker','Boxes matched','Links','Covered','ID retained','Conditional','Overall'],[[r['camera'],r['mode'],r['matches']+'/'+r['boxes'],r['links'],r['covered'],r['same'],r['conditional']+'%',r['overall']+'%']for r in rows('tracking_summary')if not r['mode'].startswith('gap')])
    put('### One missing observation with supplied boxes')
    table(['Camera','Method','Bridges','Recovered','Rate'],[[r['camera'],r['mode'],r['gaps'],r['recovered'],r['gap_pct']+'%']for r in rows('tracking_summary')if r['mode'].startswith('gap')])
    put('### Additional dense tracking checks')
    put('These exploratory controls all use the same automatically proposed boxes. Nearest matches by center with camera compensation. Clockless assigns every update 120 ms. Uncorrected suppresses camera compensation for identity assignment only. None changes the frozen QA trials.')
    table(['Tracker','Links','Covered','Retained','Conditional','Overall'],[[r['mode'],r['links'],r['covered'],r['same'],*[f"{100*int(r['same'])/int(r[x]):.2f}%"for x in ('covered','links')]]for r in rows('dense_summary')if not r['mode'].startswith('boxes')])
    put('### Where links broke')
    put('Elapsed groups split at 600 ms. Miss means missing at least one box. Same sample means two annotations were compared to the same observation. Stable counts retained IDs on different samples. First + gap means the earlier ID was new and the next annotation followed more than 600 ms later. In the supplied-box stream these failures are forced expirations. In dense tracking, intervening observations can refresh the ID. For the remaining breaks we first count assignments of the old ID to a different proposal, then changes to an existing ID or a new ID. An intervening change is possible when comparing dense tracks at sparse times.')
    table(['Policy','Time','Links','Miss','Same sample','Stable','First + gap','Reassigned','Other ID','New ID'],[x.values()for x in rows('id_error_summary')])
    put('## Recorded checkpoints')
    table(['Label','Identifier','Quantization','Revision or API'],[[models[t],r['model'],r.get('quant','provider'),r.get('revision','API')] for t in tags for r in [records(Path('runs',t+'.jsonl'))[0]]])
    put('Full evidence, response metadata, evaluation definitions and scripts are listed in the [reproduction guide](README.md).')
    Path('Tables.md').write_text('\n'.join(out),encoding='utf8')
if __name__=='__main__':build()
