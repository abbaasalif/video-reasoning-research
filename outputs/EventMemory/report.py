"""Compile an offline report with per-item evidence."""
import csv,zipfile,base64
from trial import *
from memory import tasks
def table(header,rows):
    th=''.join('<th>'+h+'</th>' for h in header.split('|'))
    body=''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)
    return '<div class="scroll"><table><thead><tr>'+th+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def load(f):return list(csv.DictReader(Path(f+'.csv').open(encoding='utf-8-sig')))
models={'gpt':'GPT-5.4 mini','claude':'Claude Sonnet 4.6','gemini':'Gemini 3.5 Flash-Lite','qwen25':'Qwen2.5-VL 3B','qwen3':'Qwen3-VL 2B','smol':'SmolVLM2 2.2B','muse':'Muse Glimmer 1.5 30B','combined':'All models'}
S={(r['model'],r['subset'],r['arm']):r for r in load('scores')+load('forced/scores')}
C={(r['model'],r['subset'],r['base'],r['arm']):r for r in load('changes')+load('forced/changes')}
tags=[t for t in models if (t,'all','direct') in S]
def count(t,g,a):
    x=S[t,g,a];return x['correct']+'/'+x['n']
def pct(t,g,a):return f"{float(S[t,g,a]['accuracy']):.1f}%"
def change(t,g,a='memory',base='direct'):
    r=C[t,g,base,a]
    return f"{float(r['delta_pp']):+.1f} [{float(r['lo_pp']):+.1f}, {float(r['hi_pp']):+.1f}]"
def gain(t,g):
    r=C[t,g,'direct','memory']
    return '+'+r['gained']+' / −'+r['lost']
def val(g,a,key):return S['combined',g,a][key]
def counts(t,g,arms='direct memory'):
    return [count(t,g,a) for a in arms.split()]
v={}
z='combined'
v['lead']='A timeline helps when two visible scenes must be ordered. On the original before and after questions, the same notes reduce accuracy overall.'
v['cards']=''
for g,label,a in [('events','Original event questions','memory'),('pairs','Both directions correct','memory'),('pairs','With numeric comparison','compare')]:
    v['cards']+=f"""<div class="card"><b>{label}</b><span class="big">{pct(z,g,'direct')} → {pct(z,g,a)}</span><span class="note">Direct {count(z,g,'direct')} · {'Ordered memory' if a=='memory' else 'Comparison + fallback'} {count(z,g,a)}</span></div>"""
v['summary']='Use an explicit time comparison when the reference event and both alternatives can be located. For questions about actions and reactions, keep the image as the default. The next experiment should sample more closely around a verified event and test that change on unseen clips.'
from plot import forest
v['summary']+='</p>'+forest(tags,models,C)+'<p class="note">The paired test scores each pair once. Original event accuracy scores each question separately.'
v['real']=table('Answer model|Direct|Memory|Focus|Reverse|Gains / losses|Δ pp [95% interval]',[[models[t],*counts(t,'events','direct memory focus reverse'),gain(t,'events'),change(t,'events')] for t in tags])
v['realnote']=f"Across the original event questions, abstentions changed from {val('events','direct','abstain')} to {val('events','memory','abstain')} with memory. Invalid outputs changed from {val('events','direct','invalid')} to {val('events','memory','invalid')}. The difference between ordered and reversed notes was {change(z,'events','memory','reverse')} percentage points. A gain against bad ordering alone cannot establish a gain over the image."
v['dir']=table('Answer model|Before direct|Before memory|Before focus|After direct|After memory|After focus',[[models[t],*counts(t,'before','direct memory focus'),*counts(t,'after','direct memory focus')] for t in tags])
v['all']=table('Answer model|NExT-QA direct|NExT-QA memory|Video-MME direct|Video-MME memory|All direct|All memory|Δ pp [95% interval]',[[models[t],*counts(t,'NExT-QA'),*counts(t,'Video-MME'),*counts(t,'all'),change(t,'all')] for t in tags])
v['all']+=f"<p>Video-MME changed by {change(z,'Video-MME')} percentage points. The interval spans zero. On its four explicit event questions, the totals were {count(z,'M-events','direct')} direct and {count(z,'M-events','memory')} with notes. On NExT-QA, the corresponding event scores were {count(z,'N-events','direct')} and {count(z,'N-events','memory')}.</p>"
v['types']=table('Model|NExT-QA TN direct|TN memory|MME temporal direct|MME temporal memory|Event abstain direct|Event abstain memory|Invalid direct / memory¹',[[models[t],*counts(t,'N-TN'),*counts(t,'M-temporal'),S[t,'events','direct']['abstain'],S[t,'events','memory']['abstain'],S[t,'all','direct']['invalid']+' / '+S[t,'all','memory']['invalid']] for t in tags])+'<p class="note">TN is the 31-item NExT-QA next-event category. Video-MME temporal includes 6 Temporal Perception and 4 Temporal Reasoning items. ¹ Invalid counts use all 219 original questions.</p>'
v['pairs']=table('Model|Direct|Memory|Focus|Reverse|Compare|Memory Δ pp [95% interval]',[[models[t],*counts(t,'pairs','direct memory focus reverse compare'),change(t,'pairs')] for t in tags])
v['pairnote']=f"Reversing the captions changed the pair success rate from {pct(z,'pairs','memory')} to {pct(z,'pairs','reverse')}. A focused prompt gives the model estimated view numbers for the anchor and both candidates. The comparison column executes the ordering rule in Python. Its change against direct viewing was {change(z,'pairs','compare')} percentage points."
look={x['id']:x for x in records(Path('retrieval.jsonl'))}
probes=[x for x in load('pairs') if x['method']=='numeric' and x['model']=='gpt']
assert len(probes)==sum(int(x['hit']) for x in probes)==12
v['calc']='On 12 of 16 clips, the two estimated choices fell on opposite sides of the estimated pivot. A smaller number means earlier and a larger one means later. The rule got all 12 pairs right, independently of the answering model. It deferred to each model’s ordered-memory answers on the other four. These 12 shared successes are a single retrieval result repeated across model rows. Some estimated positions were imprecise even when the final ordering was correct.'
v['examples']='''<p><b>Visible sequence · M024-013-3.</b> The bottle instructions show food dye at view 9, oil at 11 and glue on the cork at 12. GPT initially chose food dye. Its ordered response correctly chose glue, and reversing the notes brought back the error.</p>
<p><b>Missing action · N014-8.</b> A child holds a green object and later lies down. The captions call the object a cup and then a toy. The lookup found no throw. Claude answered correctly from the board but abstained with the notes.</p>
<p><b>Misplaced anchor · N057-8.</b> “The start of the video” matched view 16, leaving no following view. The reusable CLI now treats explicit clip boundaries separately. The archived scores retain the original mistake.</p>
<p><b>Incomplete search.</b> Of 40 event questions, 15 returned no anchor and one had no neighbor in the requested direction. The remaining 24 have candidate windows. A returned window can still be wrong. For example, N093-4 asks about the start and retrieved view 14.</p>'''
fail=[r for r in load('failure_modes') if r['arm']=='memory']
tot=fail[-1]
lost=sum(int(tot[k]) for k in ('lost_to_abstention','lost_to_wrong','lost_to_invalid'))
v['examples']+=f"<p>Of the {lost} previously correct responses lost with ordered notes, {tot['lost_to_abstention']} became abstentions. Memory rescued {tot['newly_correct']} other answers. The change in willingness to answer accounts for much of the drop.</p>"
v['examples']+='<h3>Where ordered memory lost an initially correct answer</h3><p>Losses count questions that the model answered correctly from the board alone. The final three columns classify failures on the separate 16-pair test.</p>'
v['examples']+=table('Model|Newly correct|Lost to abstention|Lost to wrong choice|Lost to invalid reply|Same letter twice|Both inverted|Pair invalid',[[models[r['model']]]+[r[k] for k in ('newly_correct','lost_to_abstention','lost_to_wrong','lost_to_invalid','same_choice','both_reversed','pair_invalid')] for r in fail])
v['forced']=table('Model|Forced direct|Forced focus|Pointer only|Focus Δ pp [95% interval]|Pointer Δ pp [95% interval]',[[models[t],*counts(t,'events','forced_direct forced_focus pointer'),change(t,'events','forced_focus','forced_direct'),change(t,'events','pointer','forced_direct')] for t in tags])
v['fnotes']=f"The three hosted models together went from 81/120 forced direct to 76/120 with focused memory. Across all models the corresponding scores were {count(z,'events','forced_direct')} and {count(z,'events','forced_focus')}. This diagnostic changes the choice set and encourages guessing. The forced and abstention-enabled scores measure different behavior."
v['claude']=table('Claude limit|Direct|Memory|Focus|Reverse|Invalid replies across conditions',[[str(n)+' tokens · '+label,*[next(r[key] for r in load('sensitivity') if r['subset']==group and r['limit']==str(n) and r['arm']==a) for a in ('direct','memory','focus','reverse')],sum(int(r['invalid']) for r in load('sensitivity') if r['subset']==group and r['limit']==str(n))] for group,label,key in [('events','correct / 40','correct'),('probes','pairs / 16','both')] for n in (128,512)])
v['cnote']='Extra tokens rescued incomplete answers on the controlled pairs. The 40 original-question totals were unchanged for every condition. The main comparison keeps the original 128-token limit.'
usage=load('usage')+load('forced/usage')+load('extended/usage')
v['method']='''<ol>
<li><b>Restore the input.</b> OpenCV samples 16 evenly spaced centers. Each missing strip uses its nearest locally visible sample within a maximum radius of 12 decoded frames. No sound is supplied. Each answer sees a single numbered 896 × 576 JPEG. Residual strips and frame blending can hide short actions.</li>
<li><b>Write once per clip.</b> GPT‑5.4 mini describes each view without the question, choices or labels. Ordered memory adds these observations and their times to the same image. The board stays chronological in the reversed-caption control. Direct answers use no captions.</li>
<li><b>Find the reference.</b> A separate text-only GPT call matches each search phrase to one of 16 captions in randomized order or returns no match. It sees no original slot IDs or answer key. For original items, focus adds a hint for up to four neighboring views on the requested side. For paired probes the two alternatives are located in separate calls.</li>
<li><b>Measure.</b> Every source question has a single fixed answer. Invalid and abstaining responses earn zero. Paired changes use 5,000 bootstrap draws of whole clips with replacement. The same resampled clip carries all its questions and all models together. Intervals describe sampling variation across these clips only. They exclude run-to-run variation, selection effects and uncertainty in manual labels. There is no adjustment for multiple comparisons.</li></ol>
<p>The original set covers 117 questions from 90 NExT-QA clips and 102 from 34 Video-MME clips. These are the matched shared files, a subset of each benchmark. The <a href="https://arxiv.org/pdf/2602.11244#page=24">paper’s page 24</a> introduces the Sequential Mosaic Test. It divides a static image into four parts whose union recovers the whole. Our moving subjects and sparse observations can leave gaps. These results measure the effect of adding event notes to restored views. They are separate from the published mosaic scores.</p>
<p>The three hosted APIs and four open checkpoints use their own image processors and generation settings. Gemini has a constrained answer alphabet. Claude and GPT use text generation. The two Qwens and SmolVLM2 use FP16 on T4. Muse uses NF4 on L4. Read README.md for sampling, model versions, cost assumptions and replication. See scores.csv and changes.csv for complete tables, and cases.csv for original event and probe decisions.</p>'''
v['method']+=f"<p>{sum(int(r['calls']) for r in usage):,} logged model responses, including caption writing, lookup and follow-ups. Estimated hosted cost USD {sum(float(r['estimated_usd'] or 0) for r in usage):.2f}. Colab compute is separate.</p>"
qs={x['id']:dict(question=x['question'],options=x['options'],key=x['key'],r=look.get(x['id']),a={}) for x in tasks()}
for row in load('decisions')+load('forced/decisions'):
    x=qs[row['id']];x.update(target=row['target'],kind=row['kind'])
    x['a'].setdefault(row['model'],{})[row['arm']]=row['prediction']
mem={}
with zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else '../Event-inputs.zip') as file:
    for r in records(Path('memory.jsonl')):
        key=r['key'];image=file.read(f'cache/{key}/local.jpg')
        assert hashlib.sha256(image).hexdigest()==r['hashes'][0]
        mem[key]=dict(events=r['events'],img='data:image/jpeg;base64,'+base64.b64encode(image).decode())
v['data']=json.dumps(dict(models=models,tasks=qs,mem=mem),separators=(',',':')).replace('<','\\u003c')
html=Path('study.html.in').read_text('utf8')
for k,x in v.items():html=html.replace('@@'+k+'@@',x)
assert '@@' not in html
Path('Study.html').write_text(html,encoding='utf8')
