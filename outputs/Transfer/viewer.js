'use strict';
const $=id=>document.getElementById(id),{clips,models,arms,summary,paired}=study;
const titles=['Uniform','Raw','Learned'],names={cup_stacking:'Cup stacking',morse:'Morse flashes',keyboard:'Keyboard',numberpad:'Number pad',shuffle_puzzle:'Shuffle puzzle',funnel_ball:'Funnel ball',rotor:'Simulation · Rotors',cascade:'Simulation · Dominoes'};
const score=(family,method)=>summary.find(x=>x.family===family&&x.model==='all'&&x.method===method);
const pair=f=>paired.find(x=>x.family===f&&x.model==='all'&&x.baseline==='raw');
const form=x=>Number(x).toFixed(1), frac=x=>x.correct+'/'+x.n, pct=x=>form(x.accuracy)+'%';
const entries=Object.entries(clips);
function table(headers,rows){return '<table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
$('intro').textContent='One frozen memory system, six video question families and '+(Number(score('all','raw').n)/24)+' models. The learned selector recovered '+pair('all').gained+' answers and lost '+pair('all').lost+' compared with the same optimizer using raw differences.';
$('cards').innerHTML=arms.map((m,i)=>{const v=score('all',m);return '<article><div class="cap">'+titles[i]+'</div><div class="num">'+pct(v)+'</div><small>'+frac(v)+' correct</small></article>'}).join('');
const fams=Object.keys(names);
$('family').innerHTML=fams.map(f=>'<option value="'+f+'">'+names[f]+'</option>').join('');
$('families').innerHTML=table(['Activity',...titles,'Gained','Lost','Change'],fams.filter(f=>pair(f)).map(f=>['<button class="go" data-family="'+f+'">'+names[f]+'</button>',...arms.map(m=>frac(score(f,m))),pair(f).gained,pair(f).lost,form(pair(f).delta)+' pp']));
let cur,active='learned';
function select(method){
 active=method;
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
 $('question').textContent=c.question||'This motion family was excluded from training. We measured visual reconstruction and retrieval without asking any questions.';
 $('answer').textContent=c.truth?'Correct option  ·  '+c.truth:'';
 const rows=Object.entries(c.predictions).map(([m,r])=>[models[m],...r.map(x=>'<b class="'+(x===c.truth?'good':'bad')+'">&nbsp;'+x+'&nbsp;</b>')]);
 $('responses').innerHTML=rows.length?table(['Model',...titles],rows)+'<p class="muted">Green indicates a correct answer. A question mark means an invalid response.</p>':'';
 const vals=[['Pixel error','mae'],['Detail loss','detail_loss'],['Longest gap (s)','gap_seconds'],['Time recall','pixel_recall']];
 $('metrics').innerHTML='<h2>Memory quality</h2>'+table(['Metric',...titles],vals.map(([name,x])=>[name,...arms.map(a=>x==='pixel_recall'?form(+c.quality[a][x]*100)+'%':Number(c.quality[a][x]).toFixed(2))]));
 $('hint').textContent='Error and loss are lower when stored frames better reconstruct the video. Time recall measures how often a pixel lookup finds a frame within one twelfth of the clip duration.';
 select(active);
}
function change(f){
 $('family').value=f;
 const options=entries.filter(([k,c])=>c.family===f);
 $('clip').innerHTML=options.map(([k,c])=>'<option value="'+k+'">'+k+'</option>').join('');
 show(options[0][0]);
}
$('video').ontimeupdate=()=>document.querySelectorAll('.now').forEach(el=>el.style.left=Math.min(100,$('video').currentTime*cur.fps*100/(cur.n-1))+'%');
$('tracks').onclick=e=>{if(e.target.dataset.frame!=null){$('video').pause();$('video').currentTime=(Number(e.target.dataset.frame)+.2)/cur.fps}};
$('family').onchange=e=>change(e.target.value);
$('clip').onchange=e=>show(e.target.value);
$('tabs').onclick=e=>{if(e.target.dataset.arm)select(e.target.dataset.arm)};
$('next').onclick=()=>{let c=$('clip');c.selectedIndex=(c.selectedIndex+1)%c.options.length;show(c.value)};
$('families').onclick=e=>{if(e.target.dataset.family){change(e.target.dataset.family);$('family').scrollIntoView({block:'center'})}};
change('cup_stacking');
