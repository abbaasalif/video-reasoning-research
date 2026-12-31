'use strict';
const $=id=>document.getElementById(id), names=data.names, arms=['direct','tools','memory','evolve','hidden'], labels=['Direct','Tools only','Memory','Evolved','No end text'];
const count=rows=>rows.reduce((v,r)=>v+r.correct,0), ratio=rows=>(count(rows)*100/rows.length).toFixed(1)+'%';
const create=(type,parent,txt,cls='')=>{const e=document.createElement(type);e.textContent=txt;e.className=cls;parent.append(e);return e};
const options=(id,keys,fn)=>{const active=$(id).value; $(id).replaceChildren(...keys.map(k=>new Option(fn(k),k)));if(keys.includes(active))$(id).value=active};
let current='evolve',subset=[];
const examples=data.examples;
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
 const head=create('tr',table,'');['Checkpoint','Direct','Tools','Memory','Evolved','No end text'].forEach(k=>create('th',head,k));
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
 const tr=ev.filter(r=>r.tracker===r.truth).length;
 $('recommend').textContent='Choosing Right every time scores '+safe+'/'+ref.length+'. The revised tracker alone scores '+tr/models.length+'/'+clips.length+'. Evolved answers match it '+ev.filter(r=>r.agreement).length+'/'+ev.length+' times. '+ev.filter(r=>r.fallback).length+' evolved trials needed a substitute action.';
 const tbl=$('trackers');tbl.replaceChildren();
 const th=create('tr',tbl,'');
 ['Clip','Truth','Forward','Reverse','Revised','DINO only','DINO gated','ARC','Coverage','Direct','Evolved'].forEach(x=>create('th',th,x));
 const bykey=['forward','reverse','stitched','appearance','gated','arc'];
 for(const k of clips){
   const v=data.clips[k],row=create('tr',tbl,'');
   create('button',create('td',row,''),v.short).onclick=()=>{$('clip').value=k;inspect();$('review').scrollIntoView({behavior:'smooth'})};
   create('td',row,v.truth);
   bykey.forEach(key=>create('td',row,v[key],v[key]==='Lost'?'':v[key]===v.truth?'hot':'cold'));
   create('td',row,Math.round(100*v.arc_fraction)+'%');
   for(const group of [ref,ev])create('td',row,count(group.filter(r=>r.clip===k))+'/'+models.length)
 }
 const total=create('tr',tbl,'');create('th',total,'Correct');create('th',total,'');
 for(const key of bykey)create('th',total,clips.filter(k=>data.clips[k][key]===data.clips[k].truth).length+'/'+clips.length);
 create('th',total,'');create('th',total,count(ref));create('th',total,count(ev));
 inspect()
}
function drawPath(v){
 const canvas=$('trajectory'),p=canvas.getContext?.('2d');if(!p)return;
 const movie=$('original'),W=canvas.width,H=canvas.height;
 const seek=f=>{movie.currentTime=f/v.fps;$('read').textContent='F'+f+'  ·  '+(f/v.fps).toFixed(2)+' seconds'};
 const x=i=>i*W/(v.paths[0].length-1);
 p.clearRect(0,0,W,H);
 p.fillStyle='rgba(255,172,94,.20)';
 for(const [a,b] of v.disputed)p.fillRect(x(a),0,x(b-a),H);
 for(const [i,path] of v.paths.entries()){
   p.strokeStyle=['#f6ac66','#82b9ff','#6eeac4'][i];p.lineWidth=i===2?2.6:1.5;
   p.beginPath();path.forEach((val,j)=>p.lineTo(x(j),H-8-val*(H-16)));p.stroke()
 }
 canvas.onclick=e=>seek(Math.round(e.offsetX/canvas.clientWidth*(v.paths[0].length-1))+v.offset);
 $('read').textContent='Tracking begins at F'+v.offset+' · '+v.conflicts+' disputed intervals · '+v.edits+' reverse replacements';
 $('interval').replaceChildren();
 for(const f of v.risk_frames.split(' '))create('button',$('interval'),'Risk · F'+f).onclick=()=>seek(Number(f));
 for(const [a,b] of v.disputed)create('button',$('interval'),'F'+(a+v.offset)+'–'+(b+v.offset)).onclick=()=>seek(a+v.offset)
}
function inspect(){
 const group=subset.filter(r=>r.clip===$('clip').value&&r.model===$('model').value);
 const r=group.find(x=>x.arm===current);
 const ex=examples.find(e=>e[0]===r.model&&e[1]===r.clip);
 const panel=data.rows.filter(x=>x.model===r.model&&x.arm===current);
 const frequency=key=>Math.max(...[...new Set(panel.map(x=>x[key]))].map(value=>panel.filter(x=>x[key]===value).length));
 $('caseNote').textContent=ex ? 'Trajectory review · '+ex[3] : 'Across the full 12-clip panel in this condition, the most common option letter was chosen '+frequency('letter')+' times and the most common screen position '+frequency('prediction')+' times.';
 $('question').textContent=r.question;
 const movie='../VSTAT/videos/'+r.clip+'.mp4';
 if($('original').clipKey!==r.clip){$('original').clipKey=r.clip;$('original').src=movie;$('videoLink').href=movie}
 drawPath(data.clips[r.clip]);$('output').textContent=r.output;
 $('truth').textContent='Reference answer · '+r.truth+(r.prior_demo?'   /   Previous workbench demo':'');
 $('tabs').replaceChildren();
 group.forEach((x,i)=>{
  const b=create('button',$('tabs'),labels[arms.indexOf(x.arm)],x.arm===current?'active':'');
  b.onclick=()=>{current=x.arm;inspect()};create('small',b,(x.correct?'✓ ':'✕ ')+x.prediction,x.correct?'yes':'no')
 });
 $('diagnosis').textContent=(r.choices?'Executed '+r.choices.split('').join(' → ')+' · ':'')+r.seen+' displayed frames · maximum gap '+r.gap+' frames'+(r.guidance?' · guidance '+r.guidance:'')+(r.fallback?' · requested '+r.requested+' · fallback used':'')+' · '+r.diagnosis+(r.previous?' · prior run '+r.previous:'');
 $('images').replaceChildren();
 r.sheets.forEach((hash,i)=>{
  const fig=create('figure',$('images'),'');
  const caption=i===0?'Overview · 12 frames':i===3?'Memory · revised path above a single sweep':'Action '+i+' · '+r.summaries[i-1];
  create('figcaption',fig,caption);
  const link=create('a',fig,'');link.href='cache/'+hash+'.jpg';link.target='_blank';link.rel='noopener';
  const image=new Image();image.alt=caption;image.src=link.href;link.append(image)
 });
 $('trace').textContent='Overview frames '+r.indices.join(', ')+'\n\n'+r.prompt
}
$('next').onclick=()=>{
 const rows=subset.filter(r=>r.arm==='evolve'&&r.model===$('model').value);
 const i=rows.findIndex(r=>r.clip===$('clip').value),next=rows.slice(i+1).concat(rows.slice(0,i+1)).find(r=>!r.correct);
 if(next){$('clip').value=next.clip;current='evolve';inspect()}else{$('caseNote').textContent='All evolved answers for this model and selection were correct.'}
};
for(const id of ['pool','split','model'])$(id).onchange=update;
$('clip').onchange=inspect;update();

