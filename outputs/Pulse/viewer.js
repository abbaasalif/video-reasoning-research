'use strict';
const $=id=>document.getElementById(id),{clips,models,arms,summary,paired}=study;
const titles=['Uniform','Raw','Chronicle','Motion','DINO','Burst'],names=Object.fromEntries(Object.values(clips).map(c=>[c.family,c.family[0].toUpperCase()+c.family.slice(1)]));
const cues={previous:'Chronicle',motion:'Motion',dino:'DINOv3'};
const score=(family,method)=>summary.find(x=>x.family===family&&x.model==='all'&&x.method===method);
const pair=f=>paired.find(x=>x.family===f&&x.model==='all'&&x.baseline==='previous');
const form=x=>Number(x).toFixed(1), frac=x=>x.correct+'/'+x.n, pct=x=>form(x.accuracy)+'%';
const entries=Object.entries(clips);
function table(headers,rows){return '<table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
$('intro').textContent='48 new videos, eight question tags and '+Object.keys(models).length+' models. Burst recovered '+pair('all').gained+' correct answers and lost '+pair('all').lost+' relative to Chronicle. The paired 95% interval spans '+form(pair('all').low)+' to '+form(pair('all').high)+' percentage points.';
$('cards').innerHTML=arms.map((m,i)=>{const v=score('all',m);return '<article><div class="cap">'+titles[i]+'</div><div class="num">'+pct(v)+'</div><small>'+frac(v)+' correct</small></article>'}).join('');
const fams=Object.keys(names);
$('family').innerHTML=fams.map(f=>'<option value="'+f+'">'+names[f]+'</option>').join('');
$('families').innerHTML=table(['Activity',...titles,'Gained','Lost','Change'],fams.filter(f=>pair(f)).map(f=>['<button class="go" data-family="'+f+'">'+names[f]+'</button>',...arms.map(m=>frac(score(f,m))),pair(f).gained,pair(f).lost,form(pair(f).delta)+' pp']));
let cur,active='burst',limit=null,widest,hardIndex=0;
function when(f){
 const j=cur.frames.findIndex(x=>x>=f);
 if(j===0)return 0;
 if(j<0)return cur.seconds.at(-1);
 return cur.seconds[j-1]+(cur.seconds[j]-cur.seconds[j-1])*(f-cur.frames[j-1])/(cur.frames[j]-cur.frames[j-1]);
}
function frameAt(t){
 const j=cur.seconds.findIndex(x=>x>t);
 if(j<0)return cur.n-1;
 if(!j)return 0;
 return cur.frames[j-1]+(cur.frames[j]-cur.frames[j-1])*(t-cur.seconds[j-1])/(cur.seconds[j]-cur.seconds[j-1]);
}
function select(method){
 active=method;limit=null;
 const a=cur.picks[active];
 widest=a.slice(1).map((e,j)=>[a[j],e]).sort((l,r)=>when(r[1])-when(r[0])-when(l[1])+when(l[0]))[0];
 $('gapdescription').textContent=titles[arms.indexOf(active)]+' selection · '+(when(widest[1])-when(widest[0])).toFixed(2)+' seconds between F'+widest[0]+' and F'+widest[1]+'. Replay shows the source interval, including frames the model missed.';
 document.querySelectorAll('.trackrow').forEach((e,i)=>e.dataset.active=String(arms[i]===active));

 const acts=cur.actions.map((e,i)=>{
  const [lo,hi]=e.frame_ids,count=a.filter(x=>x>=lo&&x<=hi).length;
  return ['<button class="go" data-event="'+i+'">'+(e.timestamps[0]/1e6).toFixed(2)+'–'+(e.timestamps[1]/1e6).toFixed(2)+' s</button>',e.label.replace(/&/g,'&amp;').replace(/</g,'&lt;'),'<b class="'+(count?'good':'bad')+'">'+count+'</b>']
 });
 $('actions').innerHTML=acts.length?table(['Replay','Action','Frames'],acts):'';
 $('actiontext').textContent=acts.length?titles[arms.indexOf(active)]+' · '+acts.filter(row=>row[2].includes('bad')).length+' of '+acts.length+' intervals have no selected frame.':'No action intervals supplied for this video.';
 const path='cache/'+cur.panels[method]+'.jpg';
 $('sheet').src=path;$('full').href=path;
 $('frameids').textContent='Source frames  ·  '+cur.picks[method].join('  /  ');
 $('tabs').innerHTML=arms.map((m,i)=>'<button data-arm="'+m+'" aria-pressed="'+(m===method)+'">'+titles[i]+'</button>').join('');
}
function show(key){
 cur=clips[key];const c=cur,video=$('video');video.src=c.file;
 const shared=c.picks.dino.filter(f=>c.picks.motion.includes(f)).length;
 const changed=Object.values(c.predictions).filter(x=>x[4]!==x[5]).length;
 $('attention').textContent='DINO and Motion share '+shared+' of 12 frames. '+changed+' models changed their answer between DINO and Burst.';
 $('bursts').innerHTML=c.bursts.map((x,i)=>'<button data-burst="'+i+'">Burst '+(i+1)+' · '+when(x.frames[0]).toFixed(2)+'–'+when(x.frames[2]).toFixed(2)+' s</button>').join('');
 const memo={r23:'The gesture covers frames 55–127. Burst samples 61, 64 and 67 but misses six of seven annotated placement intervals.',r19:'Both bursts show setup. None of the four launch intervals contains a Burst frame. Motion and DINO sent identical evidence here.',r46:'The shuffle spans frames 365–696. Only 385 and 670 survive in Burst. The second burst comes after the shuffle.',r24:'The question asks about the first launch. Compare frames 67 and 102 before judging whether contact is visible.',r39:'The hand gesture spans frames 81–136. Only its ending appears in Burst. Replay it before counting.'};
 if(memo[key])$('attention').textContent+=' '+memo[key];
 $('cliplabel').textContent=names[c.family]+' / '+key+' / '+c.camera+' camera';
 $('caption').textContent=c.n+' frames  ·  '+(c.seconds.at(-1)+1/c.fps).toFixed(2)+' s  ·  Select a mark to seek to that frame.';
 $('tracks').innerHTML=arms.map((m,i)=>'<div class="trackrow"><span>'+titles[i]+'</span><div class="rail">'+c.picks[m].map(n=>'<button class="'+(m==='burst'&&c.anchors.includes(n)?'anchor':'')+'" data-frame="'+n+'" style="left:'+100*when(n)/c.seconds.at(-1)+'%" title="Frame '+n+'" aria-label="'+titles[i]+' frame '+n+'"></button>').join('')+'<i class="now"></i></div></div>').join('');
 $('question').textContent=c.question;
 $('answer').textContent=c.truth?'Correct option  ·  '+c.truth:'';
 const rows=Object.entries(c.predictions).map(([m,r])=>[models[m],...r.map(x=>'<b class="'+(x===c.truth?'good':'bad')+'">&nbsp;'+x+'&nbsp;</b>')]);
 rows.push(['Correct',...arms.map((a,i)=>Object.values(c.predictions).filter(r=>r[i]===c.truth).length+' / '+Object.keys(c.predictions).length)]);
 $('responses').innerHTML=rows.length?table(['Model','U','R','Chr','Mot','DINO','Burst'],rows)+'<p class="muted">U = uniform, R = raw, Chr = Chronicle, Mot = motion and color. Green indicates a correct answer. A question mark means an invalid response.</p>':'';
 const vals=[['Gap (s)','max_gap'],['With Chronicle','overlap_previous'],['With DINO','overlap_dino']];
 $('metrics').innerHTML='<h2>Sampling</h2>'+table(['Measure',...titles],vals.map(([label,x])=>[label,...arms.map(a=>x==='max_gap'?Number(c.quality[a][x]).toFixed(2):c.quality[a][x])]));
 $('hint').textContent='Gap is the longest time between consecutive observations. Overlap counts identical frame numbers.';
 const d=c.metrics;
 $('diagnosis').textContent=d.matches+' / '+d.boxes+' annotated boxes matched. '+d.same+' / '+d.links+' consecutive ground-truth links had matching regions with a stable ID. '+(c.events.length?'Select one of the longest returns.':'No estimated returns.');
 $('returns').innerHTML=c.events.map((e,j)=>'<option value="'+j+'">ID '+e.id+' · '+e.gap.toFixed(2)+' s gap · F'+e.previous+' → F'+e.at+'</option>').join('');
 $('replay').disabled=!c.events.length;
 $('returns').value='0';paint();
 $('sparks').innerHTML=Object.entries(c.signals).map(([name,s])=>{
 const points=s.map((v,i)=>[i*500/(s.length-1),28-26*v].join(',')).join(' ');
 return '<div class="spark"><label>'+cues[name]+'</label><svg data-series="'+name+'" viewBox="0 0 500 30" preserveAspectRatio="none"><polygon fill="#cce5da" points="0,30 '+points+' 500,30"/><polyline points="'+points+'" fill="none" stroke="#106453" stroke-width="1.5" vector-effect="non-scaling-stroke"/></svg><output>'+Math.max(...s).toFixed(2)+'</output></div>'
 }).join('');
 $('sparks').onclick=e=>{let svg=e.target.closest('svg');if(!svg)return;let b=svg.getBoundingClientRect();let i=Math.round(Math.max(0,Math.min(1,(e.clientX-b.left)/b.width))*(c.candidates.length-1));video.pause();video.currentTime=when(c.candidates[i])+.2/c.fps};
 select(active);
}
function change(f){
 $('family').value=f;
 const options=entries.filter(([k,c])=>c.family===f);
 $('clip').innerHTML=options.map(([k,c])=>'<option value="'+k+'">'+k+'</option>').join('');
 show(options[0][0]);
}
$('video').ontimeupdate=()=>{paint();if(limit!==null && $('video').currentTime>=limit){$('video').pause();limit=null}
 document.querySelectorAll('.now').forEach(el=>el.style.left=Math.min(100,$('video').currentTime*100/cur.seconds.at(-1))+'%')};
$('tracks').onclick=e=>{if(e.target.dataset.frame!=null){$('video').pause();$('video').currentTime=when(Number(e.target.dataset.frame))+.2/cur.fps}};
$('family').onchange=e=>change(e.target.value);
$('clip').onchange=e=>show(e.target.value);
$('tabs').onclick=e=>{if(e.target.dataset.arm)select(e.target.dataset.arm)};
$('next').onclick=()=>{let c=$('clip');c.selectedIndex=(c.selectedIndex+1)%c.options.length;show(c.value)};
$('families').onclick=e=>{if(e.target.dataset.family){change(e.target.dataset.family);$('family').scrollIntoView({block:'center'})}};
$('gap').onclick=()=>{const v=$('video');v.currentTime=when(widest[0]);limit=when(widest[1])+.4/cur.fps;v.play()};
function step(s){let v=$('video');limit=null;v.pause();v.currentTime=when(Math.min(cur.n-1,Math.max(0,Math.floor(frameAt(v.currentTime))+s)))+.1/cur.fps}
$('prevframe').onclick=()=>step(-1);$('nextframe').onclick=()=>step(1);
$('examples').onclick=e=>{const k=e.target.dataset.clip;if(!k)return;change(clips[k].family);$('clip').value=k;show(k);select('burst')};
const correctCount=c=>Object.values(c.predictions).filter(v=>v[5]===c.truth).length;
const hard=entries.filter(([k,c])=>!!c.truth).sort((a,b)=>correctCount(a[1])-correctCount(b[1]));
$('failure').onclick=()=>{const [k,x]=hard[hardIndex++%hard.length];change(x.family);$('clip').value=k;show(k)};

$('actions').onclick=e=>{
 if(e.target.dataset.event==null)return;
 const a=cur.actions[+e.target.dataset.event];
 $('video').currentTime=Math.max(0,when(a.frame_ids[0])-.3);limit=when(a.frame_ids[1])+.3;$('video').play();
};
function paint(){
 const v=$('video'),s=$('overlay'),a=cur.events[+$('returns').value];
 let svg='';s.innerHTML='';
 if(!$('visible').checked||!v.videoWidth)return;
 const scale=Math.min(v.clientWidth/v.videoWidth,v.clientHeight/v.videoHeight);
 s.style.width=scale*v.videoWidth+'px';s.style.height=scale*v.videoHeight+'px';
 const t=v.currentTime,i=cur.obs.reduce((j,x,k)=>Math.abs(t-when(x))<Math.abs(t-when(cur.obs[j]))?k:j,0);
 for(const [id,x,y,w,h]of cur.boxes[cur.obs[i]]){
  const focus=a&&id===a.id;if($('isolate').checked&&!focus)continue;
  svg+='<rect x="'+(x-w/2)+'" y="'+(y-h/2)+'" width="'+w+'" height="'+h+'" fill="none" stroke="'+(focus?'#ff992f':'#75ffda')+'" stroke-width="'+(focus ? .88 : .34)+'"/><text x="'+(x-w/2)+'" y="'+Math.max(5,y-h/2)+'" font-size="4">'+id+'</text>'
 }
 s.innerHTML=svg;
}
$('returns').onchange=()=>{const a=cur.events[+$('returns').value];if(a){$('video').pause();limit=null;$('video').currentTime=a.seconds+.01;paint()}};
$('replay').onclick=()=>{const a=cur.events[+$('returns').value];if(a){$('video').currentTime=Math.max(0,a.seconds-a.gap-.4);limit=a.seconds+.55;$('video').play()}};
$('isolate').onchange=$('visible').onchange=$('video').onloadedmetadata=$('video').onseeked=paint;
if(typeof window!=='undefined')window.addEventListener('resize',paint);
function update(){paint();if(!$('video').paused)requestAnimationFrame(update)}
$('video').onplay=update;
$('bursts').onclick=e=>{if(e.target.dataset.burst==null)return;const [a,b,c]=cur.bursts[+e.target.dataset.burst].frames;select('burst');$('video').currentTime=Math.max(0,when(a)-.4);limit=when(c)+.4;$('video').play()};
const delta=c=>Object.values(c.predictions).reduce((s,v)=>s+Number(v[5]===c.truth)-Number(v[2]===c.truth),0);
const ranked=entries.slice().sort((a,b)=>delta(a[1])-delta(b[1]));
$('examples').innerHTML='<span class="cap">Inspect</span>'+[[ranked[0][0],'Largest loss'],[ranked.at(-1)[0],'Largest gain'],[hard[0][0],'Fewest correct']].map(([k,label])=>'<button data-clip="'+k+'">'+label+' · '+k+'</button>').join('');
$('examples').innerHTML+=[['r23','Counting outside'],['r19','Four launches'],['r46','Glass shuffle'],['r24','First contact'],['r39','Counting area']].map(([k,l])=>'<button data-clip="'+k+'">'+l+'</button>').join('');
change(fams[0]);
if(typeof location!=='undefined'&&clips[location.hash.slice(1)]){let id=location.hash.slice(1);change(clips[id].family);$('clip').value=id;show(id)}
