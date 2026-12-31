"""Build a self-contained evidence explorer from scored logs and the frozen image bundle."""
from score import *
import base64,zipfile
from html import escape
def load(f):return list(csv.DictReader(Path(f+'.csv').open(encoding='utf-8-sig')))
def table(header,rows):
    head=''.join('<th>'+h+'</th>' for h in header.split('|'))
    return '<div class="scroll"><table><thead><tr>'+head+'</tr></thead><tbody>'+''.join(('<tr class="tot">' if values[0]=='All models' else '<tr>')+''.join('<td>'+str(x)+'</td>' for x in values)+'</tr>' for values in rows)+'</tbody></table></div>'
models={'gpt':'GPT-5.4 mini','claude':'Claude Sonnet 4.6','gemini':'Gemini 3.5 Flash-Lite','qwen25':'Qwen2.5-VL 3B','qwen3':'Qwen3-VL 2B','smol':'SmolVLM2 2.2B','muse':'Muse Glimmer 1.5 30B','combined':'All models'}
s={(r['model'],r['subset'],r['arm']):r for r in load('scores')}
ch={(r['model'],r['subset'],r['base'],r['arm']):r for r in load('changes')}
tags=[k for k in models if (k,'all','direct') in s]
z='combined'
def val(a,col='correct',g='all',t=z):return int(s[t,g,a][col])
def frac(a,g='all',t=z):return str(val(a,'correct',g,t))+'/'+str(val(a,'n',g,t))
def pct(a,g='all',t=z):return f"{100*val(a,'correct',g,t)/val(a,'n',g,t):.1f}%"
def delta(b,a,g='all',t=z):
    c=ch[t,g,b,a]
    return f"{float(c['delta_pp']):+.1f}"
def rate(a,g='all',t=z):return pct(a,g,t)+' · '+frac(a,g,t)
def cells(arms,t):return [val(a,t=t) for a in arms.split()]
def contrastrow(name,b,a,g='all'):
    x=ch[z,g,b,a]
    return [name,x['gained'],x['lost'],delta(b,a,g),f"{float(x['lo_pp']):+.1f} to {float(x['hi_pp']):+.1f}"]
def compare(sets):
    return table('Change|Gained|Lost|Δ pp|95% interval, pp',[contrastrow(*r) for r in sets])
def sub(names):
    return table('Subset|Items|Direct|Uniform|First pass|Adaptive|With note|Retry',[[name,val('direct','n',g,tags[0])]+[frac(a,g) for a in ['direct','uniform','proposal','adaptive','guide','wide_first']] for g,name in names])
v={}
v['lead']='Adaptive windows scored 44.6% against 45.7% for evenly spaced views. A second look after abstention reached 50.0%, with 12 newly correct answers and 9 new mistakes.'
v['cards']=''.join(f'<div><b>{label}</b><strong>{pct(a)}</strong><small>{frac(a)} correct · {val(a,"abstain")} abstentions</small></div>' for label,a in [('Original 16 views','direct'),('Uniform 32 views','uniform'),('Adaptive 32 views','adaptive')])
v['chart']=''.join(f'<div class="bar"><span>{name}</span><div class="track"><div class="fill" style="width:{pct(a)}"></div></div><b>{pct(a)}</b></div>' for name,a in [('Prior memory','old_memory'),('Fresh direct','direct'),('Uniform 32','uniform'),('First pass','proposal'),('Adaptive','adaptive'),('Adaptive with note','guide'),('Uniform then retry','wide_first')])
v['main']=f"""Relative to the fresh 16-view baseline, using adaptive windows changed accuracy by {delta('direct','adaptive')} percentage points. Against an equal number of evenly spaced views, the change was {delta('uniform','adaptive')} points. The latter comparison tests whether it helps to concentrate the same number of answer views around a predicted event. The uncertainty interval spans zero. Uniform coverage is the simpler one-pass choice. The retry policy is exploratory and can use two answer calls."""
v['models']=table('Answer model|Direct|Uniform|First pass|Adaptive|With note|Δ pp vs uniform',[[models[t],*cells('direct uniform proposal adaptive guide',t),delta('uniform','adaptive',t=t)] for t in tags])
v['subsets']=sub([('before','Before'),('after','After'),('NExT-QA','NExT-QA'),('Video-MME','Video-MME'),('TN','NExT-QA · TN')])
v['changes']=compare([('Direct → uniform','direct','uniform'),('Direct → adaptive','direct','adaptive'),('Uniform → adaptive','uniform','adaptive'),('First pass → adaptive','proposal','adaptive'),('Adaptive → with note','adaptive','guide'),('Forced uniform → forced adaptive','forced_uniform','forced_adaptive')])
v['prior']=table('Answer model|Earlier direct|Fresh direct|Earlier memory|Earlier focus|Adaptive',[[models[t],*cells('old_direct direct old_memory old_focus adaptive',t)] for t in tags])
v['drift']=f"""The fresh direct run reuses the previous boards, prompts and nominal model settings. {ch[z,'all','old_direct','direct']['prediction_changes']} predictions changed on the rerun. The earlier memory and focus scores used a timeline of captions and 16 views. Comparing them with adaptive changes more than one factor."""
v['verification']=sub([('visible','Verifier · visible'),('partial','Verifier · partial'),('window_changed','Window changed'),('same_window','Window identical'),('supported','Review · supported'),('unclear','Review · unclear')])
v['verification']+=compare([('First pass → adaptive · changed windows','proposal','adaptive','window_changed'),('First pass → adaptive · identical windows','proposal','adaptive','same_window')])
v['audit']='The verifier moved 32 of 39 visual estimates, yielding 24 changed input windows after rounding and clipping. The 16 unchanged windows include the boundary case. Differences on identical inputs can reflect batch composition or variable model outputs. A separate visual inspection looked at five thumbnails centered on each proposed refinement. Of 26 matches rated visible, 14 were unclear on those thumbnails. This is a conservative diagnostic by the assistant, not independently annotated timing ground truth.'
def examples(i):
    rr=[r for r in load('cases') if r['id']==i]
    return 'Uniform got %d/%d correct and adaptive got %d/%d.'%(sum(r['uniform']==r['target'] for r in rr),len(rr),sum(r['adaptive']==r['target'] for r in rr),len(rr))
v['cases']=f"""<b>N084-8 · A short reaction.</b> The close-up shows a phone being raised and a child leaning forward. {examples('N084-8')}<br><br><b>M034-012-2 · Wrong person.</b> The full question asks about a student. The locator gets only “eating the banana in the video.” Uniform views 1–8 show the student, while the selected window centers on the later artist scene and omits the student. {examples('M034-012-2')}<br><br><b>N075-8 · Missing future evidence.</b> The verifier selected the last sample for picking up a ball. There was no later view from which to infer what happened next.<br><br><b>N014-8 · Visibility.</b> The child holds the green cup. Its release is hard to distinguish. The verifier marked the match partial, so retrieval widened the window."""
v['forced']=table('Model|Uniform|Adaptive|With note|Forced uniform|Forced adaptive|Forced note',[[models[t],*cells('uniform adaptive guide forced_uniform forced_adaptive forced_guide',t)] for t in tags])
def outcomes(policy):
    used=Counter(r['outcome'] for r in load('routing') if r['policy']==policy and int(r['consulted']))
    return [sum(used.values()),used['correct'],used['wrong'],used['abstain'],used['invalid']]
n,win,miss,skip,bad=outcomes('wide_first')
v['fallback']=f"""In an offline replay we kept every non-abstaining uniform answer. For the {n} abstentions we substituted the adaptive response from the same model. The result was {rate('wide_first')}. Those second looks yielded {win} correct answers, {miss} wrong choices, {skip} remaining abstentions and {bad} invalid replies."""
v['policy']=table('First → fallback|Second looks|Rescued|New wrong|Still abstained|Invalid on retry|Final score',[[name,*outcomes(a),rate(a)] for name,a in [('Uniform 32 → adaptive','wide_first'),('Adaptive → uniform 32','close_first'),('Direct 16 → uniform 32','retry_uniform'),('Direct 16 → adaptive','retry_adaptive')]])
v['tradeoff']=f"""A retry can only add correct answers under this scoring rule because abstention earns zero. Count the new wrong answers when deciding if a retry is worthwhile. The last two policies share the same initial answers and number of second looks. Using adaptive instead of uniform for that second look changed accuracy by {delta('retry_uniform','retry_adaptive')} points. An equal-cost second uniform run after a uniform abstention was not tested."""
v['routeModels']=table('Answer model|Uniform|Adaptive|Uniform → adaptive|Adaptive → uniform|Direct → uniform|Direct → adaptive',[[models[t],*cells('uniform adaptive wide_first close_first retry_uniform retry_adaptive',t)] for t in tags])
usage=load('usage')
v['method']='''<ol>
<li><b>Clips.</b> The source is the same shared strip-masked sample as the prior study. There are 36 NExT-QA questions from 32 clips and 4 Video-MME questions from 4 clips. The videos are silent inputs here. Two questions can share a clip. No controlled probes or synthetic scores are pooled into this test.</li>
<li><b>Restoration.</b> OpenCV samples 128 centers and uses the nearest visible strips up to 12 decoded frames on either side. Nearby centers can reuse pixels. Timings use the encoded clip. Uniform samples every fourth center. Direct uses the archived 16-view JPEG. Two sheets versus one change both resolution budget and layout.</li>
<li><b>Search.</b> GPT-5.4 mini sees a phrase extracted after the first before or after keyword, without the options or answer. Another call to the same model gets 16 larger views and the same phrase. The predicted event is placed near view 9 for after and view 24 for before when the clip permits. Uncertain matches use every second dense view. One explicit start reference skips the two GPT calls. A rejected match would default to uniform. None were rejected on the second pass.</li>
<li><b>Answering.</b> Each API or checkpoint answers independently. Direct and uniform have no learned locator. The adaptive answer model sees only the selected images and ordinary question unless a note is specified. Guided runs receive both a location hint and a brief description from the verifier. Scores include abstentions, truncated and invalid replies as misses. Gemini uses constrained letter output. Provider defaults, image preprocessing and quantization differ.</li>
<li><b>Interpretation.</b> All models share the same search results. Intervals use 5,000 draws and exclude generation variance and multiple-testing adjustments. The question set was previously inspected and the retry analysis was added after viewing hosted outcomes. Replicate on unseen clips before making deployment claims. This is an inference experiment with fixed weights.</li></ol>'''
v['method']+=f"""<p>{sum(int(x['calls']) for x in usage):,} new model calls including 78 shared search and verification calls. Estimated hosted API expense USD {sum(float(x['estimated_usd'] or 0) for x in usage):.2f}. Colab compute is separate. See README.md for exact settings and replay instructions.</p>"""
tr={r['key']:r for r in read('dense_trace')}
selection=indexed('selection')
inspection={x['id']:x for x in load('retrieval')}
questions=indexed('tasks');req={(r['id'],r['arm']):r['hashes'] for r in read('requests')}
truth=indexed('labels')
for i,x in questions.items():
    rec=inspection[i];trace=tr[x['key']];sel=selection[i]
    x.update(s=sel,pred={},target=truth[i]['target'],side=rec['views_on_requested_side'],review=rec['review'],comment=rec['comment'],length=trace['length']/trace['fps'],clocks=dict(sel['seconds'],direct=[int((j+.5)*trace['length']/16)/trace['fps'] for j in range(16)]),images={k:req[i,k] for k in ['direct','uniform','proposal','adaptive']})
for r in load('decisions'):
    questions[r['id']]['pred'].setdefault(r['model'],{})[r['arm']]=r['prediction']
imgs={}
with zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else '../Adaptive-inputs.zip') as zf:
    for h in sorted({h for vals in req.values() for h in vals}):
        b=zf.read('cache/'+h+'.jpg');assert hashlib.sha256(b).hexdigest()==h
        imgs[h]='data:image/jpeg;base64,'+base64.b64encode(b).decode()
v['data']=json.dumps(dict(models=models,tasks=questions,img=imgs),separators=(',',':')).replace('<','\\u003c')
html=Path('study.html.in').read_text('utf8')
for k,x in v.items():html=html.replace('@@'+k+'@@',x)
assert '@@' not in html
Path('Study.html').write_text(html,'utf8')

