'use strict';
const $=id=>document.getElementById(id),{clips,models,arms,summary,paired}=study;
const titles=['Uniform','Raw','Initial','Trained'],names={make_coffee:'Coffee preparation',block_counting:'Block manipulation',book:'Page turns',hockey:'Hockey',packing_order:'Packing',tighten_untighten:'Tightening and loosening',spring:'Simulation · Springs',shutter:'Simulation · Shutter'};
const cues={permanence:'Hidden position',identity:'Identity',temporal:'Midpoint',physics:'Near future',memory:'Retrieval'};
const score=(family,method)=>summary.find(x=>x.family===family&&x.model==='all'&&x.method===method);
const pair=f=>paired.find(x=>x.family===f&&x.model==='all'&&x.baseline==='raw');
const form=x=>Number(x).toFixed(1), frac=x=>x.correct+'/'+x.n, pct=x=>form(x.accuracy)+'%';
const entries=Object.entries(clips);
function table(headers,rows){return '<table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
$('intro').textContent='One frozen memory system, six video question families and '+(Number(score('all','raw').n)/24)+' models. The trained selector recovered '+pair('all').gained+' answers and lost '+pair('all').lost+' compared with the same optimizer using raw differences.';
$('cards').innerHTML=arms.map((m,i)=>{const v=score('all',m);return '<article><div class="cap">'+titles[i]+'</div><div class="num">'+pct(v)+'</div><small>'+frac(v)+' correct</small></article>'}).join('');
const fams=Object.keys(names);
$('family').innerHTML=fams.map(f=>'<option value="'+f+'">'+names[f]+'</option>').join('');
$('families').innerHTML=table(['Activity',...titles,'Gained','Lost','Change'],fams.filter(f=>pair(f)).map(f=>['<button class="go" data-family="'+f+'">'+names[f]+'</button>',...arms.map(m=>frac(score(f,m))),pair(f).gained,pair(f).lost,form(pair(f).delta)+' pp']));
let cur,active='learned',limit=null,widest,hardIndex=0;
function select(method){
 active=method;limit=null;
 const a=cur.picks[active];
 widest=a.slice(1).map((e,j)=>[a[j],e]).sort((l,r)=>r[1]-r[0]-l[1]+l[0])[0];
 $('gapdescription').textContent=titles[arms.indexOf(active)]+' selection · '+((widest[1]-widest[0])/cur.fps).toFixed(2)+' seconds between F'+widest[0]+' and F'+widest[1]+'. Replay shows the source interval, including frames the model missed.';
 document.querySelectorAll('.trackrow').forEach((e,i)=>e.dataset.active=String(arms[i]===active));

 const path='cache/'+cur.panels[method]+'.jpg';
 $('sheet').src=path;$('full').href=path;
 $('frameids').textContent='Source frames  ·  '+cur.picks[method].join('  /  ');
 $('tabs').innerHTML=arms.map((m,i)=>'<button data-arm="'+m+'" aria-pressed="'+(m===method)+'">'+titles[i]+'</button>').join('');
}
function show(key){
 cur=clips[key];const c=cur,video=$('video');video.src=c.file;
 $('cliplabel').textContent=names[c.family]+' / '+key;
 $('caption').textContent=c.n+' frames  ·  '+(c.n/c.fps).toFixed(2)+' s  ·  Select a mark to seek to that frame.';
 $('tracks').innerHTML=arms.map((m,i)=>'<div class="trackrow"><span>'+titles[i]+'</span><div class="rail">'+c.picks[m].map(n=>'<button data-frame="'+n+'" style="left:'+100*n/(c.n-1)+'%" title="Frame '+n+'" aria-label="'+titles[i]+' frame '+n+'"></button>').join('')+'<i class="now"></i></div></div>').join('');
 $('question').textContent=c.question||'This motion family was excluded from training. We measured motion forecasting and visual correspondence without asking any questions.';
 $('answer').textContent=c.truth?'Correct option  ·  '+c.truth:'';
 const rows=Object.entries(c.predictions).map(([m,r])=>[models[m],...r.map(x=>'<b class="'+(x===c.truth?'good':'bad')+'">&nbsp;'+x+'&nbsp;</b>')]);
 $('responses').innerHTML=rows.length?table(['Model',...titles],rows)+'<p class="muted">Green indicates a correct answer. A question mark means an invalid response.</p>':'';
 const vals=[['Gap (s)','max_gap'],['Shared with raw','overlap_raw'],['Shared with uniform','overlap_uniform']];
 $('metrics').innerHTML='<h2>Sampling</h2>'+table(['Measure',...titles],vals.map(([label,x])=>[label,...arms.map(a=>x==='max_gap'?Number(c.quality[a][x]).toFixed(2):c.quality[a][x])]));
 $('hint').textContent='Gap is the longest time between consecutive observations. Overlap counts identical frame numbers.';
 $('variant').innerHTML=c.family==='shutter'?'<p>Reappearance stress test</p><video muted controls preload="none" width="100%" src="challenge/'+key+'.mp4"></video><small>Same trajectories with matching object colors. This diagnostic did not affect the model inputs.</small>':'';
 $('sparks').innerHTML=Object.entries(c.signals).map(([name,s])=>{
 const points=s.map((v,i)=>[i*500/(s.length-1),28-26*v].join(',')).join(' ');
 return '<div class="spark"><label>'+cues[name]+'</label><svg data-series="'+name+'" viewBox="0 0 500 30" preserveAspectRatio="none"><polygon fill="#cce5da" points="0,30 '+points+' 500,30"/><polyline points="'+points+'" fill="none" stroke="#106453" stroke-width="1.5" vector-effect="non-scaling-stroke"/></svg><output>'+c.omissions[name]+' / 12</output></div>'
 }).join('');
 $('sparks').onclick=e=>{let svg=e.target.closest('svg');if(!svg)return;let b=svg.getBoundingClientRect();let i=Math.round(Math.max(0,Math.min(1,(e.clientX-b.left)/b.width))*(c.candidates.length-1));video.pause();video.currentTime=(c.candidates[i]+.2)/c.fps};
 select(active);
}
function change(f){
 $('family').value=f;
 const options=entries.filter(([k,c])=>c.family===f);
 $('clip').innerHTML=options.map(([k,c])=>'<option value="'+k+'">'+k+'</option>').join('');
 show(options[0][0]);
}
$('video').ontimeupdate=()=>{if(limit!==null && $('video').currentTime>=limit){$('video').pause();limit=null}
 document.querySelectorAll('.now').forEach(el=>el.style.left=Math.min(100,$('video').currentTime*cur.fps*100/(cur.n-1))+'%')};
$('tracks').onclick=e=>{if(e.target.dataset.frame!=null){$('video').pause();$('video').currentTime=(Number(e.target.dataset.frame)+.2)/cur.fps}};
$('family').onchange=e=>change(e.target.value);
$('clip').onchange=e=>show(e.target.value);
$('tabs').onclick=e=>{if(e.target.dataset.arm)select(e.target.dataset.arm)};
$('next').onclick=()=>{let c=$('clip');c.selectedIndex=(c.selectedIndex+1)%c.options.length;show(c.value)};
$('families').onclick=e=>{if(e.target.dataset.family){change(e.target.dataset.family);$('family').scrollIntoView({block:'center'})}};
$('gap').onclick=()=>{const v=$('video');v.currentTime=widest[0]/cur.fps;limit=(widest[1]+.4)/cur.fps;v.play()};
function step(s){let v=$('video');limit=null;v.pause();v.currentTime=(Math.min(cur.n-1,Math.max(0,Math.floor(v.currentTime*cur.fps)+s))+.1)/cur.fps}
$('prevframe').onclick=()=>step(-1);$('nextframe').onclick=()=>step(1);
const correctCount=c=>Object.values(c.predictions).filter(v=>v[3]===c.truth).length;
const hard=entries.filter(([k,c])=>!!c.truth).sort((a,b)=>correctCount(a[1])-correctCount(b[1]));
$('failure').onclick=()=>{const [k,x]=hard[hardIndex++%hard.length];change(x.family);$('clip').value=k;show(k)};
change('make_coffee');
