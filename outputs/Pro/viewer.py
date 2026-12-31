"""Build a self-contained, offline, text-only trial explorer."""
import json,csv
from pathlib import Path
from review import load,names,tags
def read(name):
    with open(name+'.csv',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
data={'names':names,'tasks':{x['id']:x for x in load('tasks')},'rows':read('decisions'),'scores':read('scores')}
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Before and after · L4 trial explorer</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f6f0;color:#172e35;font:16px/1.5 system-ui,sans-serif}main{max-width:1140px;margin:auto;padding:3vw}h1{font:500 clamp(31px,5vw,58px)/1.14 Georgia,serif;letter-spacing:-.035em;margin:10px 0}h2{font-size:20px;line-height:1.35}header,section,article{margin-bottom:24px}section,article{padding:18px;background:white;border:1px solid #dce1df;border-radius:12px}small,label{font-size:13px;font-weight:600;color:#496168}select,button{font:inherit;color:inherit;background:white;padding:8px;border:1px solid #aebebc;border-radius:6px}button{cursor:pointer;padding:6px 14px}button:hover{background:#eff6f4}select{display:block;max-width:100%;font-size:15px;margin-top:4px}nav{display:flex;align-items:end;flex-wrap:wrap;gap:12px}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;text-align:left;white-space:nowrap}td,th{padding:7px 14px 7px 3px;border-bottom:1px solid #dae3df}th{font-size:13px}td .meter{display:inline-block;width:84px;height:8px;border-radius:5px;background:#edf1f0;margin-right:8px}i{display:block;height:100%;background:#0d7c70;border-radius:5px}#answers .correct{color:#036352;font-weight:650}#answers .wrong{color:#a44228;font-weight:650}.scroll{overflow-x:auto}#choices{white-space:pre-wrap;line-height:1.75}.key{background:#e4f5ef;color:#035a47;}#position{margin-right:auto}#meta{margin-top:15px}p{margin:8px 0}.letter{font-weight:650}.dim{color:#496168;font-size:14px}
</style>
<main><header><small>SPATIO-TEMPORAL INTEGRATION &nbsp; / &nbsp; NVIDIA L4 &nbsp; / &nbsp; PRIVATE</small><h1>Before and after</h1>
<p>Six models · 68 clips · 2,216 decisions. Explore the same questions on two GPU runs.</p></header>
<section><nav><label>Question set<select id="cohort"><option value="paired">32 matched pairs</option><option value="before">Before in pairs</option><option value="after">After in pairs</option><option value="original">40 originals</option><option value="balanced">72 balanced mix</option><option value="all">All 104</option></select></label></nav>
<p class="dim">Correct answers on L4. Each bar spans the full question set. Video uses the Qwen4 checkpoint.</p>
<div class="scroll"><table><thead><tr><th>Model</th><th>Wide</th><th>Actor</th><th>Tracked</th><th>Video</th></tr></thead><tbody id="board"></tbody></table></div></section>
<article><nav><label>Inspect model<select id="model"></select></label>
<label>Source<select id="src"><option>Both</option><option>Video-MME</option><option>NExT-QA</option></select></label>
<label>Filter trials<select id="filter"><option value="all">All outcomes</option><option value="gain">Tracking fixed wide</option><option value="loss">Tracking lost wide</option><option value="vg">Video fixed wide</option><option value="vl">Video lost wide</option><option value="change">Answer changed across GPUs</option><option value="same">Same wide reply in pair</option></select></label></nav>
<hr style="border:0;border-bottom:1px solid #dae3df;margin:18px 0">
<nav><b id="position" aria-live="polite"></b><button id="prev">Previous</button><button id="next">Next</button><button id="flip">Other direction</button></nav>
<div id="trial"><div class="dim" id="meta"></div><h2 id="question"></h2><p id="choices"></p><div class="scroll"><table><thead><tr><th>View</th><th>T4 reply</th><th>L4 reply</th><th>L4 result</th></tr></thead><tbody id="answers"></tbody></table></div></div>
</article>
<p class="dim">Green marks the study key. Authored pairs lack independent review. Differences across GPUs can also reflect precision, batching and runtime settings. See Findings.md for methods and uncertainty. No media or network connection required.</p></main>
<script>
const data=DATAHERE,el=id=>document.getElementById(id), val=id=>el(id).value, arms={global32:'Wide',phrase:'Phrase',actor:'Actor',tracked:'Tracked',native:'Video'};
let pos=0, trials=[], groups={},peer={};
for(let [key,name] of Object.entries(data.names))if(key!='native')el('model').add(new Option(name,key));
el('model').value='qwen4';
function redraw(){
 let c=val('cohort'),m=val('model'),s=val('src'),f=val('filter');
 let scores=data.scores.filter(x=>x.subset==c);
 el('board').innerHTML=Array.from(el('model').options).map(o=>'<tr><td>'+o.text+'</td>'+['global32','actor','tracked','native'].map(a=>{let r=scores.find(x=>x.arm==a&&x.model==(o.value=='qwen4'&&a=='native'?'native':o.value));return '<td>'+(r?'<span class="meter"><i style="width:'+r.accuracy+'%"></i></span>'+r.correct+'/'+r.n:'–')+'</td>'}).join('')+'</tr>').join('');
 groups={};peer={};
 for(let x of data.rows)if(x.model==m||m=='qwen4'&&x.model=='native'){(groups[x.id]??={})[x.arm]=x;if(x.origin=='authored')peer[x.key+x.relation]=x.id}
 trials=Object.keys(data.tasks).filter(i=>{
 let g=groups[i],w=g.global32,t=g.tracked,v=g.native;
 if(s!='Both'&&s!=w.source)return false;
 if(!(c=='all'||c=='original'&&w.origin=='original'||c=='balanced'&&w.suite=='balanced'||w.origin=='authored'&&(c=='paired'||c==w.relation)))return false;
 return f=='all'||f=='gain'&&+t.hit>+w.hit||f=='loss'&&+t.hit<+w.hit||f=='vg'&&v&&+v.hit>+w.hit||f=='vl'&&v&&+v.hit<+w.hit||f=='change'&&Object.values(g).some(x=>+x.changed)||f=='same'&&w.origin=='authored'&&groups[other(w)].global32.pred==w.pred
 });pos=0;show()
}
function other(w){return peer[w.key+(w.relation=='before'?'after':'before')]}
function show(){
 let id=trials[pos];el('trial').hidden=!id;el('prev').disabled=el('next').disabled=trials.length<2;el('flip').disabled=true;
 el('position').textContent=id?(pos+1)+' of '+trials.length:'No matches. Change the filter or model.';if(!id)return;
 let g=groups[id],w=g.global32,q=data.tasks[id];el('flip').disabled=w.origin!='authored';
 el('meta').textContent=[id,w.source,w.origin,w.relation,'Key '+w.target].join('  ·  ');
 el('question').textContent=q.question;el('choices').replaceChildren();
 for(let t of q.options.split('\\n')){let d=document.createElement('div');d.textContent=t;if(t[0]==w.target)d.className='key';el('choices').append(d)}
 el('answers').innerHTML=Object.keys(arms).filter(a=>g[a]).map(a=>{let x=g[a];return '<tr><td>'+arms[a]+'</td><td>'+x.t4_letter+'</td><td class="letter">'+x.pred+'</td><td class="'+x.result+'">'+x.result+'</td></tr>'}).join('');
}
el('prev').onclick=()=>{pos=(pos+trials.length-1)%trials.length;show()};el('next').onclick=()=>{pos=(pos+1)%trials.length;show()};
el('flip').onclick=()=>{let id=other(groups[trials[pos]].global32);if(!trials.includes(id)){el('cohort').value='paired';el('filter').value='all';redraw()}pos=trials.indexOf(id);show()};
for(let id of ['cohort','model','src','filter'])el(id).onchange=()=>{if(id=='filter'&&['vg','vl'].includes(val(id)))el('model').value='qwen4';redraw()};redraw();
</script></html>"""
Path('Explorer.html').write_text(page.replace('DATAHERE',json.dumps(data,ensure_ascii=True).replace('<',r'\u003c')),encoding='utf8')

