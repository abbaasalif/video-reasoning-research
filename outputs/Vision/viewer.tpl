<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Did Qwen use the same frames better?</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1320px;padding:3vw;color:#113436;background:#faf9f3;font:17px/1.45 system-ui}
h1,h2,p{margin:0 0 14px}h1{font:normal clamp(34px,4.5vw,58px)/1.05 Georgia;letter-spacing:-.035em;max-width:930px}h2{font-size:22px;line-height:1.25}
header,footer{padding:18px 0;border-top:1px solid #aac2bd}header{border-top:6px solid #134443}
a{color:#006c61}nav,.tools{display:flex;align-items:center;flex-wrap:wrap;gap:10px;margin:18px 0}nav{justify-content:space-between}
label,small,footer{font-size:14px;color:#466462}select,button{background:white;color:inherit;border:1px solid #9cbcb9;border-radius:5px;padding:9px 12px;font:inherit;max-width:100%;cursor:pointer}button:hover,button:focus{background:#ccf3e4}
main{display:grid;grid-template-columns:minmax(240px,1fr) minmax(0,2.2fr);gap:32px;margin:24px 0}img{display:block;width:100%;margin:0 0 6px}article{border-top:2px solid #144;padding-top:14px}
.eyebrow{font:bold 13px system-ui;letter-spacing:.08em;text-transform:uppercase;color:#137466}.ok{color:#00614d;background:#d1f1e5}.bad{color:#8f331d;background:#f9e6dc}#options p{padding:8px 11px;margin:4px 0}#res{margin:18px 0}#res div{display:flex;justify-content:space-between;padding:10px;margin:4px 0}#log{white-space:pre-wrap;font-size:15px}
#overall{max-width:940px}#review{border-top:1px solid #aac2bd;padding-top:18px}#question{max-width:100%}#where{background:#144b49;color:white}
@media(max-width:780px){main{grid-template-columns:100%}.tools{gap:6px}select{font-size:15px}}
</style>
<header><nav><span class="eyebrow">Qwen3-VL 2B &nbsp; / &nbsp; Visual encoder and projection</span><span><a href="Findings.html">Read findings</a> &nbsp; <a href="items.csv">Answer table</a></span></nav>
<h1>Did training Qwen’s vision layers help?</h1>
<p id="overall"></p>
<small>The two versions of Qwen saw the exact same images for each selection. Choose another selector to see how the evidence changed.</small></header>
<div class="tools" id="review"><label for="where">Frames</label>
<select id="where"><option value="adapter">Temporal adapter</option><option value="simulation">Earlier harness</option><option value="uniform">Even spacing</option></select>
<label for="filter">Show</label><select id="filter"><option value="all">All published questions</option><option value="fix">Training fixed a mistake</option><option value="lost">Training introduced a mistake</option><option value="wrong">Both readers wrong</option><option value="always">All six wrong</option><option value="pair">Paired event questions</option></select><span id="count"></span></div>
<div class="tools"><button id="back">Previous</button><button id="next">Next</button><select id="question" aria-label="Question"></select></div>
<main><article><p class="eyebrow" id="source"></p><h2 id="stem"></h2><div id="options"></div><div id="res"></div><p id="note"></p><details id="counter"><summary>Change the video or answer order</summary><p id="foil"></p><p id="order"></p></details><details id="timeline"><summary>Answers with event times</summary><p id="log"></p></details></article>
<section><p><strong>What the model saw</strong> &nbsp; <small>Read left to right, then down. Select a sheet for full size.</small></p><a id="first"><img id="one" alt="First eight video frames"></a><a id="second"><img id="two" alt="Last eight video frames"></a></section></main>
<footer>Google DeepMind <a href="https://github.com/google-deepmind/perception_test">Perception Test</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. We sampled and resized frames, added time labels and grouped the images. The paired event questions use the published action annotations. They are separate from the official questions.</footer>
<script>
const data=DATA_HERE;
const id=x=>document.getElementById(x),put=(k,v)=>id(k).textContent=v;
let list=[],pos=0;
function fill(){
 let s=id('where').value,f=id('filter').value,prev=list[pos]?.id;
 let z=data.stats.find(r=>r.contrast===s);
 put('overall','On 128 published questions, the original model answered '+z.left+' correctly and the tuned model answered '+z.right+' correctly. Training fixed '+z.fixed+' mistakes and introduced '+z.lost+'.');
 list=data.rows.filter(r=>{
 let a=r[s+'_original']===r.answer,b=r[s+'_tuned']===r.answer;
 if(f==='pair')return r.group!=='published';
 return r.group==='published'&&({all:true,fix:!a&&b,lost:a&&!b,wrong:!a&&!b,always:r.wrong_all==='1'})[f]});
 id('question').replaceChildren(...list.map((r,i)=>new Option(r.id+'  '+r.question.slice(0,72),i)));
 put('count',list.length+' questions');pos=Math.max(0,list.findIndex(r=>r.id===prev));show()
}
function show(){
 let r=list[pos],s=id('where').value;
 document.querySelector('main').hidden=!r;document.querySelector('main').style.display=r?'grid':'none';
 if(!r)return;
 id('question').value=pos;put('source',r.source+'  /  '+r.group);put('stem',r.question);
 let box=id('options');box.replaceChildren();
 for(let k of 'ABC'){let p=document.createElement('p');p.className=k===r.answer?'ok':'';p.textContent=k+'   '+r[k]+(k===r.answer?'  ✓':'');box.append(p)}
 id('res').replaceChildren();
 for(let m of ['original','tuned']){
 let v=r[s+'_'+m],d=document.createElement('div');d.className=v===r.answer?'ok':'bad';d.textContent=m==='original'?'Original':'Fine-tuned';let val=document.createElement('b');val.textContent=v+(v===r.answer?'  Correct':'  Wrong');d.append(val);id('res').append(d)}
 if(s==='adapter'&&r.vision_only){for(let [field,title] of [['vision_only','Vision update only'],['projection_only','Projection update only']]){let div=document.createElement('p');div.textContent=title+' · '+r[field]+(r[field]===r.answer?' ✓':' ✗');id('res').append(div)}}
 put('note',r.same_wrong==='1'?'All six runs chose the same wrong option.':r.wrong_all==='1'?'Both readers missed this with all three frame selections.':r.tags);
 let c=r.diagnostics;
 id('counter').hidden=!c||s!=='adapter';
 if(c&&s==='adapter'){
   put('foil','With frames from '+c.foil+' instead, the original chose '+c.original_foil_answer+' and the tuned version chose '+c.tuned_foil_answer+'. The question and options stayed the same.');
   put('order','Across three ways of ordering these options on the correct video, the original got '+c.original_order_correct+' of 3 right. The tuned version got '+c.tuned_order_correct+' of 3 right.');
 }
 id('timeline').hidden=!r.timeline;
 if(r.timeline)put('log',r.timeline.prompt.split('Consider only')[0]+'Original '+r.timeline.original+' · Tuned '+r.timeline.tuned);
 let urls=r.images[s].map(h=>'cache/'+h+'.jpg');
 id('first').href=id('one').src=urls[0];id('second').href=id('two').src=urls[1];
}
id('filter').onchange=id('where').onchange=fill;id('question').onchange=e=>{pos=Number(e.target.value);show()};
for(let [k,n]of [['back',-1],['next',1]])id(k).onclick=()=>{if(list.length){pos=(pos+list.length+n)%list.length;show()}};
fill()
function locate(k){
 if(!data.rows.some(r=>r.id===k))return;
 id('where').value='adapter';id('filter').value=/[ab]$/.test(k)?'pair':'all';fill();
 pos=list.findIndex(r=>r.id===k);show()
}
if(typeof window!=='undefined'){locate(window.location.hash.slice(1));window.onhashchange=()=>locate(window.location.hash.slice(1))}
</script></html>
