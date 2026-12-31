"""Build this study snapshot after running test_programs.py and analyze.py."""
from pathlib import Path
from html import escape
import csv, base64
C='claude-sonnet-4-6'
G='gemini-3.5-flash-lite'
names={G:'Gemini',C:'Claude'}
titles={G:'Gemini 3.5 Flash-Lite',C:'Claude Sonnet 4.6'}
def get(name):
    with open(name+'.csv',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
stats={(x['model'],x['arm']):x for x in get('summary')}
pred={(x['model'],x['id'],x['arm']):x for x in get('predictions')}
assert len(pred)==864 and all(x['n']=='32' for x in stats.values())
arms={'single':'First quadrant','video':'Four ordered PNGs','native_video':'Native AVI','reverse':'Reverse order','grid':'2 × 2 grid','repeat':'Full image repeated ×4','whole':'Original image','opencv':'OpenCV fusion','text_equal':'Matched text menu','api_equal':'Matched native tools','auto':'Native tools, optional','required':'Native tools, required','optional':'Original text menu','guided':'Text menu with hint'}
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+h+'</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def img(i,name):
    uri=base64.b64encode(Path('data',i,name+'.png').read_bytes()).decode()
    return '<img alt="'+i+' '+name+'" src="data:image/png;base64,'+uri+'">'
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Four frames, one scene • Direct API study</title><style>
*{box-sizing:border-box}body{margin:auto;max-width:1000px;padding:4vw;background:#faf9f5;color:#172f3b;font:16px/1.55 system-ui,sans-serif}a,.hit,b{color:#006960}a{text-underline-offset:3px}h1,h2{font-family:Georgia,serif;font-weight:500;line-height:1.08;letter-spacing:-.03em}h1{font-size:clamp(40px,6vw,70px);margin:16px 0}h2{font-size:34px;margin:45px 0 10px}p{max-width:78ch}small,.note{color:#49606c;font-size:14px}header{border-top:5px solid #006960;padding-top:14px;color:#006960;font-size:13px;font-weight:700;letter-spacing:.11em}.lead{font-size:20px;line-height:1.5}.alert{border-left:4px solid #b34b2f;padding:12px 18px;background:#faeee6;overflow-wrap:anywhere}.chart{padding:18px 0}.row{display:grid;grid-template-columns:minmax(115px,28%) 1fr 64px;align-items:center;gap:12px;margin:12px 0}.track{background:#e3e9e8;height:19px}.bar{height:100%;background:#00786a}.row:first-child .bar{background:#36546b}.row strong{text-align:right}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px;white-space:nowrap}td,th{padding:8px;text-align:right;border-bottom:1px solid #d0dcd9}td:first-child,th:first-child{text-align:left}th{color:#305165;background:#e7eeed}tr:hover{background:#eff4ed}details{border-top:1px solid #cbd4d6;padding:10px 0;break-inside:avoid}summary{cursor:pointer;font-weight:500}.frames{display:grid;grid-template-columns:repeat(4,1fr) 4% 1fr;align-items:center;text-align:center;gap:1%;padding:14px 0}.frames img{width:100%}.miss{color:#a43c1f}.hit{font-weight:bold}code{font-size:14px}footer{margin-top:40px;border-top:1px solid #52706f;padding-top:14px} @media print{body{background:white;font-size:12px}h2{break-after:avoid}table{font-size:10px}.scroll{overflow:visible}details:not([open]){display:none}}
</style><body>
"""
def example(i):
    s=pred[G,i,'video']
    def cell(m,a):
        r=pred.get((m,i,a))
        if r is None:return '—'
        return '<span class="'+('hit' if r['correct']=='1' else 'miss')+'">'+escape(r['prediction'])+'</span>'
    rows=[[names[m]]+[cell(m,a) for a in ['video','native_video','grid','opencv','text_equal','api_equal']]+[pred[m,i,'api_equal']['tool']] for m in [G,C]]
    return '<details '+('open' if i in ('M12','M30','M23') else '')+'><summary>'+i+' &nbsp; '+dict(word='Word',count='Separated',code='Invented',split='Crossing')[s['kind']]+' &nbsp; · &nbsp; Target <b>'+s['answer']+'</b></summary><div class="frames">'+''.join(img(i,str(n)) for n in range(4))+'<span>→</span>'+img(i,'opencv')+'</div>'+table(['Model','PNGs','AVI','Grid','Fused','Menu','Native','Choice'],rows)+'</details>'

def score(m,a):
    return stats[m,a]['hits']
def pilot_score(run,a):
    vals=[int(x['correct']) for x in pilot if x['run']==run and x['arm']==a]
    assert len(vals)==32
    return sum(vals)
def matrix(m,a):
    s=stats[m,a]
    return [arms[a],*[s[k] for k in ('word','code','count','split')],'<strong>'+s['hits']+'</strong>',s['strict'],s['relaxed']]
def dollars(q):
    return '$%.2f'%float(q['estimated_usd'])
pilot=get('pilot')+get('pilot_tools')
cost={x['model']:x for x in get('usage') if x['arm']=='total_scored_and_code'}
intro="""<header>CROSS-FRAME INTEGRATION &nbsp; / &nbsp; DIRECT APIs &nbsp; / &nbsp; 23 DEC 2026</header>
<h1>Four frames, one scene</h1>
<p class="lead">Gemini 3.5 Flash-Lite answered <b>11 of 32</b> questions from four masked images and <b>12 of 32</b> from the same frames in a video. Merging the visible pixels first raised the score to <b>30 of 32</b>. Letting Gemini select a tool for each task took it to <b>32 of 32</b> with the matched prompt.</p>
<p>Each scene contains either an eight-letter string or a set of red circles and blue squares. Each frame reveals a different quadrant. The test asks whether a model can combine evidence across frames, and whether it can choose a useful operation when given the option.</p>
<div class="chart"><div class="note"><b>● Gemini 3.5 Flash-Lite</b> &nbsp; <strong style="color:#36546b">● Claude Sonnet 4.6</strong> &nbsp; · &nbsp; Correct out of 32</div>"""
html+=intro
for a in ['video','grid','opencv','text_equal','api_equal']:
    lines=''
    for m,color in [(G,'#00786a'),(C,'#36546b')]:
        lines+=f'<div class="track" style="margin:3px 0;height:14px"><div class="bar" style="width:{100*int(score(m,a))/32}%;background:{color}"></div></div>'
    html+=f'<div class="row"><span>{arms[a]}</span><div>{lines}</div><strong style="line-height:1.15"><b>{score(G,a)}</b><br>{score(C,a)}</strong></div>'
html+='''</div><small>Paired questions, one scene per request. Each condition uses the pilot scoring rule. “Matched” holds the user prompt and images fixed across the two tool interfaces.</small>
<h2>Which evidence went missing?</h2>
<p>On ordered images Gemini read all eight familiar words, but only one invented string. It counted just two of the 16 shape scenes correctly. The AVI input recovered one extra answer, M12, without losing any. After fusion, all 16 strings and 14 shape counts were right.</p>
<p>Both models saw exactly the original pixels after OpenCV took the channelwise maximum across the four frames. Gemini missed the same two cases on the original and recovered images, M30 and M32. For M30 it gave different incorrect counts across requests. Perfect reconstruction still leaves a counting problem.</p>
'''
html+=table(['Input, Gemini','Words','Invented','Separated','Crossing','Total'],[matrix(G,a)[:6] for a in ['video','native_video','grid','opencv','whole']])
html+='''<p class="note">Each task column covers eight items. “Separated” keeps shapes inside quadrants. “Crossing” places shapes on the seams. All native videos were decoded locally and verified against the PNGs. Google reported 256 video tokens per clip versus 4,356 image tokens for the four PNGs. The model’s internal sampling and resizing are unobserved.</p>
<h2>Which tools did the models choose?</h2>
<p>With the matched text menu, Gemini requested fusion for all 16 reading tasks and connected components after fusion for all 16 counting tasks. Adding native function declarations left the score unchanged. It requested 28 operations through the API and four by name in text. Claude relied more on the interface, requesting fusion on zero reading tasks with the matched text menu and 15 with native functions available.</p>'''
html+=table(['Model','Interface','API calls¹','By name','Direct','Fuse','Count','Grid','Sum','Correct'],[[names[x['model']],arms[x['arm']],x['native'],x['text'],x['direct'],x['FUSE'],x['COMPONENTS'],x['GRID'],x['SUM'],score(x['model'],x['arm'])] for m in [G,C] for x in get('tools') if x['model']==m])
html+='''<p class="note">¹ Native operation requests. The other two paths were exact tool names returned as text or direct answers. Each operation supplied its result to a fresh tool-free call. Count uses known color thresholds and separated shapes. Sum counts each frame independently, so a shape can be counted twice. The matched user prompt lists all four operations. Optional and required native trials use a shorter prompt. The original and hinted text menus retain an answer-only instruction.</p>
<p>The shorter optional prompt scored 27/32 for Gemini. Four invented strings failed when Gemini answered directly. On M32 it selected Sum and returned 6,9 instead of 3,5. The tool ran as designed, but partial shapes were counted repeatedly. This is a selection error that a test of the fusion function alone would miss.</p>
<h2>How much did the interface add?</h2>'''
html+=table(['Model','Ordered PNGs','Fused','Text menu','Native available','Native − menu'],[[names[m],score(m,'video'),score(m,'opencv'),score(m,'text_equal'),score(m,'api_equal'),'%+d'%(int(score(m,'api_equal'))-int(score(m,'text_equal')))] for m in [G,C]]+[['GPT-5.4 mini · prior API',pilot_score('gpt','video'),pilot_score('gpt','opencv'),pilot_score('functions','text_equal'),pilot_score('functions','api_equal'),'+16']])
html+='''<p>In the paired Gemini trials, fusion fixed 19 cases and lost none versus ordered frames. Adding native functions to the matched menu changed no outcomes. Claude gained ten and lost two under that interface change, for eight more correct answers. Scoring correct strings embedded in prose reduces Claude’s net gain to five. The GPT observations come from the earlier pilot.</p>
<h2>All conditions</h2>
<p>“Pilot” accepts a normalized full response or the last standalone answer line of the requested form. “Strict” requires the entire normalized response. “Relaxed” adds a post hoc fallback for a final bold eight-letter suffix or a hyphenated final line. It never uses the target to choose an answer.</p>'''
for m in [G,C]:
    html+='<h3>'+titles[m]+'</h3>'+table(['Input or interface','Word','Invented','Separated','Crossing','Pilot','Strict','Relaxed'],[matrix(m,a) for a in arms if (m,a) in stats])
html+='''<p class="note">Each row covers the same 32 cases. The three score columns apply different parsers to the same outputs. M07, M17 and M19 contain the right letters for Claude under the matched native condition but fail the pilot format.</p>
<h2>Can the models write a robust function?</h2>
<p>Each model wrote a function with and without a hint about black pixels. We tested each reviewed function on the four original quadrants, interleaved vertical strips, a duplicated 32-pixel band, and a missing quadrant. A pass requires exact equality at every pixel.</p>'''
pr=get('program_scores')
html+=table(['Implementation','Quadrants','Strips','Overlap','Missing'],[[name]+[str(sum(int(x['exact']) for x in pr if x['program']==key and x['layout']==layout))+'/32' for layout in ['quad','strips','overlap','missing']] for key,name in [('gemini','Gemini, unassisted'),('gemini_guided','Gemini, guided'),('claude','Claude, unassisted'),('claude_guided','Claude, guided'),('max','OpenCV maximum')]])
html+='''<p>Both unassisted functions copied visible values. With the hint, Gemini used <code>np.maximum.reduce</code>, which handles duplicated observations. Claude chose <code>cv2.add</code>, which brightens repeated pixels. All 32 overlap tests exposed that failure. None of the implementations could recover pixels never shown. These are single code samples per prompt. The overlap test was added after the Claude run began.</p>
<h2>Earlier pilot for context</h2>'''
order=['whole','video','grid','opencv']
html+=table(['Run','Full','Frames or video','Grid','Fused'],[[titles[m]+' · API']+[score(m,a) for a in order] for m in [G,C]]+[[name]+[pilot_score(k,a) for a in order] for k,name in [('claude','Claude Sonnet 4.6 · CLI'),('gemini_web','Gemini Auto · web boards'),('gpt','GPT-5.4 mini · API'),('qwen','Qwen2.5-VL 3B · video'),('qwen3','Qwen3-VL 2B · video')]])
html+='''<p class="note">The first two rows use four ordered PNGs. The earlier CLI run included a timeout. Gemini Auto used compressed, grouped web boards. Qwen used native video. Input handling, sampling, model versions and reasoning settings differ across systems. These are descriptive comparisons.</p>
<h2>Inspect the 32 cases</h2>
<p>Expand a case to compare predictions with the four masked inputs and their reconstruction. M12 shows the video-only gain for Gemini. M23 illustrates a misread letter. M30 shows a residual counting error after fusion.</p>
<p class="note">Green bold entries match the target. A question mark marks a parsing failure. Menu and Native use the matched prompts. Choice is the selected operation in the Native column. Claude was tested with PNGs only.</p>'''
first=[12,23,30]
html+=''.join(example('M%02d'%i) for i in first+[k for k in range(1,33) if k not in first])
html+='''<h2>Protocol and cost</h2>
<p>This synthetic analogue of <a href="https://arxiv.org/pdf/2602.11244v2#page=24">REVEAL, Appendix B.3</a> tests the integration of complementary regions in a static 384 × 384 scene. Motion and real-world occlusion remain untested. The same 32 items were reused across conditions. Repeated fragments and count pairs limit independence. Scores describe this pilot.</p>
<p>Gemini used the <a href="https://ai.google.dev/api/generate-content">generateContent API</a>, default temperature and minimal thinking. The extra two-second FFV1 clips requested two frames per second. Claude used Messages at temperature zero without extended thinking. Both had a 2,048-token cap and completed all scored trials within it.</p>'''
html+=table(['Logged run','Trials + code','Requests','Input tokens','Output tokens','Est. USD'],[[names[m],cost[m]['records'],cost[m]['calls'],f"{int(cost[m]['input_tokens']):,}",f"{int(cost[m]['output_tokens']):,}",dollars(cost[m])] for m in (G,C)])
html+='''<p class="note">Each model completed 416 common trials and two code prompts. Gemini also completed the 32 AVI trials. The estimates use <a href="https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite">Gemini rates</a> with reported cache discounts and <a href="https://platform.claude.com/docs/en/about-claude/pricing">Claude rates</a>. Claude’s excluded 35-call preflight added about $0.11. Connectivity checks and unlogged requests are excluded.</p>
<footer><small>Archived with all prompts, responses, tool choices, source images, videos, paired statistics, program tests and reproduction scripts.</small></footer></body></html>'''
Path('API-study.html').write_text(html,encoding='utf8')
