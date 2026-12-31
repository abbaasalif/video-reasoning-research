'use strict';
const D=STUDY,$=id=>document.getElementById(id),keys=Object.keys(D.questions),models=Object.keys(D.models),methods=Object.keys(D.methods);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const options=o=>Object.entries(o).map(([k,v])=>'<option value="'+k+'">'+esc(v)+'</option>').join('');
let m=models[0],k=keys[0],a='adapter',clip='',list=keys;
function jump(t){$('player').pause();$('player').currentTime=t}
function choose(model,arm){m=model;a=arm;$('filter').value='all';refresh()}
function refresh(){
 const f=$('filter').value;
 list=keys.filter(j=>{const r=D.out[m][j];return {all:true,gain:r.adapter.ok&&!r.simulation.ok,loss:r.simulation.ok&&!r.adapter.ok,fail:methods.every(x=>!r[x].ok),guided:r.adaptguide.ok&&!r.guided.ok,temporal:D.info[j].stratum==='temporal',random:D.info[j].stratum==='random'}[f]});
 if(!list.length){list=keys;$('filter').value='all';$('filter').options[0].textContent='No matches · showing all'}else $('filter').options[0].textContent='All questions';
 if(!list.includes(k))k=list[0];
 $('question').innerHTML=options(Object.fromEntries(list.map(i=>[i,i+' · '+D.questions[i].stem])));$('model').value=m;draw()
}
function draw(){
 const v=k.slice(0,-1),row=D.out[m][k],r=row[a],q=D.questions[k],truth=D.keys[k],p=D.routes[v][r.route],base=D.routes[v].initial,info=D.info[k],g=D.scores[0];
 $('question').value=k;
 $('metrics').innerHTML=methods.map(b=>'<button onclick="a=\''+b+'\';draw()" class="'+(a===b?'selected':'')+'">'+D.methods[b]+'<b>'+(100*g[b]/g.total).toFixed(1)+'%</b><small>'+g[b]+' / '+g.total+'</small></button>').join('');
 $('caption').textContent=k+'  /  '+D.models[m]+'  /  '+D.methods[a];
 $('stem').textContent=q.stem;
 $('options').innerHTML=q.question.slice(q.stem.length+1).split(/\n(?=\([ABC]\) )/).map((t,i)=>{let c='ABC'[i];return '<p class="'+(truth===c?'ok':c===r.answer?'no':'')+'">'+esc(t)+(c===truth?' · key':'')+(c===r.answer?' · selected':'')+'</p>'}).join('');
 $('outcome').textContent='Uniform '+row.uniform.answer+' · Frozen '+row.simulation.answer+' · Adapter '+row.adapter.answer+' · Guided adapter '+row.adaptguide.answer+'.';
 $('span').textContent='Panel: '+info.stratum+' · '+info.tags+' · '+info.source;
 if(v!==clip){clip=v;$('player').src='videos/'+v+'.mp4'}
 $('actions').textContent=D.events[v].map(e=>e.frame_ids.join('–')+'   '+e.label).join('\n')||'No published action intervals';
 $('note').textContent='Reader request: '+(D.plans[m][k]==='?'?'invalid, used the unguided selections':'segment '+D.plans[m][k]+' of 8')+'. Published labels below were used only in the audit.';
 $('method').textContent=D.methods[a]+'  /  '+p.frames.length+' frames';
 const render=p=>p.hashes.map((h,i)=>'<img alt="Sheet '+(i+1)+'" src="cache/'+h+'.jpg"><div class="times">'+p.seconds.slice(i*8,i*8+8).map((t,j)=>'<button class="'+(base.frames.includes(p.frames[i*8+j])?'':'added')+'" onclick="jump('+t+')">'+t.toFixed(2)+'s</button>').join('')+'</div>').join('');
 const b=a==='adaptguide'?'guided':a==='simulation'?'adapter':'simulation',other=D.routes[v][row[b].route];
 $('images').innerHTML=render(p);$('compare').innerHTML=render(other);
 $('pair').textContent=D.methods[b]+' · '+p.frames.filter(x=>other.frames.includes(x)).length+' of 16 frames shared';
 $('matrix').innerHTML='<table><tr><th>Reader</th>'+methods.map((b,i)=>'<th title="'+D.methods[b]+'">'+(i+1)+'</th>').join('')+'</tr>'+models.map(t=>'<tr><th>'+esc(D.models[t])+'</th>'+methods.map(b=>{let o=D.out[t][k][b];return '<td><button title="'+D.methods[b]+'" class="'+(o.ok?'ok':'no')+(t===m&&b===a?' selected':'')+'" onclick="choose(\''+t+'\',\''+b+'\')">'+o.answer+'</button></td>'}).join('')+'</tr>').join('')+'</table>';
}
$('count').textContent='64 recordings · 128 questions · '+models.length+' of 12 models complete';
$('model').innerHTML=options(D.models);$('filter').value='all';
$('legend').textContent=methods.map((b,i)=>(i+1)+' '+D.methods[b]).join(' · ');
$('model').onchange=()=>{m=$('model').value;refresh()};$('question').onchange=()=>{k=$('question').value;draw()};$('filter').onchange=refresh;
$('partner').onclick=()=>{k=k.slice(0,-1)+(k.endsWith('x')?'y':'x');$('filter').value='all';refresh()};
for(const [id,n]of [['prev',-1],['next',1]])$(id).onclick=()=>{k=list[(list.indexOf(k)+list.length+n)%list.length];draw()};
if(typeof location!=='undefined'){let [id,t,b]=location.hash.slice(1).split('/');if(keys.includes(id))k=id;if(models.includes(t))m=t;if(methods.includes(b))a=b}
refresh();
