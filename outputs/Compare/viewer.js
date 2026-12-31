'use strict';
const $=id=>document.getElementById(id), names=data.names, arms=['direct','tools','memory','evolve'], labels=['Direct','Tools only','Memory + adaptive','Self-evolving'];
const count=rows=>rows.reduce((v,r)=>v+r.correct,0), ratio=rows=>(count(rows)*100/rows.length).toFixed(1)+'%';
const create=(type,parent,txt,cls='')=>{const e=document.createElement(type);e.textContent=txt;e.className=cls;parent.append(e);return e};
const options=(id,keys,fn)=>{const active=$(id).value; $(id).replaceChildren(...keys.map(k=>new Option(fn(k),k)));if(keys.includes(active))$(id).value=active};
let current='evolve',subset=[];
const examples=[
 ['qwen4','shell_game_rotate-0046','Wrong starting cup','The ball is under the lifted center cup at F13. The selected forward region is on the right. It loses the track after F71. The backward track only covers F477 to F408. Qwen4 changed from the correct Right to Center.'],
 ['astra','shell_game_rotate-0047','Correct despite drift','Astra changed from Center to Right. Both trajectories reached the opposite end with warnings. The forward region overlaps multiple cups at F117 and falls from 74 points to five. A correct answer alone does not verify identity.'],
 ['gpt','shell_game-0006','Repeated window','GPT-5.4 mini asked for the last third twice, receiving identical views of F1012 to F1517. It changed from the correct Right to Center.'],
 ['gemini','shell_game-0010','Lost backward track','Flash Lite inspected the last third, then tracked from the left at F1464. Tracking stopped at F1413. Its final answer changed from the correct Right to Left.']
];
for(const [model,clip,name] of examples){
 if(!data.rows.some(r=>r.model===model))continue;
 create('button',$('examples'),name).onclick=()=>{
  $('pool').value='all';$('split').value='all';update();
  $('model').value=model;$('clip').value=clip;current='evolve';update()
 }
}
function update(){
 const pool=$('pool').value,mode=$('split').value;
 subset=data.rows.filter(r=>(pool==='all'||data.group[r.model]===pool)&&(mode==='all'||mode===r.scene||(mode==='other'&&!r.prior_demo)));
 if(!subset.length){$('pool').value='all';return update()}
 const models=[...new Set(subset.map(r=>r.model))], clips=[...new Set(subset.map(r=>r.clip))];
 options('model',models,k=>names[k]);options('clip',clips,k=>k.replace('shell_game_rotate-','Rotating · ').replace('shell_game-','Real · '));
 const sets=arms.map(key=>subset.filter(r=>r.arm===key));
 const ref=sets[0],ev=sets[3],safe=ref.filter(r=>r.truth==='Right').length;
 const diff=count(ev)-count(ref);
 $('lead').textContent=models.length+' models · '+clips.length+' clips each. Self-evolution '+(diff===0?'tied direct':diff>0?'gained '+diff+' correct answers over direct':'scored '+(-diff)+' fewer correct answers than direct')+' on this selection.';
 $('tiles').replaceChildren();
 sets.forEach((s,i)=>{
  const d=create('div',$('tiles'),'','tile');
  create('span',d,labels[i]);create('strong',d,ratio(s));
  create('div',create('div',d,'','track'),'').style.width=ratio(s);create('small',d,count(s)+' / '+s.length+' correct')
 });
 $('denom').textContent='Each cell is out of '+clips.length+'. Rows use the same '+clips.length+' clips.';
 const table=$('ranking');table.replaceChildren();
 const head=create('tr',table,'');['Checkpoint','Direct','Tools','Memory','Evolved'].forEach(k=>create('th',head,k));
 models.forEach((t,i)=>{
  const tr=create('tr',table,'',i&&data.group[t]!==data.group[models[i-1]]?'sep':'');
  tr.classList.toggle('active',t===$('model').value);
  create('button',create('td',tr,''),names[t]).onclick=()=>{$('model').value=t;update();$('review').scrollIntoView({behavior:'smooth'})};
  const scores=sets.map(a=>count(a.filter(r=>r.model===t)));
  scores.forEach(n=>create('td',tr,n,n===scores[0]?'':n>scores[0]?'hot':'cold'))
 });
 const d=$('paired');d.replaceChildren();
 const map=new Map(ref.map(r=>[r.model+r.clip,r.correct]));
 for(const [i,s] of sets.entries()){
  if(!i)continue;
  const win=s.filter(r=>r.correct&&!map.get(r.model+r.clip)).length;
  const loss=s.filter(r=>!r.correct&&map.get(r.model+r.clip)).length;
  const p=create('div',d,'','rule');create('b',p,labels[i]+' vs direct'); create('p',p,win+' fixed · '+loss+' regressed · '+(s.length-loss-win)+' unchanged')
 }
 const n=ev.reduce((b,r)=>b+r.flow,0),lost=ev.reduce((b,r)=>b+r.lost,0),dup=ev.filter(r=>r.duplicate).length;
 $('recommend').textContent='Always choosing Right scores '+safe+'/'+ref.length+'. In the evolved condition '+lost+' of '+n+' selected tracks ended early. '+dup+' of '+ref.length+' trials repeated the same time window.';
 inspect()
}
function inspect(){
 const group=subset.filter(r=>r.clip===$('clip').value&&r.model===$('model').value);
 const r=group.find(x=>x.arm===current);
 const ex=examples.find(e=>e[0]===r.model&&e[1]===r.clip);
 const panel=data.rows.filter(x=>x.model===r.model&&x.arm===current);
 const frequency=key=>Math.max(...[...new Set(panel.map(x=>x[key]))].map(value=>panel.filter(x=>x[key]===value).length));
 $('caseNote').textContent=ex ? 'Direct vs evolved · '+ex[3] : 'Across the full 12-clip panel in this condition, the most common option letter was chosen '+frequency('letter')+' times and the most common screen position '+frequency('prediction')+' times.';
 $('question').textContent=r.question;
 const movie='../VSTAT/videos/'+r.clip+'.mp4';
 if($('original').clipKey!==r.clip){$('original').clipKey=r.clip;$('original').src=movie;$('videoLink').href=movie}
 $('truth').textContent='Reference answer · '+r.truth+(r.prior_demo?'   /   Previous workbench demo':'');
 $('tabs').replaceChildren();
 group.forEach((x,i)=>{
  const b=create('button',$('tabs'),labels[arms.indexOf(x.arm)],x.arm===current?'active':'');
  b.onclick=()=>{current=x.arm;inspect()};create('small',b,(x.correct?'✓ ':'✕ ')+x.prediction,x.correct?'yes':'no')
 });
 $('diagnosis').textContent=(r.choices?'Actions '+r.choices.split('').join(' → ')+' · ':'')+r.seen+' distinct displayed frames · largest gap '+r.gap+' frames'+(r.policy?' · sampler '+r.policy+' · guidance '+r.guidance:'')+(r.duplicate?' · repeated window':'')+(r.lost?' · track lost':'');
 $('images').replaceChildren();
 r.sheets.forEach((hash,i)=>{
  const fig=create('figure',$('images'),'');
  const caption=i===0?'Overview · 12 frames':i===3?'Retrieved anchors · one row per action':'Action '+i+' · '+r.summaries[i-1];
  create('figcaption',fig,caption);
  const link=create('a',fig,'');link.href='cache/'+hash+'.jpg';link.target='_blank';link.rel='noopener';
  const image=new Image();image.alt=caption;image.src=link.href;link.append(image)
 });
 $('trace').textContent='Overview frames '+r.indices.join(', ')+'\n\n'+r.prompt
}
$('next').onclick=()=>{
 const rows=subset.filter(r=>r.arm==='evolve'&&r.model===$('model').value);
 const i=rows.findIndex(r=>r.clip===$('clip').value),next=rows.slice(i+1).concat(rows.slice(0,i+1)).find(r=>!r.correct);
 if(next){$('clip').value=next.clip;current='evolve';inspect()}
};
for(const id of ['pool','split','model'])$(id).onchange=update;
$('clip').onchange=inspect;update();

