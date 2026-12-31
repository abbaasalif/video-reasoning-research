'use strict';
const $=id=>document.getElementById(id), {rows,models,families,methods,labels,clips,tools}=data;
function make(p,tag,s,css=''){let e=document.createElement(tag);e.textContent=s;e.className=css;p.append(e);return e}
function options(id,list,title){let prev=$(id).value;$(id).replaceChildren(...list.map(v=>new Option(title(v),v)));if(list.includes(prev))$(id).value=prev}
const uniq=a=>[...new Set(a)],ok=r=>$('scoring').value==='audit'?r.sensitivity_correct:r.correct,choice=r=>($('scoring').value==='audit'?r.sensitivity:r.prediction)||'—',count=a=>a.reduce((s,r)=>s+ok(r),0),pct=a=>(100*count(a)/a.length).toFixed(1)+'%',key=r=>r.model+'-'+r.clip;
let active='evolve',pool=[],sub=[],phase=-1;
options('family',['all',...Object.keys(families)],s=>families[s]||'All six families');
for(const id of ['base','compare'])options(id,methods,m=>labels[m]);
$('base').value='direct';$('compare').value='evolve';
function changes(){
 const a=$('base').value,b=$('compare').value,old=new Map(sub.filter(r=>r.method===a).map(r=>[key(r),ok(r)])),v=sub.filter(r=>r.method===b);
 const fix=v.filter(r=>ok(r)>old.get(key(r))).length,loss=v.filter(r=>ok(r)<old.get(key(r))).length;
 let box=$('gains');box.replaceChildren();
 make(box,'h2',((fix-loss)>0?'+':'')+(100*(fix-loss)/v.length).toFixed(1)+' percentage points');
 make(box,'p',fix+' fixed · '+loss+' regressed · '+(v.length-fix-loss)+' unchanged');
 make(box,'p',v.filter(r=>choice(r)==='—').length+' invalid answers under '+labels[b].toLowerCase()+'.','muted')
}
function matrix(node,keys,title,source,select,selected){
 const grid=$(node);grid.replaceChildren();
 const head=make(grid,'tr','');[node==='models'?'Model':'Family',...methods.map(m=>labels[m]),'Out of'].forEach(x=>make(head,'th',x));
 for(const k of keys){
  const line=make(grid,'tr','',k===selected?'selected':''),r=source(k),n=r.length/methods.length;
  make(make(line,'td',''),'button',title[k]).onclick=()=>select(k);
  const ref=count(r.filter(x=>x.method==='direct'));
  for(const m of methods){const value=count(r.filter(x=>x.method===m));make(line,'td',value,value===ref?'':value>ref?'hot':'cold')}
  make(line,'td',n)
 }
}
function update(){
 pool=rows.filter(r=>$('pool').value==='all'||$('pool').value===r.group);
 sub=pool.filter(r=>$('family').value==='all'||r.family===$('family').value);
 const tags=uniq(sub.map(r=>r.model)),ids=uniq(sub.map(r=>r.clip));
 options('model',tags,t=>models[t]);options('clip',ids,k=>families[clips[k].family]+' · '+k);
 const set=m=>sub.filter(r=>r.method===m),diff=count(set('evolve'))-count(set('direct')),n=set('direct').length;
 $('lead').textContent=tags.length+' models on '+ids.length+' videos each. Evolved assistance got '+count(set('evolve'))+' of '+n+' correct, '+(diff===0?'tying direct answers.':Math.abs(diff)+(diff>0?' more':' fewer')+' than direct answers.');
 $('cards').replaceChildren();$('bars').replaceChildren();
 for(const m of methods){
  const rr=set(m),s=pct(rr);
  if(['direct','dense','memory','evolve'].includes(m)){
   const card=make($('cards'),'div','','card');make(card,'span',labels[m]);make(card,'b',s);make(card,'small',count(rr)+' / '+n+' correct')
  }
  const row=make($('bars'),'div','','measure');make(row,'span',labels[m]);make(make(row,'div','','rail'),'div','','fill').style.width=s;make(row,'b',s)
 }
 matrix('families',Object.keys(families),families,k=>pool.filter(x=>x.family===k),k=>{$('family').value=k;update()},$('family').value);
 matrix('models',tags,models,t=>sub.filter(x=>x.model===t),t=>{$('model').value=t;update();$('detail').scrollIntoView()},$('model').value);
 $('modeltip').textContent='Each row uses the same '+ids.length+' videos. Select a model to inspect its evidence.';
 changes();detail()
}
function detail(){
 const t=$('model').value,k=$('clip').value,v=clips[k],rr=sub.filter(x=>x.model===t&&x.clip===k),r=rr.find(x=>x.method===active);
 $('info').textContent=families[r.family]+' · '+v.n+' source frames · '+(v.n/v.fps).toFixed(1)+' s · '+models[t];
 $('question').textContent=v.question;$('truth').textContent='Reference answer  '+v.answer+' · '+v.choices['ABCD'.indexOf(v.answer)];
 if($('video').key!==k){$('video').src='videos/'+k+'.mp4';$('video').key=k;$('mp4').href=$('video').src}
 $('methods').replaceChildren();
 for(const x of rr){
  const tab=make($('methods'),'button',labels[x.method],active===x.method?'active':'');
  make(tab,'span',(ok(x)?'✓ ':'✕ ')+choice(x),ok(x)?'yes':'no');
  tab.onclick=()=>{active=x.method;phase=-1;detail()}
 }
 const vis=rr.filter(x=>x.method!=='blind'),hits=count(vis),bad=vis.filter(x=>choice(x)==='—').length;
 $('pattern').textContent=(hits===0?'All seven visual methods missed.':hits+' of seven visual methods correct.')+' '+bad+' invalid visual replies. '+(ok(rr.find(x=>x.method==='blind'))?'Question-only answer was correct.':'Question-only answer scored zero.');
 let note=[r.calls+' model turn'+(r.calls===1?'':'s'),r.panels+' final panels',r.timestamps+' indexed times'];
 if(r.actions)note.push(r.actions.split('').map(a=>tools[a]).join(' → '));
 if(r.edit)note.push(r.revisions+' of 2 records revised');
 if(r.fallback)note.push(r.fallback+' fallback decisions');
 if(r.program)note.push('Program '+(r.executed?'ran':'failed')+' · '+r.program);
 if(r.invalid)note.push('Unparsed under frozen rule');
 $('evidence').textContent=note.join('   ·   ');
 let idx=phase<0?r.trace.length-1:Math.min(phase,r.trace.length-1);
 $('steps').replaceChildren();
 r.trace.forEach((j,i)=>{
  const name=j.step===4?'Final answer':j.step===3?'Review memory':r.method==='python'?'Write code':'Inspection '+j.step;
  let tab=make($('steps'),'button',name,i===idx?'active':'');tab.onclick=()=>{phase=i;detail()}
 });
 const step=r.trace[idx];
 $('prompt').textContent=step.prompt;$('reply').textContent=step.reply||'(empty)';
 const media=$('media');media.replaceChildren();
 if(!step.images.length)make(media,'p','Question only. No images supplied.','muted');
 step.images.forEach((path,i)=>{
  const box=make(media,'figure',''),title=r.method==='dense'?'Uniform sheet '+(i+1):!i?'Overview':r.method==='python'?'Program output':'Inspection '+i+(step.journal[i-1]?' · v'+step.journal[i-1].version:'');
  make(box,'figcaption',title);const a=make(box,'a','');a.href=path;a.target='_blank';a.rel='noopener';const im=new Image();im.alt=title;im.src=path;a.append(im)
 })
}
function findError(regression){
 const group=sub.filter(r=>r.model===$('model').value&&r.method===active);
 const prior=new Map(sub.filter(r=>r.model===$('model').value&&r.method==='direct').map(x=>[x.clip,ok(x)]));
 const i=group.findIndex(r=>r.clip===$('clip').value),hit=group.slice(i+1).concat(group.slice(0,i+1)).find(x=>!ok(x)&&(!regression||prior.get(x.clip)));
 if(hit){$('clip').value=hit.clip;phase=-1;detail()}else $('info').textContent='No '+(regression?'regressions from direct':'errors')+' in this selection.'
}
for(const id of ['family','model','pool','scoring'])$(id).onchange=()=>{phase=-1;update()};
for(const id of ['base','compare'])$(id).onchange=changes;
$('clip').onchange=()=>{phase=-1;detail()};$('next').onclick=()=>findError(false);$('loss').onclick=()=>findError(true);update();
function persistentMiss(){
 const t=$('model').value,group=sub.filter(r=>r.model===t&&r.method!=='blind'),ids=uniq(group.map(r=>r.clip)),i=ids.indexOf($('clip').value);
 const hit=ids.slice(i+1).concat(ids.slice(0,i+1)).find(k=>!group.some(r=>r.clip===k&&ok(r)));
 if(hit){$('clip').value=hit;if(active==='blind')active='evolve';phase=-1;detail()}
 else $('info').textContent='No seven-way visual misses for this model in the current selection.'
}
$('persist').onclick=persistentMiss;

if(typeof location!=='undefined'){
 const args=new URLSearchParams(location.search),t=args.get('model'),k=args.get('clip'),a=args.get('method');
 if(rows.some(x=>x.model===t&&x.clip===k&&x.method===a)){
  $('model').value=t;$('clip').value=k;active=a;phase=-1;update();$('detail').scrollIntoView()
 }
}
