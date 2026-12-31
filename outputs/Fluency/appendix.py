"""Generate the numerical appendix from the archived trial summaries."""
from pathlib import Path
from functools import lru_cache
from panel import read,load

TAGS={'qwen':'Qwen','smol':'SmolVLM2'}
FIELDS={'start':'Start','end':'Finish','length':'Duration','count':'Count','all':'All four'}
METHODS={'independent':'Separate','conditional':'Prefix','joint':'Joint','followup':'Reminder','direct':'Direct ID'}
END={'answer_ok':'Both IDs','exact':'Both rules'}
REPLIES={'restricted':'Restricted words','tie':'Reversed tie priority','free':'Full word replies','sentence':'English sentences','last':'Question last'}
@lru_cache(None)
def get(name):return read(name+'.csv')
def select(name,**filters):return [r for r in get(name)if all(str(v)==r[k]for k,v in filters.items())]
def one(name,**filters):
    a=select(name,**filters)
    if len(a)!=1:raise LookupError((name,filters,len(a)))
    return a[0]
def counts(v,n):return f'{int(v):,}/{int(n):,}'
def pct(v,n):return f'{100*int(v)/int(n):.1f}%'
def pp(v):
    x=float(v)
    if abs(x)<.005:return '0.00'
    return f'{x:+.2f}'.replace('-','−')
def ci(r):return f"{pp(r['delta_pp'])} [{pp(r['lo'])}, {pp(r['hi'])}]"
def pval(p):
    x=float(p)
    return f'{x:.4f}'if x>=.001 else '<0.001'
def trend(r,strict=False):
    return f"{r['strict_independent']} → {r['strict_conditional']}"if strict else f"{r['independent']} → {r['conditional']}"
def primary(tag,metric):
    return one('primary',reader=tag,endpoint=metric)
def score(tag,m,q='start',medium='matched',prefix=''):
    return one(prefix+'scores',reader=tag,method=m,field=q,family='natural',media=medium,parser='main')
def table(head,rows,left=1):
    a=[head.split('|')]
    a.append(['---']*left+['---:']*(len(a[0])-left))
    a.extend(rows)
    assert len(a)>2 and all(len(r)==len(a[0])for r in a)
    return '\n'.join('| '+' | '.join(map(str,r))+' |'for r in a)
def strat(r):return str(r['before'])+' → '+str(r['after'])
def block():
    yield '# E39 results and controls'
    yield '[Read the findings](Findings.md) · [Worked example](reading.md) · [Inspect individual recordings](Explore.html)'
    yield ('All main comparisons use 160 test recordings with the same 15 images and verified action table. Each **pair** asks both opposite questions under identical conditions. A **rule pair** requires two correct operations. An **ID pair** requires two correct event IDs, including those reached using the wrong operation. **Strict** requires every applicable pair on that recording. A change is prefix minus separate, in percentage points, unless labeled otherwise. Brackets give individual 95% intervals.')
    yield '## Four primary comparisons'
    rows=[]
    for tag,name in TAGS.items():
        for e,label in END.items():
            r=primary(tag,e)
            rows.append([name,label,counts(r['before'],960),counts(r['after'],960),f"{r['fixed']} / {r['lost']}",ci(r),pval(r['holm'])])
    yield table('Reader|Measure|Separate|Prefix|Fixed / lost|Change [95% interval]|Adjusted p',rows,2)
    yield ('There are 960 pairs per method, from three wordings and two playback directions on each recording. We resampled whole recordings within eight groups 20,000 times using seed 390639. The paired sign tests use the distribution of possible sign flips of the recording-level differences. The four p values use the Holm correction. A material result needs at least five points in magnitude, an interval excluding zero and adjusted p below .05. Other comparisons are descriptive. [Registered plan](protocol.md) · [Counts and p values](primary.csv) · [Recording-level changes](by_video.csv)')
    out=[]
    for tag,name in TAGS.items():
        for e,label in END.items():
            r=primary(tag,e)
            s=one('secondary',reader=tag,comparison='consistency',field='start',endpoint=e)
            out.append([name,label,r['videos_up'],r['videos_down'],160-int(r['videos_up'])-int(r['videos_down']),strat(s),ci(s)])
    yield table('Reader|Measure|Gained|Lost|Same count|Strict passes of 160|Strict change',out,2)
    yield 'Gained and lost count recordings where the number of passing pairs changed. A recording can gain pairs and still miss one of the six versions.'
    checks=[('dev_copy','Copy the given rule on development'),('test_copy','Copy the given rule on test'),('both_primary','Both primary gains are material'),('both_strict','Neither strict score drops'),('all_subgroups','Both gains hold on each required subgroup'),('overall','Both gains hold across all four quantities'),('other_fields','No other quantity loses five points or more'),('adopt','Use the prefix as the default')]
    yield table('Decision requirement|Qwen|SmolVLM2',[[desc]+['Pass' if one('decision',reader=tag)[key]=='True'else 'Fail'for tag in TAGS]for key,desc in checks])
    yield 'The required subgroups are each wording, each playback and cases where first-start and final-finish order disagree. Development copying requires 90% for separate, prefix and joint. The main test copying requirement covers separate and prefix. The [decision](decision.csv) is fixed for the original response format. The second format cannot replace it.'
    yield '## What happens when the rule is supplied?'
    yield ('Development has 128 individual copy requests per method per candidate style. The highest-ranked style for each reader was frozen before test generation. The test has 2,560 individual copy requests per method. These count correct operations with the answer explicitly given in the request. A rule can be grammatically valid but wrong. The additional style uses the same development and evaluation panels.')
    copy=[]
    for sub,style in [('','Original'),('robust/','Question last')]:
        for tag,name in TAGS.items():
            kind=load(sub+'selection.json')['chosen'][tag]
            for m in ('independent','conditional','joint'):
                d=one(sub+'dev_scores',reader=tag,method=m,style=kind)
                t=one(sub+'test_copy',reader=tag,method=m)if sub else one('singles',reader=tag,method=m,family='copy',media='matched',field='all')
                copy.append([name,style,METHODS[m],counts(d['exact'],128),counts(t['valid'],2560),counts(t['exact'],2560),pct(t['exact'],2560)])
    yield table('Reader|Format|Method|Dev correct|Test readable|Test correct|Correct',copy,3)
    yield ('Qwen’s additional format moves the original response instruction before the question. SmolVLM2’s additional format lists the permitted English phrases and also places the question last. Every token is still available. The original and additional selection screens tested two and four candidate formats respectively. [Two formats](dev_scores.csv) · [Four additional formats](robust/dev_scores.csv) · [Extra copy results](robust/test_copy.csv)')
    yield '## Where the methods succeed'
    for tag,name in TAGS.items():
        yield '### '+name+' with the verified log and matching frames'
        rows=[]
        for q,label in FIELDS.items():
            for m,how in METHODS.items():
                r=score(tag,m,q)
                rows.append([label,how,r['n'],r['valid'],r['exact']or'—',r['accidental']or'—',r['answer_ok'],pct(r['answer_ok'],r['n']),r['strict_answer_ok']])
        yield table('Quantity|Method|Pairs|Readable|Exact|Right IDs only|Both IDs|ID rate|Strict IDs of 160',rows,2)
    yield ('“Right IDs only” counts pairs in which a wrong calculation still produced both correct event IDs. For direct replies the calculation is hidden. In the “All four” rows, strict ID success requires all 48 answers. Other rows require all 12 answers for that quantity. [All scores](scores.csv) · [Raw pair decisions](pairs.csv.gz) · [Example links](examples.csv)')
    yield '## Did the effect depend on how the answer was requested?'
    yield ('Here we keep the two E38 wordings, both playbacks and the same recordings. Each row counts 640 start pairs. The first three Qwen rows read different scores from the same prompts and token records. With restricted words we use the best legal token and resolve exact ties using list order. With full word replies we read complete model text. The sentence format also changes the table headings and the instructions.')
    rows=[]
    for tag,name in TAGS.items():
        for kind,desc in REPLIES.items():
            if tag=='smol'and kind not in ('sentence','last'):continue
            def collect(e):return one('formats',reader=tag,field='start',endpoint=e,setting=kind,wordings='old')
            a,b,z=map(collect,['exact','answer_ok','valid'])
            rows.append([name,desc,trend(z),trend(a),trend(b),ci(b),trend(b,True)])
    yield table('Reader|Format|Readable|Exact rules|ID pairs|ID change|Strict IDs of 160',rows,2)
    yield ('All arrows go from separate to prefix. Strict success here covers the four old versions per recording. The original E38 material used different recordings with a different mix of pairs. Its primary tie convention gave 500 → 628 correct start ID pairs out of 1,024. Applying the new group weights to the old answers gives 50.08% → 62.73%. This reweighting only uses prior results. [Historical comparison](historical.csv) · [Matched formats](formats.csv)')
    diffs=[]
    for tag,name in TAGS.items():
        for u,v in [('restricted','free'),('free','sentence'),('sentence','last')]:
            if tag=='smol'and u!='sentence':continue
            parts=[one('gain_changes',reader=tag,wordings='old',field='start',endpoint=e,earlier=u,later=v)for e in ['exact','answer_ok']]
            diffs.append([name,REPLIES[u]+' to '+REPLIES[v],*map(ci,parts)])
    yield table('Reader|Change in format|Change in rule gain|Change in ID gain',diffs,2)
    yield 'The entries subtract the gain in the first format from the gain in the second. Every recording stays together for this calculation. SmolVLM2 changes both grammar and instruction placement. [Descriptive analysis](comparison.md) · [Full changes](gain_changes.csv)'
    yield '### Question last with all three wordings'
    more=[]
    for tag,name in TAGS.items():
        for q,lab in FIELDS.items():
            a,b=[one('robust/comparisons',reader=tag,field=q,endpoint=e,strict=0,alternative='conditional')for e in ('exact','answer_ok')]
            c=one('robust/comparisons',reader=tag,field=q,endpoint='answer_ok',strict=1,alternative='conditional')
            joint=score(tag,'joint',q,prefix='robust/')
            more.append([name,lab,a['n'],strat(a),ci(a),strat(b),ci(b),strat(c),joint['answer_ok']])
    yield table('Reader|Quantity|Pairs|Rules|Rule change|IDs|ID change|Strict IDs|Joint IDs',more,2)
    yield 'Strict IDs are counts of recordings out of 160. The last column counts pairs for the one-call joint method. [Supplemental comparisons](robust/comparisons.csv) · [Subgroups](robust/splits.csv) · [All supplemental scores](robust/scores.csv)'
    yield '## Wording, reversal and conflicts'
    splits=[('wording','short','Short'),('wording','alternate','Alternate'),('wording','new','New'),('play','forward','Forward'),('play','reverse','Reversed'),('end','+','Orders agree'),('end','-','Orders conflict')]
    rows=[]
    for tag,name in TAGS.items():
        for cut,value,label in splits:
            a,b=[one('splits',reader=tag,split=cut,value=value,endpoint=e)for e in ('exact','answer_ok')]
            rows.append([name,label,a['n'],strat(a),ci(a),strat(b),ci(b)])
    yield table('Reader|Start subset|Pairs|Rule pairs|Rule change|ID pairs|ID change',rows,2)
    yield ('These groups overlap. “Orders conflict” means that the first action to begin is the last action to finish. In that group, confusing finish order with start order reverses the correct answer. Half the recordings have this property. [All subgroup results](splits.csv)')
    qrows=[]
    for tag,name in TAGS.items():
        for method in ['independent','conditional']:
            for op in ['min','max']:
                r=one('polarity',reader=tag,media='matched',method=method,wording='short',field='start',op=op)
                qrows.append([name,METHODS[method],'Earlier'if op=='min'else'Later',r['n'],*[r.get('reads_'+f,'0')for f in ('start','end','length','count','none')],r['exact'],r['yes']])
    yield table('Reader|Method|Short question|Single items|Start|Finish|Duration|Count|No field|Exact|Right ID',qrows,3)
    yield ('This table counts individual earlier and later questions. The column and comparison can fail separately. For example a reader might choose the start column but the smaller value on a later question. [Single-question breakdown](polarity.csv) · [Changes of column](changes.csv)')
    yield '### Which part of the calculation went wrong?'
    rows=[]
    for tag,name in TAGS.items():
        for m in ('independent','conditional','joint','followup'):
            t=one('singles',reader=tag,method=m,field='start',family='natural',media='matched')
            rows.append([name,METHODS[m],t['questions'],t['exact'],t['wrong_field_only'],t['wrong_op_only'],t['both_wrong'],t['malformed'],t['cap']])
    yield table('Reader|Method|Questions|Exact|Wrong column|Wrong comparison|Both wrong|Unparsed|Capped',rows,2)
    yield ('The three wrong-operation categories are mutually exclusive. All counts are individual start questions. A response that runs out of tokens fails regardless of the words it contains. [Full single-item scores](singles.csv) · [Raw reply counts](raw_format.csv)')
    rows=[]
    for tag,name in TAGS.items():
        for m in ('independent','conditional','joint','followup'):
            r,q=[one('substitutions',reader=tag,field='start',method=m,replaced=v)for v in ['comparison','quantity']]
            rows.append([name,METHODS[m],r['baseline'],r['after'],q['after']])
    yield table('Reader|Method|Original IDs|Give correct comparison|Give correct column',rows,2)
    yield ('This error analysis replaces one predicted component with its known value and recomputes the result out of 960 pairs. It leaves the other component unchanged, including any failure to produce it. It cannot establish the effect of giving new information in the prompt. [Component substitutions](substitutions.csv)')
    rows=[]
    for tag,name in TAGS.items():
        for q in ('start','all'):
            t=one('prefix',reader=tag,media='matched',family='natural',field=q)
            rows.append([name,FIELDS[q],t['n'],t['same_field'],t['changed_field'],t['either_invalid'],t['both_right']])
    yield table('Reader|Quantity|Questions|Same column|Changed column|Unusable branch|Both correct columns',rows,2)
    yield ('We compared both prefills under the same joint request. Only the column is considered here. The requested column should be unchanged by swapping smaller and larger. The primary comparison uses just the model’s own branch. [Prefix sensitivity](prefix.csv)')
    yield '### What did the reader do with “larger”?'
    yield ('This additional description was motivated by the first Qwen result. We examined all 960 later-start questions per reader. Separate and prefix share the comparison choice. The last five columns count only the cases in which the model actually chose the correct comparison, larger. We never choose a different branch to improve the score.')
    rows=[]
    for tag,name in TAGS.items():
        for phase,description in [('main','Original'),('extra','Question last')]:
            parts=select('prefix_choices',reader=tag,format=phase,task='questions',subset='selected',target='start',
                         comparison='max',wording='any')
            d={r['prefix']:r for r in parts}
            chosen=[int(d.get(g,{}).get('n',0))for g in ('max','min')]
            values=[int(d.get('max',{}).get(h,0))for h in ('start','end','length','count','unreadable')]
            assert sum(values)==chosen[0] and sum(chosen)<=960
            rows.append([name,description,*chosen,960-sum(chosen),*values])
    yield table('Reader|Format|Larger|Smaller|No choice|Start|Finish|Duration|Count|No column',rows,2)
    yield ('A reader can correctly choose the larger number and still use duration. It can also select the wrong comparison before the second request. The subset column in the [full table](prefix_choices.csv) distinguishes the actual choices from diagnostic alternatives. [Common raw replies](common_replies.csv) · [Paired component errors](component_pairs.csv)')
    yield from more_tables()


def more_tables():
    yield '## Does the visual evidence matter?'
    yield ('With the correct measurements in the log, the model can choose the calculation from the wording alone. The executor already has both numbers. The image controls use identical user text. “Other” gives the same number of images from another recording where neither target action is listed. The log-only condition changes input length. Direct answers without the log test visual evidence separately.')
    rows=[]
    for tag,name in TAGS.items():
        for media,meaning in [('matched','Log + matching'),('other','Log + other'),('text','Log alone'),('bare','Matching only'),('wrong','Other only'),('names','Names only')]:
            direct=score(tag,'direct',medium=media)
            if media in ('matched','other','text'):
                a,b=[score(tag,m,medium=media) for m in ('independent','conditional')]
                x,y=[str(a[c])+' → '+str(b[c])for c in ['exact','answer_ok']]
            else:x=y='—'
            rows.append([name,meaning,x,y,direct['valid'],direct['answer_ok'],direct['strict_answer_ok']])
    yield table('Reader|Evidence|Rules|IDs|Direct readable|Direct IDs|Direct strict of 160',rows,2)
    yield 'All pair columns here use 960 start pairs. Arrows compare separate choices with the model’s own prefix. The two action names are supplied even without a table.'
    directs=[]
    for tag,name in TAGS.items():
        for start,end,desc in [('wrong','bare','Matching versus unrelated frames'),('names','bare','Matching frames versus names'),('bare','matched','Add the verified log')]:
            r=one('secondary',reader=tag,comparison='direct',base=start,alternative=end,field='start')
            s=one('secondary',reader=tag,comparison='direct',base=start,alternative=end,field='all')
            directs.append([name,desc,strat(r),ci(r),strat(s),ci(s)])
    yield table('Reader|Change to direct request|Start pairs|Change|All pairs|Change',directs,2)
    yield ('The first two contrasts have no log on either side. The third retains the matching frames and exposes the table. Intervals with reassigned images condition on the single donor assignment. The 3,840 all-quantity pairs reuse the same 160 recordings. [Other contrasts](secondary.csv)')
    rows=[]
    for tag,name in TAGS.items():
        for media,desc in [('bare','Matching only'),('wrong','Other only'),('names','Names only'),('matched','Log + matching')]:
            a,b=[one('reversal',reader=tag,media=media,wording='all',field='start',required=z)for z in ['change','same']]
            rows.append([name,desc,counts(a['switched'],a['n']),counts(a['both_ids_right'],a['n']),counts(b['switched'],b['n']),counts(b['both_ids_right'],b['n'])])
    yield table('Reader|Direct request|Must change, switched|Both right|Must stay, switched|Both right',rows,2)
    yield ('For this table only, a row pairs forward and reversed playback of the same question. Reversal turns the final finish into the first start. The correct ID can stay the same when one action begins first and finishes last. Switching by itself does not demonstrate correctness. Reversal without a log or pictures leaves text-identical requests. [Reversal results](reversal.csv) · [Repeated names](name_repeats.csv)')
    yield '## Does the reader keep the same rule?'
    yield ('This follow-up uses existing answers. We added it after seeing the first Qwen results. Keep the two IDs, numbers, correct answer and requested operation fixed. Change the wording, the images or the response instruction. A model can change its reasoning without changing the winning ID. It can also repeat a wrong operation consistently.')
    rows=[]
    for tag,name in TAGS.items():
        for m in ('independent','conditional'):
            for key,change in [('swap','Swap images'),('remove','Remove images'),('wording','Rephrase'),('format','Question last')]:
                a=one('stability',reader=tag,method=m,quantity='start',op='either',change=key)
                rows.append([name,METHODS[m],change,a['both_readable'],a['same_correct'],a['same_wrong'],a['different_rule'],a['different_id']])
    yield table('Reader|Method|Change|Both readable|Same right rule|Same wrong rule|Changed rule|Changed ID',rows,3)
    yield ('Each row compares 1,920 versions of **single** start questions on the same 160 recordings. Both readable equals the next three columns combined. An ID change requires a rule change. A missing response counts in neither category. Rephrasing compares all three pairs of wordings. The other rows compare one change per wording. These comparisons overlap. Qwen’s final row per method moves the same instruction before the question. SmolVLM2 also changes the reply options. Changes can include numerical effects from batching. [Full counts](stability.csv) · [Paired examples](stability_examples.csv) · [Code](stability.py)')
    yield '## How much could response handling explain?'
    sets=[]
    for t,name in TAGS.items():
        for sub,scope in [('', 'Original'),('robust/','Question last')]:
            for k,lab in END.items():
                r=one(sub+'missing',reader=t,field='start',endpoint=k)
                seen=pp(r['paired_valid_pp'])if r['paired_valid_pp']else'—'
                span='['+pp(r['lower_if_resolved'])+', '+pp(r['upper_if_resolved'])+']'
                sets.append([name,scope,lab,counts(r['valid_both'],960),pp(r['observed_pp']),seen,span])
    yield table('Reader|Format|Endpoint|Both readable|Full change|Readable change|If gaps resolved',sets,3)
    yield ('The full score counts unreadable replies as failures. Restricting to both-readable pairs changes the population and can favor either method. The last column is a logical range, separate from sampling uncertainty. It varies unparsed components over all allowed meanings, preserving each valid component and the shared comparison. With an unreadable first step the optimistic bound even allows a continuation that could not be selected at deployment. [Original bounds](missing.csv) · [Other format](robust/missing.csv) · [Code](missing.py)')
    rows=[]
    for tag,name in TAGS.items():
        for e,desc in END.items():
            a=primary(tag,e)
            b=one('secondary',reader=tag,field='start',endpoint=e,comparison='strict_syntax')
            rows.append([name,desc,strat(a),strat(b),ci(b)])
    yield table('Reader|Start pairs|Main parser|Stricter syntax|Stricter change',rows,2)
    yield 'The stricter parser enforces the requested sentence opening and response structure after normalizing case, punctuation and spacing. Both parsers require a complete reply. [Parsing code](responses.py) · [Unrestricted replies on old prompts](legacy_format.csv)'
    yield '## Do exclusions change the result?'
    rows=[]
    for tag,name in TAGS.items():
        for k,desc in END.items():
            d={v['check']:v for v in select('sensitivity',reader=tag,endpoint=k)}
            values=[]
            for key,want in [('timing',5),('similar',3),('union',8),('equal_cells',0)]:
                assert int(d[key]['excluded'])==want
                values.append(pp(d[key]['delta_pp']))
            rows.append([name,desc,pp(primary(tag,k)['delta_pp']),*values])
    yield table('Reader|Start pairs|All|Drop 5 timing|Drop 3 similar|Drop all 8|Equal weights',rows,2)
    yield ('All numbers in this table are percentage point changes. Five recordings have one- or two-frame mismatches in reported length but no change in the correct winners. Three look similar to earlier settings. The alternative weighting gives each of the eight sampling groups equal influence. The smallest groups contain four recordings apiece. [Before inference](screen.md) · [Sensitivity](sensitivity.csv)')
    yield '## Compute and experimental accounting'
    u=[]
    for tag,name in TAGS.items():
        for m,desc in METHODS.items():
            b=one('budgets',reader=tag,media='matched',family='natural',method=m)
            u.append([name,desc,b['questions'],*[f'{float(b["mean_"+col]):.2f}'for col in ('calls','input_tokens','output_tokens')]])
    yield table('Reader|Method|Questions|Calls per question|Input tokens|Generated tokens',u,2)
    yield ('These means describe the scored path. An unusable first answer ends the prefix and reminder paths early. Unused alternatives are excluded from the method budgets and included in the runtime accounting below. Token totals include image tokens in the input and any stopping token in the output. Tokenizers and image processors differ between readers. [Budget table](budgets.csv)')
    rows=[]
    for r in get('runtime'):
        stage=('Original' if r['run']=='primary'else 'Question last')+(' dev'if r['split']=='dev'else ' test')
        a,b=[sum(int(r[t+k])for t in ['step1_','step2_'])for k in ['top','checks']]
        rows.append([TAGS[r['reader']],stage,f"{int(r['replies']):,}",r['capped'],r['visual_tokens'],f"{float(r['runtime_seconds'])/60:.1f}",f"{float(r['peak_allocated_GB']):.2f}",counts(a,b)])
    yield table('Reader|Run|Saved replies|Capped|Image tokens|Minutes|Peak GB|Top token checks',rows,2)
    yield ('The Colab L4 run collected 404,480 primary test replies, 102,400 additional test replies and 7,680 development replies. This includes both continuation branches. Each reader was frozen. Runtimes refer to the saved reader processes. They exclude provisioning, file transfers, the earlier dependency error and local scoring. The first two sampled token positions compare shared causal prefix inference with full single-sequence passes. The highest logit can change under BF16 arithmetic. These checks cover a subset of prompts. [Runtime records](runtime.csv) · [Exact prompt checks](input_checks.json) · [Reproduce](README.md)')
    yield '### Where did the top token change?'
    mismatches=[c for c in get('batch_checks') if c['same_top']=='0']
    yield table('Reader|Run|Split|Recording|Slot|Step|Evidence|Prompt|Part|Used',[
        [TAGS[c['reader']],c['run'],c['split'],c['id'],c['slot'],int(c['step'])+1,c['media'],c['wording']+' '+c['field'],c['part'],'Yes'if int(c['consumed'])else 'No']
        for c in mismatches],4)
    yield ('The table lists every mismatch in the sampled checks. Slot numbers start at zero. Steps here start at one. “Used” means that the token position occurs in the recorded generation, which can include an end token. “Text” indicates the table alone. The check compares next-token predictions on the same prefix. It does not provide a complete alternative answer. No score was changed. [All sampled checks](batch_checks.csv) · [Reconstruction](provenance.py)')
    yield ('The additional data are separate takes from an existing public validation archive. They can share people and settings with earlier work. The timing checks verify the published annotations and arithmetic without a new human judgment of every event. The experiment cannot establish which recordings appeared during model pretraining, performance on another dataset or the need for architectural changes.')
if __name__=='__main__':
    t='\n\n'.join(block())+'\n'
    Path('Appendix.md').write_bytes(t.encode())
    print('Appendix',len(t.split()),'words including numeric cells')
