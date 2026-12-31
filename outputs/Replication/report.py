from benchmark import *
import csv,base64,html
from collections import Counter
def read(name):
    return list(csv.DictReader(open(name+'.csv',encoding='utf-8-sig')))
def load(tag):
    return list(map(json.loads,Path(tag+'.jsonl').read_text().splitlines()))
pred=read('predictions')
S={(r['run'],r['arm']):r for r in read('summary')}
P={(r['run'],r['alternative']):r for r in read('paired')}
names={'gpt':'GPT-5.4 mini','claude':'Claude Sonnet 4.6','qwen':'Qwen2.5-VL 3B','qwen3':'Qwen3-VL 2B','gemini_web':'Gemini Auto'}
def score(tag,a):
    x=S[tag,a]
    return x['hits']+'/'+x['n']
def table(headers,rows):
    return '<div class="overflow"><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def report():
    main=[];bytask=[]
    for k,v in names.items():
        p=P[k,'opencv'];t=P[k,'whole'];s=S[k,'video']
        main.append([v,{'qwen':'Native video','qwen3':'Native video','gemini_web':'Board video'}.get(k,'4 PNGs')]+[score(k,a) for a in ('whole','video','grid','opencv')]+[p['alternative_only']+' / '+p['baseline_only'],t['both']+'/'+str(int(t['both'])+int(t['alternative_only']))])
        bytask.append([v]+[s[a] for a in ('word','code','count','split')])
    out="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Four frames, one scene | Mosaic pilot</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142c38;background:#f6f7f4;font:16px/1.55 system-ui,Arial,sans-serif}main{max-width:1080px;margin:auto;padding:36px 28px 96px}header{background:#102c39;color:#fff}header main{padding-bottom:38px}h1{font-size:clamp(32px,5vw,56px);line-height:1.06;margin:24px 0 18px;letter-spacing:-.04em}h2{font-size:27px;letter-spacing:-.025em;line-height:1.18;margin:0 0 18px}h3{font-size:19px;margin:28px 0 8px}p{max-width:82ch;margin:8px 0 16px}header p{color:#dce9ea;font-size:18px}.k{font-weight:700;font-size:12px;letter-spacing:.11em;color:#206454;text-transform:uppercase}header .k{color:#88e4c8}a{color:#155d60}header a{color:#ade9de}.overflow{overflow:auto}table{border-collapse:collapse;width:100%;background:white;font-size:14px;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:11px 12px;border-bottom:1px solid #dbe3df;white-space:nowrap}th{color:#496068;font-size:13px;background:#ebf0ec}td:first-child,th:first-child{text-align:left;font-weight:650}section{margin:0 0 38px;border-bottom:1px solid #cad6d1;padding-bottom:30px}small,.note,figcaption{font-size:14px;color:#485f68}.note{margin-top:13px}strong{color:#076351}button,select{font:inherit;color:#173347;border:1px solid #98b3b3;background:white;padding:7px 12px;border-radius:5px;cursor:pointer}button:hover{background:#e3eee9}.row{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:10px 0}.frames{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:15px 0 10px}.frames img{width:100%;display:block}figure{margin:0}figcaption{font-size:12px;margin-top:6px}figure:last-child img{outline:3px solid #02866c;outline-offset:-3px}.bars{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;margin:18px 0 22px;font-size:15px}.track{background:#e4ebe8;height:18px}.fill{height:100%;background:#167961}.soft{background:#c36536}.win{color:#006950}.loss{color:#a3391d}code{background:#e1e9e6;padding:1px 4px}details{background:white;padding:15px;margin:10px 0}summary{font-weight:650;cursor:pointer}@media(max-width:650px){main{padding:24px 14px}.frames{gap:4px}figcaption{font-size:10px}.bars{font-size:13px}}@media print{body{background:white}header{color:#142c38;background:white}header p,header .k,header a{color:#234}table{font-size:11px}td,th{padding:5px}table,.frames,.bars{break-inside:avoid}button{display:none}}
</style><header><main><div class=k>Visual reasoning &nbsp; / &nbsp; Pilot 01 &nbsp; / &nbsp; 23 Dec 2026</div><h1>Four frames, one scene</h1><p>Can a model read a word or count shapes when each frame shows only one quadrant? Can it choose a tool that puts the pieces back together?</p><a href="https://arxiv.org/pdf/2602.11244v2#page=24">REVEAL · page 24 · Figure 12</a> &nbsp; / &nbsp; Independent synthetic study</main></header><main>
<section><div class=k>01 &nbsp; / &nbsp; Tool choice</div><h2>GPT selected the right operation when it could call a function</h2>
<p>The same user prompt named four operations in both conditions. With text alone, GPT-5.4 mini requested an operation on 5 of 32 cases. Registering the same operations as native functions produced 32 calls. The model chose image fusion for all 16 strings and fusion followed by connected-component counting for all 16 shape scenes.</p>
<div class=bars><span>Text menu</span><div class=track><div class="fill soft" style="width:50%"></div></div><b>16 / 32</b><span>Callable functions</span><div class=track><div class=fill style="width:100%"></div></div><b>32 / 32</b></div>
<p><strong>16 answers improved and none regressed.</strong> The functions include a specialized counter that assumes isolated red and blue objects. The score measures the complete system on these patterns. The model still received a second call to read the tool result. No ground truth was sent.</p>
<p class=note>Exploratory comparison added after an initial menu test. The function schemas add context beyond the shared user prompt. This pilot cannot show that the model learned a new visual skill.</p></section>
<section><div class=k>02 &nbsp; / &nbsp; Inspect the evidence</div><h2>Reconstruct a case</h2><div class=row><button id=prev aria-label="Previous example">←</button><select id=pick aria-label="Select a scene"></select><button id=next aria-label="Next example">→</button><b id=target></b></div>
<div class=frames id=frames></div><p class=note>Frames 1–4 are the model inputs. The last image takes a pixelwise maximum across frames. Because black is zero and each pixel appears exactly once, the result matches the source at every pixel.</p><div id=cases class=overflow></div><p class=note>Red marks an incorrect answer. A question mark indicates no valid answer in the expected format. Gemini saw each example inside an eight-cell board.</p></section>
<section><div class=k>03 &nbsp; / &nbsp; Paired performance</div><h2>Reconstruction helped some models more than others</h2>"""
    out+=table(['System','Sequence input','Whole','Sequence','2×2 grid','OpenCV','Gains / losses','Retained'],main)
    timeout=[x['id'] for x in pred if x['run']=='claude' and x['prediction']=='timeout']
    out+=f"""<p class=note><b>Completion matters.</b> Claude returned {32-len(timeout)} of 32 sequence answers at default effort. {', '.join(timeout)} reached a five-minute retry limit. The table counts correct answers per attempted case, including timeouts as unsuccessful. The separate low-effort check on M27 and M31 returned BUZENELY and BUZEDORU, misreading the initial P as B both times. It is excluded from the table.</p>"""
    out+="""<p class=note>Scores count correct cases. Gains and losses compare the OpenCV still with the sequence, paired by ID. Retained is the number correct in both the whole and sequence conditions, divided by the number correct on the whole image. This follows the paper’s temporal binding metric. Each row uses its own input pipeline. Compare conditions within rows.</p>
<h3>What did each model miss in the sequence?</h3>"""+table(['System','Words','Invented strings','Separate objects','Split objects'],bytask)
    out+=f"""<p>GPT got 7 of 8 words and none of the 16 counts from the ordered frames. Even with just the upper-left fragment it recovered four words. For M13 it returned BIRDBLUE for BLUEBIRD, a case where two readable pieces appeared in the wrong order.</p>
<p>Claude scored {score('claude','video')} on the four frames and {score('claude','opencv')} after fusion. Its responses sometimes included an explanation. The scorer takes the last standalone valid answer line. Strict whole-response scoring gives {sum(int(x['strict']) for x in pred if x['run']=='claude' and x['arm']=='video')} correct in the sequence condition. See the raw responses before interpreting the gap.</p>
<p><strong>Inference budgets differ.</strong> Claude’s median reported output was {np.median([x['usage']['output_tokens'] for x in load('claude') if x['arm']=='video']):g} tokens on ordered frames and {np.median([x['usage']['output_tokens'] for x in load('claude') if x['arm']=='opencv']):g} on fused stills. GPT had reasoning effort set to none and a 64-token output cap on the visual baseline. These conditions do not isolate an architecture effect.</p>
<p>Gemini ran in the web app’s Auto mode. Its sequence used compressed board videos and a different batching scheme from the single-case runs. The app did not expose the underlying checkpoint. Its results are an exploratory check.</p></section>"""
    trials=load('reasoning')
    capped=sum(x['output']=='[output limit]' for x in trials)
    out+=f"""<section><div class=k>Budget check &nbsp; / &nbsp; GPT-5.4 mini</div><h2>Did more reasoning help without tools?</h2>
<p>With the same four images and the same user prompts, medium reasoning produced a final answer on {len(trials)-capped} of {len(trials)} examples. It exhausted a 2,048-token limit on {capped}. Among the returned answers, {S['reasoning','video']['hits']} were correct. The no-reasoning baseline returned an answer for all 32 and got 12 right.</p>
<p class=note>Budget exhaustion measures completion failure. It does not tell us how well the model would do with unrestricted reasoning. The CSV reports success within budget and marks missing final answers invalid. This diagnostic is separate from the primary table.</p></section>"""
    out+="""<section><div class=k>04 &nbsp; / &nbsp; Video controls</div><h2>Changing the input path matters</h2>
<p>On Colab, each Qwen checkpoint received the identical four arrays through its video processor and through four image inputs. We also reversed the order and tested just the first quadrant.</p>"""
    out+=table(['Checkpoint','Video','Four images','Reversed video','First only','Whole still'],[[names[k]]+[score(k,a) for a in ('video','images','reverse','single','whole')] for k in ['qwen','qwen3']])
    out+="""<h3>Keep the video processor, prompt and token count fixed</h3>
<p>We repeated the fused image four times and compared it with the four masked frames under a common prompt. This removes the switch from a video to a single image. The gains were smaller and some cases regressed.</p>"""
    out+=table(['Checkpoint','Masked','Fused ×4','Gained','Lost','Paired p'],[[names[k],score(t,'video'),score(t,'repeat'),P[t,'repeat']['alternative_only'],P[t,'repeat']['baseline_only'],round(float(P[t,'repeat']['mcnemar_two_sided']),3)] for k,t in [('qwen','matched2'),('qwen3','matched3')]])
    out+="""<p class=note>Exact two-sided McNemar tests on discordant pairs, exploratory and unadjusted. The 32 synthetic cases reuse patterns. These tests do not establish a general benefit for video models. The larger gains with a fused still also reflect modality and prompt changes.</p></section>
<section><div class=k>05 &nbsp; / &nbsp; Programming</div><h2>Does the code transfer to a different mask?</h2>
<p>We asked for a short function to restore four unordered quadrants. After review, we ran the generated functions unchanged on the original masks, then on 128 interleaved vertical strips distributed evenly across four frames. The second layout was outside the requested specification.</p>"""
    rows=read('program_scores')
    out+=table(['Function','Quadrants','Strips','Missing quadrant'],[[name]+[str(sum(int(x['exact']) for x in rows if x['program']==k and x['layout']==l))+'/32' for l in ('quad','strips','missing')] for k,name in [('gpt_retry','GPT · unassisted retry'),('gpt_guided','GPT · guided'),('claude','Claude · unassisted'),('claude_guided','Claude · guided'),('gemini','Gemini · unassisted'),('reference','Reference maximum')]])
    out+="""<p>GPT’s first response stopped at the 400-token limit. A second attempt assigned a quadrant to each frame. That solved the specified task but discarded interleaved evidence. A hint about a neutral pixel value yielded <code>cv2.max</code>. Claude copied nonblack pixels and Gemini took a maximum. One sample per prompt is too few to estimate code-generation reliability.</p>
<p>Replacing the fourth quadrant with a duplicate first frame left missing evidence in every case. No function reconstructed it exactly. A real system should check mask coverage before trusting the output.</p>
<h3>Which tools did GPT choose?</h3>"""
    rows=load('actions')+load('functions')
    ts=[]
    for arm,title in [('optional','Original text menu'),('guided','Menu with hint'),('auto','Native · automatic'),('required','Native · required'),('text_equal','Matched · text'),('api_equal','Matched · native')]:
        c=Counter(x['tool'] for x in rows if x['arm']==arm)
        ts.append([title]+[c[t] for t in ['direct','FUSE','COMPONENTS','GRID','SUM']]+[score('actions' if arm in ('optional','guided') else 'functions',arm)])
    out+=table(['Interface','Direct','Fuse','Count after fusion','Grid','Sum','Correct'],ts)
    out+="""<p class=note>The original menu contained competing answer-format instructions. Use the last two rows for the closest comparison. The final two prompts were identical across interfaces. Tools operated only on the four frames. Summing detections independently got 8/16 count cases right. Counting connected components after fusion got 16/16.</p></section>
<section><div class=k>06 &nbsp; / &nbsp; Scope</div><h2>What this pilot establishes</h2>
<p>The input contains enough information for exact reconstruction. Both the representation delivered to the model and its choice of tool can materially affect the answer. Visual accuracy alone cannot locate a failure inside the encoder. This test uses static scenes, so it also cannot establish understanding of event order or motion.</p>
<p><strong>Next experiment.</strong> Freeze the tool descriptions and test unseen fonts, natural objects, textured backgrounds and nonblack masks. Include one missing quadrant and ask when to abstain. For moving scenes, compare per-timestep fusion with motion compensation and a deliberately wrong cross-time maximum. Hold video sampling fixed.</p>
<details open><summary>Protocol and provenance</summary><p>32 lossless FFV1 clips, four 384 × 384 frames at 2 fps. Quadrants appear top left, top right, bottom left, bottom right. Each category has eight examples. The grid arranges four complete masked frames in a 768 × 768 image. The source and OpenCV still are identical arrays sent as separate calls. The reference was verified against all 24 frame permutations per scene.</p>
<p>GPT-5.4 mini (2026-03-17) used high-detail PNG inputs with reasoning effort set to none. Claude Sonnet 4.6 used a fresh CLI process per request with built-in tools disabled. Gemini used 8-second MP4 boards and PNGs. Qwen2.5-VL-3B-Instruct and Qwen3-VL-2B-Instruct ran on a Colab T4 with FP16, greedy decoding and no frame subsampling. The Colab balance decreased by 0.29 units. The runtime was released.</p>
<p>Source inspiration is <a href="https://arxiv.org/pdf/2602.11244v2#page=24">REVEAL, Appendix B.3, pp. 24–25</a>. This pilot uses synthetic strings and geometric counts in place of the paper’s images. Scores cannot be compared directly with the paper’s 100 cases. The archive contains the exact prompts, source code, case-level scores, model outputs, and rerun notebook.</p></details></section></main>"""
    assets=[]
    for r in items():
        mid=r['id']
        arr=['data:image/png;base64,'+base64.b64encode((root/mid/f'{k}.png').read_bytes()).decode() for k in (0,1,2,3,'opencv')]
        rec=[]
        for k,v in names.items():
            m={x['arm']:x['prediction'] for x in pred if x['id']==mid and x['run']==k}
            rec.append([v]+[m.get(a,'—') for a in ['whole','video','grid','opencv']])
        assets.append([mid,r['kind'],r['answer'],arr,rec])
    out+='<script>const data='+json.dumps(assets)+""";
const el=id=>document.getElementById(id),sel=el('pick');
data.forEach(([id,k],i)=>sel.add(new Option(id+' · '+({word:'Word',code:'Invented string',count:'Separate shapes',split:'Split shapes'})[k],i)));
function show(i){i=(i+data.length)%data.length;sel.value=i;const [id,k,ans,ims,rows]=data[i];el('target').textContent='Answer  ·  '+ans;
el('frames').innerHTML=ims.map((x,j)=>'<figure><img alt="'+id+' view '+(j+1)+'" src="'+x+'"><figcaption>'+(j===4?'Fused':'Frame '+(j+1))+'</figcaption></figure>').join('');
el('cases').innerHTML='<table><tr><th>System</th><th>Whole</th><th>Sequence</th><th>Grid</th><th>OpenCV</th></tr>'+rows.map(row=>'<tr>'+row.map((x,j)=>'<td class="'+(!j?'':x===ans?'win':'loss')+'">'+x+'</td>').join('')+'</tr>').join('')+'</table>'}
sel.onchange=()=>show(+sel.value);el('prev').onclick=()=>show(+sel.value-1);el('next').onclick=()=>show(+sel.value+1);show(3)
</script></html>"""
    Path('Mosaic-study.html').write_text(out,encoding='utf8')
if __name__=='__main__':report()
