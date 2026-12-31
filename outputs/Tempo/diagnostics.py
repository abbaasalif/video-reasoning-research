"""Descriptive error analysis. All results downstream of frozen policy and responses."""
from tables import *
def main():
    panel=[r['model']for r in read('inventory')if int(r['complete'])]
    indexed={(r['model'],r['id'],r['arm']):r for r in read('trials')if int(r['complete'])}
    ex=read('examples')
    guided={(r['model'],r['id']):r['segment']!='?'for r in read('plans')}
    questions=read('items')
    ids=[q['id'] for q in questions]
    assert len(ids)==128 and len(ex)==len(panel)*128
    diag=[];rows=[];doc=[]
    for key in ids:
        per=[r for r in ex if r['id']==key]
        ref=indexed[panel[0],key,'adapter']
        assert len(per)==len(panel) and all(indexed[m,key,'adapter']['hashes']==ref['hashes']for m in panel)
        assert len({indexed[m,key,a]['hashes']for m in panel for a in ['simulation']})==1
        right=lambda r,a:int(r[a]==r['key'])
        persistent=lambda r:int(r['right'])==0
        good=[r['model'] for r in per if int(r['right'])==7]
        bad=[r['model'] for r in per if persistent(r)]
        d=dict(id=key,key=ref['key'],all_seven_correct=len(good),all_seven_wrong=len(bad),polarized=int(bool(good and bad)),
               gains=sum(right(r,'adapter')and not right(r,'simulation')for r in per),
               losses=sum(right(r,'simulation')and not right(r,'adapter')for r in per),
               readers_always_right=' '.join(good),readers_always_wrong=' '.join(bad))
        for a in ['simulation','adapter']:
            d[a+'_correct']=sum(right(r,a)for r in per)
            d[a+'_hits']=indexed[panel[0],key,a]['hits']
            d[a+'_short_hits']=indexed[panel[0],key,a]['short_hits']
        diag.append(d)
    write('reader_spread',diag)
    for name,subset in [('All readers',panel),('Hosted',tags[:6]),('Open weights',tags[6:])]+[(titles[m],[m])for m in panel]:
        ls=[r for r in ex if r['model'] in subset]
        if not ls:continue
        still=[r for r in ls if not int(r['right'])]
        same=sum(len({r[a]for a in arms})==1 and r['adapter']!='?'for r in still)
        seven=[r for r in ls if int(r['right'])==7]
        base=sum(r['adapter']!=r['key']for r in ls)
        physics=sum(r['simulation']!=r['key']for r in ls)
        valid=[r for r in ls if guided[r['model'],r['id']]]
        def diff(t):return sum(int(r['adaptguide']==r['key'])-int(r['guided']==r['key'])for r in t)
        rows.append(dict(panel=name,n=len(ls),always_right=len(seven),variable=len(ls)-len(seven)-len(still),never=len(still),constant_valid_wrong=same,
                         adapter_errors=base,physics_errors=physics,only_other_methods_could_fix_adapter=base-len(still),valid_plans=len(valid),guided_gain_in_valid=diff(valid)))
    write('sensitivity',rows)
    add=doc.append
    add('# What changed when we changed the evidence?')
    add('[Findings](Findings.md) · [Inspect any question](Study.html) · [Illustrated cases](Examples.md)')
    add('These checks are descriptive. We chose them after the study design was frozen. The results cannot tell us which error a trained reader would fix.')
    add('## Errors that survive every selection')
    d=rows[0]
    add(f"""Of the **{d['adapter_errors']} errors** with the temporal adapter, **{d['never']}** also occurred under every other method. For the other **{d['adapter_errors']-d['never']}**, at least one alternative gave the correct answer. A selector would need to identify the useful alternative before seeing the answer. Some changes could be guesses or decoding variation.""")
    add(table(['Panel','Cases','Always right','Sometimes right','Never right','Same wrong letter on all seven'],[[r[k]for k in ['panel','n','always_right','variable','never','constant_valid_wrong']]for r in rows]))
    add(f"""On **{sum(r['polarized']for r in diag)} of 128 questions**, at least one reader was correct under all seven methods while another was wrong under all seven. All readers saw exactly the same JPEG sheets under each of the five unguided methods. The reader implementations can process those images at different resolutions. Accuracy differences may reflect training, image processing, answer priors or decoding. Correct answers are possible by chance.""")
    add('[Readers consistently right or wrong on each question](reader_spread.csv) · [Sensitivity by model](sensitivity.csv)')
    add('## Do additional action hits help?')
    stats=[]
    for col,title in [('hits','All intervals'),('short_hits','Up to one second')]:
        for delta,group in [(1,'More'),(0,'Same number'),(-1,'Fewer')]:
            sel=[r for r in diag if np.sign(int(r['adapter_'+col])-int(r['simulation_'+col]))==delta]
            n=len(sel)*len(panel)
            if not n:continue
            gains=sum(r['gains']for r in sel);loss=sum(r['losses']for r in sel)
            stats.append(dict(intervals=title,adapter_hits=group,recordings=len(sel)//2,decisions=n,fixes=gains,losses=loss,change_pp=point(100*(gains-loss)/n)))
    write('hit_changes',stats)
    add('An interval is hit when a selected frame lies inside it. We grouped clips by how the number of hits changed from the frozen physics selector to the temporal adapter. Each recording contributes two questions for each reader. The same number of hits can include different actions. Some actions have no bearing on the question.')
    add(table(['Intervals','Adapter hits vs frozen','Recordings','Decisions','Fixes','Losses','Change in points'],[r.values()for r in stats]))
    add('These groups are defined by the selected images. Differences between them cannot establish a causal effect of covering more intervals. [Counts](hit_changes.csv)')
    add('## What happens if we drop malformed answers?')
    add('The primary scores count every invalid response as wrong. Claude Sonnet 4.6 gave six answers the parser could not read. Qwen2.5-VL emitted an exclamation mark ten times despite the decoding constraint. Those outputs occurred on v46 and v51. The saved logs do not establish why this happened. We kept the original results. Here we exclude a pair when either answer is invalid.')
    valid_rows=[]
    for a,b in [('adapter','simulation'),('adapter','uniform'),('adapter','raw'),('adapter','permuted'),('adaptguide','guided')]:
        valid=[r for r in ex if '?'not in [r[a],r[b]]]
        fixes=sum(r[b]!=r['key']==r[a]for r in valid)
        losses=sum(r[b]==r['key']!=r[a]for r in valid)
        valid_rows.append(dict(test=a,reference=b,n=len(valid),fixes=fixes,losses=losses,delta=point(100*(fixes-losses)/len(valid))))
    write('valid_pairs',valid_rows)
    label=dict(zip(arms,names))
    add(table(['Method','Reference','Valid pairs','Fixes','Losses','Change in points'],[[label[r['test']],label[r['reference']],r['n'],r['fixes'],r['losses'],r['delta']]for r in valid_rows]))
    add('[Complete pair sensitivity check](valid_pairs.csv) · [Scored trials](trials.csv)')
    add('## How often does the reader pick each letter?')
    keyed=Counter(r['key']for r in questions)
    add('The published answer order is fixed. The key has '+', '.join(c+' correct '+str(keyed[c])+' times'for c in 'ABC')+'. Always choosing the most frequent letter would score '+pct(max(keyed.values()),len(ids))+'. That is a descriptive reference computed after seeing the key. A skewed letter distribution can reflect option content as well as a position preference. A randomized option-order test would separate them.')
    choices=[]
    for m in panel:
        sel=[r for r in ex if r['model']==m]
        for a in arms:
            ct=Counter(r[a]for r in sel)
            rates=[sum(r[a]==r['key']==c for r in sel)/keyed[c]for c in 'ABC']
            assert sum(ct.values())==128
            choices.append(dict(model=m,arm=a,A=ct['A'],B=ct['B'],C=ct['C'],invalid=ct['?'],accuracy=round(sum(r[a]==r['key']for r in sel)*100/128,2),equal_key_accuracy=round(100*np.mean(rates),2)))
    write('choice_counts',choices)
    add(table(['Temporal adapter','A','B','C','Invalid','Accuracy','Equal key weight'],[[titles[r['model']],r['A'],r['B'],r['C'],r['invalid'],str(r['accuracy'])+'%',str(r['equal_key_accuracy'])+'%']for r in choices if r['arm']=='adapter']))
    add('The last column gives equal weight to accuracy on A, B and C keys. [All answer frequencies](choice_counts.csv)')
    add('## Valid planning requests only')
    if d['valid_plans']:
        add(f"""Keeping only the **{d['valid_plans']} of {d['n']}** cases with valid segment requests, the guided adapter changed the number of correct answers by **{d['guided_gain_in_valid']:+d}** relative to guided physics ({point(100*d['guided_gain_in_valid']/d['valid_plans'])} points). The main analysis includes all requests and uses the original fallback. This sensitivity check changes which readers and questions contribute. No responses were reparsed.""")
    add('[All segment decisions](plans.csv) · [Per-model segment counts](segments.csv)')
    Path('Diagnostics.md').write_text('\n\n'.join(doc)+'\n',encoding='utf-8')
if __name__=='__main__':main()
