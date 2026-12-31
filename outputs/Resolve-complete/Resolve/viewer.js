'use strict';
const $=id=>document.getElementById(id), D=STUDY, keys=Object.keys(D.questions), readers=Object.keys(D.models), arms=Object.keys(D.names);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let model=readers[0],k=keys[0],arm='active',list=keys,clip='';
const pct=x=>(100*x).toFixed(1)+'%', sign=x=>(x>0?'+':'')+x.toFixed(1);
function swap(k){return k.slice(0,-1)+(k.endsWith('x')?'y':'x')}
function sheets(v,r){return r.codes.map(c=>D.index[v][c])}
function same(key,r){let v=D.questions[key].clip;return sheets(v,r.active).every((s,i)=>s.hash===sheets(v,r.swap)[i].hash)}
function refresh(){
  let f=$('filter').value;
  list=keys.filter(id=>{let r=D.out[model][id];return ({all:true,loss:r.uniform.ok&&!r.active.ok,gain:!r.uniform.ok&&r.active.ok,fail:!Object.values(r).some(a=>a.ok),zoom:'IJKL'.includes(r.active.second),same:same(id,r),change:!same(id,r)})[f]});
  if(!list.length){list=keys;$('filter').value='all';$('filter').options[0].textContent='No matches · showing all'}else $('filter').options[0].textContent='All questions';
  if(!list.includes(k))k=list[0];
  $('model').value=model;$('question').innerHTML=list.map(j=>'<option value="'+j+'">'+j+' · '+esc(D.questions[j].stem)+'</option>').join('');
  draw();
}
function seek(t){let p=$('player');p.pause();p.currentTime=t}
function pick(t,a){model=t;arm=a;$('filter').value='all';refresh()}
function describe(code){
  let c=code.slice(-1),n='ABCDEFG'.indexOf(c);
  if(n>=0)return 'between overview tiles '+(n+1)+' and '+(n+2);
  if(c==='H')return 'across the clip';
  return ['upper left','upper right','lower left','lower right']['IJKL'.indexOf(c)]+' near tile two of the first retrieval';
}
function draw(){
  let question=D.questions[k],v=question.clip,r=D.out[model][k],q=r[arm],gold=D.keys[k],images=sheets(v,q),other=swap(k),global=D.summary[0],p=D.contrasts[0];
  $('question').value=k;
  $('summary').innerHTML=arms.map(a=>'<button class="metric '+(arm===a?'on':'')+'" onclick="arm=\''+a+'\';draw()">'+D.names[a]+'<b>'+pct(global[a]/global.total)+'</b><small>'+global[a]+' / '+global.total+' overall</small><i style="width:'+pct(global[a]/global.total)+'"></i></button>').join('');
  $('effect').textContent='Interactive gain vs uniform across all readers  '+sign(p.delta)+' points (95% paired interval '+sign(p.low)+' to '+sign(p.high)+'). Select a condition above or an answer below.';
  if(clip!==v){clip=v;$('source').href=$('player').src='videos/'+v+'.mp4'}
  $('tag').textContent=k+'   /   '+D.models[model]+'   /   '+D.names[arm];
  $('status').className='badge '+(q.ok?'':'bad');$('status').textContent=q.ok?'Correct':'Incorrect';
  $('stem').textContent=question.stem;
  $('options').innerHTML=question.question.slice(question.stem.length+1).split(/\n(?=\([ABC]\) )/).map((s,i)=>{let c='ABC'[i];return '<div class="'+(c===gold?'ok':c===q.answer?'miss':'')+'"><b>'+c+'</b>'+esc(s.slice(4))+(c===gold?' · key':'')+(c===q.answer?' · selected':'')+'</div>'}).join('');
  $('comment').textContent='Uniform → interactive gain   '+r.uniform.answer+' → '+r.active.answer+'.   '+(same(k,r)?'The two questions elicited identical sheets.':'The two questions elicited different sheets.')+(arm==='swap'?' Retrieval used the partner question and options.':'')+(q.answer==='?'?' Unparseable response.':'');
  $('comment').textContent+=' With eight frames this reader answered '+q.initial+'. '+D.audit[k];
  $('partner').textContent='Paired question  ↗  '+D.questions[other].stem;
  let end=images[0].times[7];
  $('timeline').innerHTML='<div class="track">'+images.map((im,i)=>im.times.map(t=>'<button class="pin p'+i+'" style="left:'+100*t/end+'%" onclick="seek('+t+')" title="'+t.toFixed(2)+'s" aria-label="Seek '+t.toFixed(2)+' seconds"></button>').join('')).join('')+'</div>';
  $('condition').textContent=D.names[arm]+'   /   '+k;
  function sheet(s,i){
    let action=i===1?q.first:q.second,code=q.codes[i],fixed=['uniform','blind'].includes(arm);
    let text=i===0?'Eight shared anchors. Each turn retains the previous sheets.':(fixed?'Fixed whole clip':(arm==='swap'?q.donor+' chose ':'Chose ')+action+(action==='?'?' → H':''))+(arm==='shuffled'?' (printed '+q.raw[i-1]+')':'')+' · '+describe(code)+(s.rects[0]?' · tracked on '+s.hits+'/4 tiles':'');
    return '<section><h3>'+['Overview','First retrieval','Second retrieval'][i]+'</h3><p>'+text+'</p><img alt="Evidence '+code+'" src="cache/'+s.hash+'.jpg"><div class="times">'+s.times.map(t=>'<button onclick="seek('+t+')">'+t.toFixed(2)+'s</button>').join('')+'</div></section>'
  }
  $('stages').innerHTML=sheet(images[0],0)+'<div class="duo">'+sheet(images[1],1)+sheet(images[2],2)+'</div>';
  $('matrix').innerHTML='<table><thead><tr><th>Reader</th>'+arms.map((a,i)=>'<th title="'+D.names[a]+'">'+'UCBARP'[i]+'</th>').join('')+'</tr></thead><tbody>'+readers.map(t=>'<tr><th>'+D.models[t]+'</th>'+arms.map(a=>{let y=D.out[t][k][a];return '<td><button onclick="pick(\''+t+'\',\''+a+'\')" class="badge '+(y.ok?'':'bad ')+(t===model&&a===arm?' on':'')+'" title="'+D.names[a]+'">'+y.answer+(y.ok?'✓':'')+'</button></td>'}).join('')+'</tr>').join('')+'</tbody></table>';
}
$('model').innerHTML=readers.map(t=>'<option value="'+t+'">'+esc(D.models[t])+'</option>').join('');
$('model').onchange=()=>{model=$('model').value;refresh()};
$('filter').onchange=refresh;
$('question').onchange=()=>{k=$('question').value;draw()};
$('partner').onclick=()=>{k=swap(k);$('filter').value='all';refresh()};
for(let [id,d]of [['prev',-1],['next',1]])$(id).onclick=()=>{k=list[(list.indexOf(k)+list.length+d)%list.length];draw()};
$('counts').textContent='32 held-out videos · 64 questions · '+readers.length+' of 12 models complete · 16 frames per answer'+(readers.length<12?' · See Results for model availability':'');
if(typeof location!=='undefined'){
 let [id,t,a]=location.hash.slice(1).split('/');
 if(keys.includes(id))k=id;
 if(readers.includes(t))model=t;
 if(arms.includes(a))arm=a;
}
$('filter').value='all';refresh();
