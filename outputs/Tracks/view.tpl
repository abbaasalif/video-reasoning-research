<!doctype html><html lang="en"><meta charset="utf-8"><title>Does the model follow the object?</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{margin:auto;max-width:1390px;padding:22px 4%;font:16px/1.5 system-ui;background:#f8f7f2;color:#1a3138}
header{border-top:5px solid #164842}nav,.row{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:16px 0}
nav{justify-content:space-between;letter-spacing:.06em;font-weight:700;font-size:13px;text-transform:uppercase}
h1{font:normal clamp(29px,5vw,53px)/1.1 Georgia;margin:14px 0}p{max-width:84ch}
select,button{padding:8px 12px;border-radius:5px;font:inherit;color:inherit;background:white;border:1px solid #9fb8b2;cursor:pointer;max-width:100%}
button:hover,button:focus{background:#e1f1ec}
a{color:#146559}main{display:grid;grid-template-columns:minmax(300px,1fr) minmax(450px,1.6fr);gap:30px;border-top:1px solid #b5c6c3;padding:18px 0}table{width:100%;border-collapse:collapse}
td{padding:8px;text-align:center;border-bottom:1px solid #d1dada}td:first-child{text-align:left}
#question{font-size:20px;line-height:1.3}#info,small,footer{font-size:14px;color:#425d5c}.ok{background:#d7eee4;color:#065344}.miss{background:#fae2da;color:#792e18}
#strip{display:grid;grid-template-columns:repeat(5,1fr);gap:2px}#strip button{aspect-ratio:1.5;position:relative;background-size:500% 300%;padding:0;border:0}
#strip button span{position:absolute;bottom:1px;left:1px;background:#152326cc;color:white;font-size:11px;padding:0 3px}
#strip button.active{outline:3px solid #df8d29;z-index:1}
#detail{width:100%;max-width:445px;margin:auto;background-size:500% 300%;aspect-ratio:1.5;position:relative;overflow:hidden}
#detail b{position:absolute;transform:translate(-50%,-50%);border:2px solid #151b18;border-radius:50%;width:15px;height:15px}
#caption{text-align:center;font-size:14px;padding:8px}.legend{display:inline-flex;gap:6px;align-items:center;font-size:14px}.mark{display:inline-block;border-radius:50%;height:12px;width:12px;border:1px solid black}
#number{font-variant-numeric:tabular-nums}footer{border-top:1px solid #a8bbb7;padding:14px 0}#target{flex:1;min-width:150px}
@media(max-width:845px){main{display:block}section{margin-top:22px}}</style>
<header><nav>Qwen3-VL · Object motion <a href="Findings.html">Read findings</a></nav><h1>Does Qwen follow the marked object?</h1>
<p>The magenta dot marks the target in frame eight. Choose a frame to compare the estimated position with the annotated object. The extra circles appear only in this viewer.</p></header>
<div class="row"><select id="filter" aria-label="Result"><option value="all">All objects</option><option value="gain">Visual update fixed the pair</option><option value="loss">Visual update lost the pair</option><option value="repeat">Repeated answer</option><option value="gap">Right motion, wrong visual answer</option><option value="bad">Wrong motion estimate</option><option value="drift">Track missed an endpoint</option><option value="help">Numbers fixed the pair</option></select><select id="task" aria-label="Question"><option value="0">Direction</option><option value="1">Swapped choices</option><option value="2">First or last</option></select><strong id="count"></strong></div>
<div class="row"><button id="prev">Previous</button><select id="target" aria-label="Object"></select><button id="next">Next</button><button id="flip">Reverse frames</button></div>
<main><article><small id="info"></small><h2 id="question"></h2><table id="results"></table><p id="verdict"></p><p id="number"></p>
<small>Distances use the displayed 192 × 128 image grid. Positive means right or down. The motion estimate comes from the learned displacement head. The yellow point follows a separate trajectory output from the same network. An annotated centroid may fall outside a curved or split mask.</small></article>
<section><div id="strip"></div><div class="row"><label class="legend"><input type="checkbox" checked id="show"> Show diagnostics</label>
<span class="legend"><i class="mark" style="background:#62fbe2"></i> Mask center</span><span class="legend"><i class="mark" style="background:#ffcf23"></i> Learned track</span><span class="legend"><i class="mark" style="background:#fff"></i> OpenCV, if available</span></div>
<div id="detail"></div><div id="caption"></div><a id="full">View the unannotated input sheet with the target dot</a></section></main>
<footer>Derived from <a href="https://davischallenge.org/davis2017/dataset.html">DAVIS 2017</a>. These questions were constructed from visible mask centers. Original and updated Qwen receive the same 15 images. The numerical condition also receives a predicted displacement. A pair passes only when both directions are right.</footer>
<script>
const D=__DATA__, $=id=>document.getElementById(id),put=(id,s)=>$(id).textContent=s;
let pos=0,t=0,list=[],back=false,f=7;
function fill(key){
 t=Number($('task').value);list=D.filter(r=>{let p=r.pairs[t],m=r.metrics,o=p.original===p.truth,v=p.tracks===p.truth;
 return {all:true,gain:!o&&v,loss:o&&!v,repeat:p.tracks_repeat==='1',gap:m.head_ok==='1'&&!v,bad:m.head_ok==='0',drift:m.track_both==='0',help:!o&&p.with_vector===p.truth}[$('filter').value]});
 pos=Math.max(0,list.findIndex(r=>r.id===key));put('count',list.length+' objects');$('target').replaceChildren(...list.map((r,j)=>new Option(r.id,j)));back=false;f=7;render()
}
function render(){
 let r=list[pos];document.querySelector('main').style.display=r?'':'none';for(let e of ['next','prev','flip'])$(e).disabled=!r;if(!r)return;
 $('target').value=pos;let p=r.pairs[t],m=r.metrics;
 put('info',r.id+' · '+(m.axis==='x'?'Horizontal':'Vertical')+' · '+(back?'Reverse playback':'Forward playback'));
 put('question',r.q[t]);put('flip',back?'Show forward':'Reverse frames');
 let table=$('results');table.replaceChildren();
 for(let [k,name]of [['','Reader'],['truth','Mask label'],['original','Original'],['tracks','Visual update'],['with_vector','Images + numbers'],['text','Numbers only']]){
    let row=table.insertRow();row.insertCell().textContent=name;
    for(let j of [0,1]){let cell=row.insertCell();cell.textContent=k?p[p[k][j]]:['Forward','Reverse'][j];if(k&&k!=='truth')cell.className=p[k][j]===p.truth[j]?'ok':'miss'}
 }
 put('verdict',(m.head_ok==='1'?'The estimated direction is right. ':'The estimated direction is wrong. ')+(p.tracks===p.truth?'Qwen with the visual update solved both directions.':p.tracks_repeat==='1'?'Qwen with the visual update repeated its answer.':'Qwen with the visual update reversed both answers.'));
 const sign=back?-1:1,fmt=(a,b)=>'('+Number(sign*a).toFixed(1)+', '+Number(sign*b).toFixed(1)+')';
 put('number','Mask displacement '+fmt(m.dx,m.dy)+' px. Estimated displacement '+fmt(m.vx,m.vy)+' px.');
 let path='images/'+r.id+'.jpg';$('full').href=path;
 let box=$('strip');box.replaceChildren();
 for(let j=0;j<15;j++){
  let i=back?14-j:j,b=document.createElement('button'),s=document.createElement('span');s.textContent=j+1;b.append(s);
  function paint(e){e.style.backgroundImage='url('+path+')';e.style.backgroundPosition=(25*(i%5))+'% '+(50*Math.floor(i/5))+'%'}
  paint(b);b.onclick=()=>{f=j;for(let tile of box.children)tile.className='';b.className='active';let d=$('detail');d.replaceChildren();paint(d);
  if($('show').checked)for(let [k,c]of [['measured','#62fbe2'],['track','#ffcf23'],['lk','#fff']]){
    let v=r.positions[k][i];if(v){let a=document.createElement('b');a.style.background=c;a.style.left=(100*v[0]/192)+'%';a.style.top=(100*v[1]/128)+'%';d.append(a)}
  }
  put('caption','Playback frame '+(j+1)+' / 15 · source frame '+r.frames[i])};box.append(b)
 }box.children[f].onclick()
}
function locate(k){$('task').value='0';$('filter').value='all';fill(k)}
for(let k of ['task','filter'])$(k).onchange=()=>fill(list[pos]?.id);
$('target').onchange=()=>{pos=Number($('target').value);render()};$('show').onchange=render;
$('flip').onclick=()=>{back=!back;render()};
for(let [k,n]of [['prev',-1],['next',1]])$(k).onclick=()=>{pos=(pos+n+list.length)%list.length;render()};
if(typeof window!=='undefined'){locate(location.hash.slice(1));window.onhashchange=()=>locate(location.hash.slice(1))}
</script></html>
