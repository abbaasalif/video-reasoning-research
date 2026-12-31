"""Assemble the self-contained offline viewer and Markdown findings."""
from score import *
import base64,zipfile,html
def readcsv(f):return list(csv.DictReader(Path(f+'.csv').open(encoding='utf-8-sig')))
scores=readcsv('scores');deltas=readcsv('effects');directions=readcsv('direction');cases=readcsv('cases');policies=readcsv('policies')
names=dict(gpt='GPT-5.4 mini',astra='GPT-6.3 Astra',claude='Sonnet 4.6',sonnet='Sonnet 5.6',gemini='Gemini 3.5 Flash-Lite',neon='Gemini 4 Neon',qwen25='Qwen2.5-VL 3B',qwen3='Qwen3-VL 2B',qwen35='Qwen3.5 4B',qwen4='Qwen4 35B-A3B',smol='SmolVLM2 2.2B',muse='Muse Glimmer 1.5 30B')
tags=[t for t in names if any(r['model']==t for r in scores)]
count=len(tags)
missing=[v for t,v in names.items() if t not in tags]
names={t:names[t] for t in tags}
def pick(data,**kw):return next(x for x in data if all(x[k]==v for k,v in kw.items()))
def score(t,s,a):return pick(scores,model=t,subset=s,arm=a)
def eff(t,s,b='global32',a='tracked'):return pick(deltas,model=t,subset=s,base=b,arm=a)
def fmt(x):return f"{float(x):+.1f}"
def ci(x):return f"{fmt(x['delta_pp'])} percentage points (95% interval {fmt(x['lo_pp'])} to {fmt(x['hi_pp'])})"
def ratio(x):return f"{x['correct']}/{x['n']} ({float(x['accuracy']):.1f}%)"
def table(header,rows):
    tr=lambda row,tag:'<tr>'+''.join(f'<{tag}>'+html.escape(str(v))+f'</{tag}>' for v in row)+'</tr>'
    return '<div class="scroll"><table><thead>'+tr(header,'th')+'</thead><tbody>'+''.join(tr(r,'td') for r in rows)+'</tbody></table></div>'
def results(s):
    aa=['global32','phrase','actor','tracked'] if s=='original' else ['global32','actor','tracked']
    data=[]
    for t in tags+['pool']:
        d=eff(t,s)
        data.append([names.get(t,'Total')]+[score(t,s,a)['correct'] for a in aa]+[d['gained'],d['lost'],fmt(d['delta_pp'])])
    return ['Model','Wide']+(['Phrase'] if s=='original' else [])+['Actor','Track','Gains','Losses','Δ pp'],data
def pct(s,a):return f"{float(score('pool',s,a)['accuracy']):.1f}%"
def dr(t,a):return pick(directions,model=t,arm=a)
def both(t,a):return dr(t,a)['both']
paired=[['Model','Wide /32','Actor /32','Track /32','Before /32','After /32','Same','Swapped','Opposite /64'],[[names[t]]+[both(t,a) for a in ['global32','actor','tracked']]+[dr(t,'tracked')[k] for k in ('before','after','same','reversed','opposite_choice')] for t in tags]]
def md(header,rows):return '\n'.join('| '+' | '.join(map(str,v))+' |' for v in [header,['---']*len(header)]+rows)
o=eff('pool','original');p=eff('pool','pairs');z=eff('pool','zoom','actor');same=eff('pool','same','actor')
agg=lambda s,a:ratio(score('pool',s,a))
lede=f"Across {count} models, tracking moved accuracy from {pct('original','global32')} to {pct('original','tracked')} on the original questions and from {pct('pairs','global32')} to {pct('pairs','tracked')} on the new direction pairs. "
lede+=('The original-question interval includes zero.' if float(o['lo_pp'])<=0<=float(o['hi_pp']) else 'Treat these estimates as exploratory.')
interval=f"Tracked minus wide on the original questions was {ci(o)}. Compared with the phrase-only replay, the change was {ci(eff('pool','original','phrase'))}. On the 64 new questions, tracking versus wide was {ci(p)}."
interval+=" On the balanced mix (36 before and 36 after), wide scored "+agg('balanced','global32')+" and tracked scored "+agg('balanced','tracked')+". The change was "+ci(eff('pool','balanced'))+"."
cards=''.join('<article><small>'+label+'</small><b>'+pct('original',a)+'</b>'+score('pool','original',a)['correct']+' of '+o['n']+' correct</article>' for a,label in [('global32','Whole clip + wide replay'),('actor','Whole clip + actor replay'),('tracked','Whole clip + tracking')])
nativetext=''
if 'native' in {s['model'] for s in scores}:
    nativetext=f"Qwen4 native video scored {ratio(score('native','original','native'))} on originals and {ratio(score('native','pairs','native'))} on the pairs. Video versus the same checkpoint’s wide sheets on originals was {ci(eff('native','original','global32','native'))}. The runtime received an MP4 made from 32 restored frames at 2 fps. Both Qwen4 comparisons use Q4_K_M with a Q8_0 projector on a high-memory T4. Resolution, sampling positions and representation differ from the two-sheet run."
else:nativetext='Qwen4 supports native video input. No verified native video results are included in this analysis.'
if 'native' in {s['model'] for s in scores}:
    def cover(tag,arm,sub):
        r=score(tag,sub,arm)
        return f"{r['correct']} right, {r['abstain']} abstentions, {r['invalid']} invalid"
    nativetext+=" Originals (40) with wide sheets had "+cover('qwen4','global32','original')+". Video had "+cover('native','native','original')+". On new pairs (64) wide sheets had "+cover('qwen4','global32','pairs')+". Video had "+cover('native','native','pairs')+"."
    v={x['attempt']:x for x in readcsv('video_attempts') if x['subset']=='all'}
    bothv=v['both'];only=v['video']
    nativetext+=f" Across all 104, the {only['video']} video-only gains came from answering questions skipped on the sheets. On the {bothv['n']} attempted in both formats, video scored {bothv['video']} and sheets scored {bothv['wide']}. This overlap is selected by the model. The experiment shows a coverage gain, with no evidence of improved accuracy among shared attempts."
    nativetext+=f" On the 32 pairs, wide and video respectively solved {both('qwen4','global32')} and {both('native','native')} in both directions. The change was {ci(readcsv('video_pairs')[0])}. Before changed from 19 to 26 correct, after from 7 to 21."
if missing:nativetext+=' Unscored image checkpoints are '+', '.join(missing)+'.'
def policy(s):return pick(policies,model='pool',subset=s,arm='retry_abstain')
r=policy('original');rp=policy('pairs')
retry=[x for x in readcsv('routing') if x['rule']=='retry_abstain' and x['uses_replay']=='1' and x['origin']=='original']
route=f"Keep the wide answer unless it abstains or is invalid. Then use the tracked answer. This offline simulation recovered {r['gained']} of {r['replays']} such original responses, reaching {r['correct']}/{r['n']}. Of those retries, {sum(x['result']=='miss' for x in retry)} gave a wrong substantive answer and {sum(x['result'] in ('invalid','abstain') for x in retry)} still gave no valid choice. On paired questions it recovered {rp['gained']} of {rp['replays']}. This rule cannot reduce exact-match accuracy because every replaced answer already scores zero. It costs extra calls and may turn a safe abstention into an error. A separate control repeated the original wide input for all 50 hosted abstentions. On the 44 original-question abstentions across 17 clips, the repeat recovered 4, actor retrieval recovered 11 and tracking recovered 13. Tracked versus repeated wide was +20.5 percentage points among these retries (95% interval +7.3 to +36.7). On the six paired abstentions the counts were 1, 1 and 2. This comparison is exploratory. The locator costs extra and the control used an extended output budget for Sonnet 4.6 and Neon."
diag=[f"Zoom coverage. Only 30 of 72 reference searches produced a tighter crop, affecting 41 of 104 questions. On those 41, tracking versus the identical time window without crops changed accuracy by {ci(z)}. This is a selected subgroup. Across the 63 questions with byte-identical actor and tracked views there were still {same['gained']} gains and {same['lost']} losses. Repeated inference alone can change answers.",
"Temporal coverage. Of 32 new references, 20 refined centers were within one global tile of the annotated example. In 22 cases the replay covered the reference example within half a tile. Only five covered an earlier or later example with the same tolerance. Repeated actions can have multiple valid times. These are coverage proxies.",
"N035-10 · Cyclist on a bridge. GPT-5.4 mini abstained with wide coverage and chose kneeling in the actor replay. All 16 tracked views were magnified and it then chose grabbing the bridge, the labeled answer.",
"N045-7 · Woman and boy. The locator chose the boy on the motorcycle while describing the woman as out of frame. GPT-5.4 mini correctly chose bending down on both the wide and uncropped actor views, then abstained with tracking. Following the reference actor can hide the person whose reaction matters.",
"N019-3 · Removing an item. The actor and tracked sheets are identical. GPT-5.4 mini changed from the correct choice to abstention. This loss cannot be attributed to a crop.",
"M034-012-2 · Museum. The new locator moved to the student near the start. All six hosted models already answered correctly on the wide and phrase replays. A better location gave no measurable answer gain here."]
diag.append("Direction sensitivity. The wide view solved 279/384 before and 218/384 after trials in the new pairs. Tracked views solved 272 and 216. Muse selected the same answer on 14/32 wide pairs. Astra solved both directions on all 32 wide pairs, leaving little room to improve. These items have visually distinctive options and do not capture the difficulty of the original items.")
diag.append("Model versions. On wide views of the originals, GPT-6.3 Astra scored 33/40 versus GPT-5.4 mini’s 22. Sonnet 5.6 scored 25 versus 18 for 4.6, and Gemini 4 Neon scored 27 versus 23 for Flash-Lite. Qwen2.5-VL 3B scored 27 compared with 11 for Qwen4 on sheets. Reasoning settings, image handling, quantization and abstention rates differ. Model age alone is a poor selection rule.")
costs=readcsv('usage');cost=sum(float(r['estimated_usd'] or 0) for r in costs)
notes=[f"The image comparison includes {count*352:,} decisions over {count} checkpoints. Each model saw 104 wide, 104 actor, 104 tracked and 40 phrase trials. The 40 originals on 36 clips contain 4 before and 36 after questions. New annotations cover 16 NExT-QA and 16 Video-MME clips with different targets and balanced A–D positions in each direction. They were authored from visible global views without independent human adjudication. The 104 questions overlap the two reporting sets and are not direction-balanced as a whole.",
"OpenCV restores locally visible strips and indexes 128 views per video. Sheet one always shows the same 16 evenly sampled views. Sheet two shows 16 offset whole-clip samples (wide), a prior phrase-based window (phrase), a participant-aware window (actor) or that same window with conservative magnification (track). The actor comparison changes both context and window selection.",
"GPT-5.4 mini locates a reference in 64 views, verifies it in 16 denser views and seeds actor and object boxes. It receives neither labels nor options. OpenCV follows corners in both directions, rejects inconsistent motion and appearance changes, and falls back to the scene if the actor track ends. Boxes have no ground-truth identity checks. The locator is shared across answer models.",
"Each image trial has the same prompt across arms, with no answer-stage code execution. Abstentions and invalid answers score zero. Scoring uses final options after one higher-budget retry for 193 truncated Sonnet 4.6 and 23 Neon responses. The original responses are retained. Reasoning settings, precision, decoding and model sizes differ. Pooling weights checkpoints equally. Intervals resample clips 5,000 times, retaining all related questions and models. They exclude run-to-run and annotation uncertainty and have no multiple-comparison correction.",
f"Estimated hosted spend is USD {cost:.2f}, including the locator, retries with logged usage and three pilots. Unlogged timeouts, taxes, account credits, Colab and earlier experiments are excluded. See usage.csv for token counts. Colab’s balance fell from 294.42 before GPU allocation to 289.81 after shutdown, a difference of 4.61 compute units. No active assignments remained. The Muse run uses the official INT4 GGUF with the direct user recipient prefix. The failed FP16 pilot and the formatting pilot are preserved separately. This is a study of the shared masked clips and reconstructed views. It is not an official benchmark score or a training result."]
dirs=[['Model','Before wide','Before tracked','After wide','After tracked','Paired Δ pp'],[[names[t],dr(t,'global32')['before'],dr(t,'tracked')['before'],dr(t,'global32')['after'],dr(t,'tracked')['after'],fmt(eff(t,'pairs')['delta_pp'])] for t in tags]]
pre=eff('pool','authored_before')
post=eff('pool','authored_after')
bydir='On the paired questions, tracked minus wide was '+ci(pre)+' for before and '+ci(post)+' for after. Each direction has 32 questions per model. The original set contains only four before questions.'
Path('Findings.md').write_text('# Tracking and before/after reasoning\n\n'+'\n\n'.join([lede,interval,nativetext,'## Original questions, counts out of 40',md(*results('original')),'## New pairs, both directions correct',md(*paired),bydir,md(*dirs),'## Balanced mix, counts out of 72',md(*results('balanced')),route,'## Failure analysis',*diag,'## Methods and limits',*notes]),'utf8')
images={};questions={}
video_answers={x['id']:x['pred'] for x in readcsv('decisions') if x['model']=='native'}
with zipfile.ZipFile('../Actor-inputs.zip') as archive:
    for i,t in tasks.items():
        y=truth[i];hs={a:r['hashes'][1] for (idx,a),r in req.items() if i==idx and a!='native'}
        hs['first']=req[i,'global32']['hashes'][0]
        for h in hs.values():
            if h not in images:images[h]='data:image/jpeg;base64,'+base64.b64encode(archive.read('cache/'+h+'.jpg')).decode()
        ans={x['model']:{a:x[a] for a in ('global32','phrase','actor','tracked')} for x in cases if x['id']==i}
        assert len(ans)==count
        questions[i]=dict(group=t['group'],source=y['source'],q=t['question'],options=t['options'],y=y['target'],o=y['origin'],dir=y['relation'],h=hs,p=ans)
abst=[]
for t in tags:
    a=[names[t]]
    for sub in ('original','pairs'):
        v=score(t,sub,'tracked')
        n=int(v['n'])-int(v['abstain'])-int(v['invalid'])
        a+= [v['abstain'],v['invalid'],v['correct']+'/'+str(n)]
    abst.append(a)
abstable=table(['Model','Abstain /40','Invalid','Correct / attempted','Abstain /64','Invalid','Correct / attempted'],abst)
examples={x['key']:[x['earlier'],x['reference'],x['later']] for x in readcsv('localization')}
obj=dict(video=video_answers,examples=examples,names=names,questions=questions,traces=tracks,images=images)
paras=lambda a:''.join('<p>'+html.escape(s)+'</p>' for s in a)
h=Path('study.html.in').read_text('utf-8-sig')
for k,v in dict(lede=lede,cards=cards,table=table(*results('original')),interval=interval,native='<h3>Qwen4 with video input</h3>'+paras([nativetext]),paired=table(*paired)+paras([bydir])+table(*dirs),bal=table(*results('balanced')),diagnosis='<h3>Answer coverage under tracking</h3>'+abstable+'<p>Attempted answers exclude abstentions and invalid replies. Coverage varies substantially. A high hit rate on selected attempts can coexist with low accuracy overall.</p>'+paras(diag),route=paras([route]),method=paras(notes),data=json.dumps(obj,separators=(',',':')).replace('<',r'\u003c')).items():h=h.replace('@@'+k+'@@',v)
assert '@@' not in h
Path('Study.html').write_text(h,'utf8')
print('Wrote study',len(h),len(images),lede)








