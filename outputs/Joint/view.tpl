<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Where does Qwen lose track?</title>
<style>
*{box-sizing:border-box}body{color:#182f34;background:#f6f6f0;font:16px/1.5 system-ui,sans-serif;margin:0 auto;padding:24px 4%;max-width:1450px}
nav,.toolbar,.tools{display:flex;gap:14px;align-items:center;flex-wrap:wrap}nav{border-top:5px solid #124f4a;padding:18px 0;justify-content:space-between;text-transform:uppercase;font-weight:650;letter-spacing:.08em;font-size:13px}
a{color:#11665d}h1{font:normal clamp(34px,5vw,56px)/1.1 Georgia,serif;margin:8px 0 16px}h2{font-size:23px;line-height:1.25;margin:8px 0 20px}
select,button{font:inherit;padding:8px;border:1px solid #abc3ba;border-radius:6px;background:#fff;color:#123733;max-width:100%;cursor:pointer}
button:disabled{opacity:.5}.toolbar{padding:15px 0;border-top:1px solid #b6cac7}.toolbar label{font-size:14px}.tools{margin-bottom:12px}#item{flex:1;min-width:200px}
main{display:grid;grid-template-columns:minmax(300px,1fr) minmax(450px,1.7fr);gap:24px;margin:24px 0 30px}
table{width:100%;border-collapse:collapse;text-align:left;font-size:15px}td,th{border-bottom:1px solid #cad3c9;padding:9px 5px}td+td,th+th{text-align:center}
.ok{background:#daeee4;color:#075142}.bad{background:#f9dfd7;color:#953b27}
small,#source,#count{font-size:14px;color:#41605c}#choices p{margin:4px 0;padding:9px;background:white}#choices b{color:#006453}#choices{margin-bottom:22px}
#grid{display:grid;grid-template-columns:repeat(4,1fr);gap:2px;background:#053b38}#grid button{aspect-ratio:1.5;padding:0;border:0;border-radius:0;background-repeat:no-repeat;background-size:400% 400%;position:relative}
#grid button span{position:absolute;bottom:0;left:0;color:white;background:#000b;font-size:12px;padding:1px 4px}
#grid button:focus{outline:3px solid #efc159;z-index:1}
#detail{background-size:400% 400%;aspect-ratio:1.5;width:100%;max-width:420px;margin:10px auto}footer{border-top:1px solid #abc3b8;padding-top:16px;font-size:14px}
@media(max-width:880px){main{display:block}section{margin-top:18px}}
</style>
<nav>Qwen3-VL 2B / Cross-dataset test <a href="Findings.html">Read findings</a></nav>
<h1>Where does Qwen lose track?</h1>
<p>Compare all three readers on the same 16 frames. Select a frame to inspect it. Choose reversal pairs to test the same question in both directions.</p>
<div class="toolbar"><label>Clips <select id="sample"><option value="footage">Likely live action</option><option value="all">All sources</option></select></label>
<label>Questions <select id="kind"><option value="published">Published</option><option value="paired">Reversal pairs</option></select></label>
<label>Topic <select id="task"><option value="any">All topics</option><option value="order">Order</option><option value="action">Action</option><option value="direction">Direction</option><option value="speed">Speed</option><option value="attribute_change">Attribute change</option></select></label>
<label>Result <select id="result"><option value="any">All results</option><option value="failed">Joint failed</option><option value="gain">Joint fixed</option><option value="loss">Joint regressed</option><option value="both">Both failed</option><option value="repeat">Joint repeated answer</option></select></label><b id="count"></b></div>
<div class="tools"><button id="prev">Previous</button><select id="item" aria-label="Question"></select><button id="next">Next</button></div>
<main><article><div id="source"></div><h2 id="stem"></h2><div id="choices"></div><table id="scores"></table><p id="finding"></p><small>In the repeated frame control, the module processes each frame in isolation. Qwen receives the complete sequence in all three runs. Green marks a correct answer.</small></article>
<section><div class="tools"><button id="reverse">Reverse frames</button><b id="orientation"></b><a id="full">Open original sheet</a></div><div id="grid"></div><div id="detail"></div><center id="stamp"></center></section></main>
<footer>Images sampled from <a href="https://github.com/llyx97/TempCompass">TempCompass</a>. Source clips carry their original watermarks. The paired probes use two alternative answer texts from the original and reversed annotations. Timing and diagnostic marks are for inspection only.</footer>
<script>
const D=__DATA__, $=s=>document.getElementById(s), put=(k,s)=>$(k).textContent=s;
let list=[],pos=0,reverse=false;
const hit=(r,m)=>r[m]===r.answer&&(!r.back||r.back[m]===r.back.answer);
function match(r){
 if(($('sample').value==='footage'&&r.screen!=='footage')||$('kind').value!==r.kind||($('task').value!=='any'&&r.task!==$('task').value))return false;
 let x=hit(r,'original'),y=hit(r,'joint');
 return {any:true,failed:!y,gain:!x&&y,loss:x&&!y,both:!x&&!y,repeat:r.back&&r.joint===r.back.joint}[$('result').value]
}
function fill(k){
 list=D.rows.filter(match);pos=Math.max(0,list.findIndex(r=>r.id===k));reverse=false;
 $('item').replaceChildren(...list.map((r,i)=>new Option(r.id+'   '+r.question.slice(0,88),i)));
 put('count',list.length+(list.length?' matches':' matches. Change filters.'));
 $('prev').disabled=$('next').disabled=!list.length;
 show()
}
function show(){
 let r=list[pos];document.querySelector('main').style.display=r?'':'none';if(!r)return;
 $('item').value=pos;put('source',[r.id,r.video,r.task.replace('_',' '),r.screen].join(' / '));put('stem',r.question);
 let box=$('choices');box.replaceChildren();for(let c of 'ABCD'){if(r[c]){let p=document.createElement('p');p.textContent=c+'   '+r[c];box.append(p)}}
 let table=$('scores');table.replaceChildren();
 for(let [m,title] of [['','Reader'],['answer','Answer key'],['original','Original'],['joint','Joint'],['static','Repeated frame']]){
  let row=table.insertRow();row.insertCell().textContent=title;
  for(let a of [r,r.back].filter(Boolean)){let td=row.insertCell();td.textContent=m?a[m]:(a===r?'Forward':'Reverse');if(m&&m!=='answer')td.className=a[m]===a.answer?'ok':'bad'}
 }
 let o=hit(r,'original'),j=hit(r,'joint');
 put('finding',r.back&&r.joint===r.back.joint?'Joint gave the same answer in both directions.':o&&j?'Both readers succeeded.':o?'The module introduced an error.':j?'The module corrected an error.':'Both readers missed this case.');
 $('reverse').hidden=!r.back;put('reverse',reverse?'Show forward':'Reverse frames');put('orientation',reverse?'Reverse playback':'Forward playback');
 let path='images/'+r.video+'.jpg';$('full').href=path;let grid=$('grid');grid.replaceChildren();
 for(let j=0;j<16;j++){
  let i=reverse?15-j:j,b=document.createElement('button'),s=document.createElement('span');
  let paint=e=>{e.style.backgroundImage='url('+path+')';e.style.backgroundPosition=(i%4*100/3)+'% '+(Math.floor(i/4)*100/3)+'%'};
  paint(b);s.textContent=j+1;b.append(s);
  b.onclick=()=>{paint($('detail'));let n=D.test[r.video].f[i];put('stamp','Source frame '+n+' · '+(n/D.test[r.video].fps).toFixed(2)+' s')};grid.append(b)
 }
 grid.children[0].onclick()
}
for(let k of ['sample','kind','task','result'])$(k).onchange=()=>fill();
$('item').onchange=()=>{pos=Number($('item').value);reverse=false;show()};
for(let [k,n]of [['prev',-1],['next',1]])$(k).onclick=()=>{if(list.length){pos=(pos+n+list.length)%list.length;reverse=false;show()}};
$('reverse').onclick=()=>{reverse=!reverse;show()};
function locate(k){let r=D.rows.find(r=>r.id===k);if(!r){fill();return}
 $('sample').value=r.screen==='footage'?'footage':'all';$('kind').value=r.kind;$('task').value='any';$('result').value='any';fill(k)}
if(typeof window!=='undefined'){locate(location.hash.slice(1));window.onhashchange=()=>locate(location.hash.slice(1))}
</script></html>
