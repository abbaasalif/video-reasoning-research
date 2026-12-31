'use strict';
const $=k=>document.getElementById(k), val=k=>$(k).value, num=k=>Number(val(k)), set=(k,t)=>$(k).textContent=t;
const view=$('view'), ctx=view.getContext('2d'), full=[0,0,1,1];
let clip='',session='desk',state,frame=0,box=full,picture,selected=null,drag,artifact=null,epoch=0,seq=0,busy=false;
const url=(p,q={})=>'/'+p+'?'+new URLSearchParams({clip,session,...q});
const notice=(t,warning=false)=>{$('notice').className=warning?'warn':'';set('notice',t)};
const guard=f=>async(...a)=>{try{await f(...a)}catch(e){notice(e.message,true)}};
function btn(id,t,f,cls=''){
 const b=document.createElement('button');b.textContent=t;b.onclick=guard(f);b.className=cls;$(id).append(b);return b
}
async function api(path,q,post){
 const v=epoch,r=await fetch(url(path,q),post?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(post)}:{});
 const x=await r.json(); if(v!==epoch) throw Error('Workspace changed.');if(!r.ok)throw Error(x.error);return x
}
function options(id,list,active){
 $(id).replaceChildren(...list.map(x=>new Option(x==='desk'?'Editing desk':x,x)));$(id).value=active
}
function paint(){
 if(!picture)return;
 const w=view.width,h=view.height,[a,b,c,d]=box,x=a*w,y=b*h,W=(c-a)*w,H=(d-b)*h;
 ctx.drawImage(picture,0,0);
 if(val('style')==='focus'){ctx.fillStyle='#000a';ctx.fillRect(0,0,w,h);ctx.drawImage(picture,x,y,W,H,x,y,W,H)}
 if(val('style')==='mask'){ctx.fillStyle='#121212';ctx.fillRect(x,y,W,H)}
 ctx.strokeStyle='#ffe14c';ctx.lineWidth=Math.max(2,w/320);ctx.strokeRect(x,y,W,H);
 set('coords',box.every((v,i)=>v===full[i])?'Drag to mark a region':box.map(v=>v.toFixed(3)).join('   ·   '))
}
function jump(i,newbox){
 let old=frame;frame=Math.max(0,Math.min(state.info.frames-1,i));$('seek').value=frame;
 if(newbox)box=newbox;
 if((num('from')===old&&num('through')===old)||frame<num('from')||frame>num('through'))$('from').value=$('through').value=frame;
 set('where','F'+frame+'  /  '+(state.info.frames-1)+'   ·   '+(frame/state.info.fps).toFixed(2)+' s');
 const token=++seq,img=new Image();picture=null;drag=null;
 img.onload=()=>{if(token!==seq)return;view.width=img.width;view.height=img.height;picture=img;paint()};
 img.onerror=()=>{if(token===seq)notice('Cannot load source frame',true)};img.src=url('frame',{f:frame})
}
function point(e){
 const r=view.getBoundingClientRect();return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height].map(v=>+Math.min(1,Math.max(v,0)).toFixed(5))
}
view.onpointerdown=e=>{if(!picture)return;view.setPointerCapture(e.pointerId);drag={p:point(e),prev:box}};
view.onpointermove=e=>{if(!drag)return;let [a,b]=drag.p,[x,y]=point(e);box=[Math.min(a,x),Math.min(b,y),Math.max(a,x),Math.max(b,y)];paint()};
view.onpointerup=view.onpointercancel=()=>{if(!drag)return;if((box[2]-box[0])*state.info.width<4||(box[3]-box[1])*state.info.height<4)box=drag.prev;drag=null;paint()};
$('seek').oninput=()=>jump(num('seek'));$('prev').onclick=()=>jump(frame-1);$('next').onclick=()=>jump(frame+1);
$('whole').onclick=()=>{box=full;paint()};$('style').onchange=paint;
function library(rows=state.cards.filter(r=>r.status!=='rejected')){
 set('library','');set('count',rows.length+' of '+state.cards.length+' cards');
 if(!rows.length)set('library','No matching cards.');
 for(const r of rows){
  const b=btn('library','',()=>choose(r),'card'+(selected?.card===r.card?' on':''));
  const img=new Image();img.src=url('crop',{rev:r.rev});img.alt='';b.append(img);
  const body=document.createElement('span'),name=document.createElement('strong');
  name.textContent='#'+r.card+'  '+r.label;body.append(name,'F'+r.start+'–'+r.end+' · '+r.status+' · v'+r.rev+(r.similarity!=null?' · '+r.similarity.toFixed(2):'')+'\n'+r.note);b.append(body)
 }
}
function display(x){
 const r=x.result,t=x.request?.tool||x.tool;artifact=x.image_sha256?x.call:null;$('attach').checked=false;
 $('artifact').hidden=!artifact;
 if(artifact)$('artifact').src=$('artLink').href=url('image',{id:artifact});else $('artLink').removeAttribute('href');
 let s='#'+x.call+'  ·  '+t;
 if(r.frames)s+='  ·  '+r.frames.length+' frames';
 if(r.mode)s+='  ·  '+r.mode+'  ·  policy v'+r.version+'  ·  page '+(r.page+1)+'/'+r.pages;
 if(r.last)s+='  ·  '+r.check+'  ·  '+(r.lost_at!=null?'lost at F'+r.lost_at:'through F'+r.last.frame)+'  ·  reverse error '+(r.cycle_error_px??'unavailable')+' px';
 if(r.cards)s+='  ·  '+r.cards.length+' matches';
 if(r.label)s+='  ·  '+r.label+'  ·  v'+r.rev;
 set('resultText',s);set('json',JSON.stringify(x,null,2));set('hits','');
 for(const m of r.hits||r.samples||[])btn('hits','F'+m.frame+(m.correlation!=null?' · '+m.correlation.toFixed(2):''),()=>{jump(m.frame,m.box);$('attach').checked=true;notice('Region loaded. Check the pixels before saving.')});
 if(r.frames){
  if(r.mode){
   const points=[r.start,...r.frames,r.end],gap=Math.max(...points.slice(1).map((v,i)=>v-points[i]));
   set('gaps',r.count+' views · longest gap '+gap+' frames ('+(gap/state.info.fps).toFixed(2)+' s) · '+r.mode+(r.winner?' · '+r.winner:''))
  }else set('gaps','');
  set('samples','');for(const i of r.frames)btn('samples','F'+i,()=>jump(i));
  if(session==='desk'&&r.pages>1)for(let i=0;i<r.pages;i++)if(i!==r.page)btn('hits','Page '+(i+1),()=>act({...x.request,page:i}))
 }
}
function drawState(){
 const {info,cards,calls,sessions,steps}=state;options('sessions',sessions,session);
 const read=session!=='desk';$('editor').hidden=read;
 for(const id of ['sample','run','find'])$(id).disabled=read;
 $('seek').max=info.frames-1;set('length',info.width+' × '+info.height+'  ·  '+info.fps+' fps');
 set('markers','');for(const r of cards.filter(c=>c.status!=='rejected')){
  let b=btn('markers','',()=>choose(r));b.title=r.label+' · F'+r.frame;b.style.left=100*r.start/info.frames+'%';b.style.width=100*(r.end-r.start+1)/info.frames+'%'
 }
 library();set('calls',calls.length+' calls');set('log','');
 for(const x of calls){
  const b=btn('log','',()=>{display(x);if(x.request.frame!=null)jump(x.request.frame,x.request.box||full);else if(x.result.frames?.length)jump(x.result.frames[0],full);$('resultText').scrollIntoView({block:'nearest'})},'entry');
  const n=document.createElement('b'),d=document.createElement('span');n.textContent='#'+x.call;
  d.textContent=x.request.tool+'   '+(x.result.label||x.result.mode||x.result.check||'')+(x.request.frame!=null?'  ·  F'+x.request.frame:'');b.append(n,d)
 }
 const f=steps.at(-1)?.response.final;
 set('final',f?f.answer+'\n'+(f.uncertainty||'')+'\nEvidence '+f.evidence.map(i=>'#'+i).join(', '):read?'No final answer.':'')
}
async function act(q){
 if(busy)throw Error('Wait for the current operation.');busy=true;notice('Processing '+q.tool+'…');
 try{
  let x=await api('act',{},q);x.request=q;state=await api('state');drawState();display(x);
  notice('Saved call #'+x.call+'. Select any investigation entry to replay its evidence.');return x.result
 }finally{busy=false}
}
async function choose(r){
 selected=r||null;set('history','');$('fork').hidden=!r;$('attach').checked=false;
 set('editTitle',r?'Card #'+r.card+'  ·  v'+r.rev:'Save an observation');set('save',r?'Save revision':'Save to memory');
 $('label').value=r?.label||'';$('note').value=r?.note||'';$('style').value=r?.style||'outline';$('status').value=r?.status||'observation';$('conf').value=r?.confidence??.5;
 if(r)jump(r.frame,r.box);else {box=full;paint()}
 $('from').value=r?.start??frame;$('through').value=r?.end??frame;library();
 if(!r)return;
 const hit=state.calls.find(c=>c.result.rev===r.rev);if(hit)display(hit);
 const hist=await api('history',{card:r.card});if(selected!==r)return;
 if(r.evidence)btn('history','View evidence #'+r.evidence,()=>display(state.calls.find(c=>c.call===r.evidence)||{call:r.evidence,tool:'artifact',image_sha256:true,result:{}}));
 for(const old of hist.slice(1)){
  const b=btn('history','Restore v'+old.rev,async()=>choose(await act({tool:'restore',card:r.card,expected:r.rev,revision:old.rev})));
  b.title=old.label+' · F'+old.frame+' · '+old.note
 }
}
async function save(fork=false){
 let q={tool:selected?'edit':'remember',frame,box,label:val('label').trim(),note:val('note'),style:val('style'),status:fork?'hypothesis':val('status'),confidence:num('conf'),start:num('from'),end:num('through')};
 if(selected)Object.assign(q,{card:selected.card,expected:selected.rev,fork});
 if($('attach').checked){if(!artifact)throw Error('View an image result first.');q.evidence=artifact}
 await choose(await act(q))
}
$('new').onclick=guard(()=>choose());$('save').onclick=guard(()=>save());$('fork').onclick=guard(()=>save(true));
$('sample').onclick=guard(()=>act({tool:'sample',mode:val('mode'),budget:num('budget'),...(val('scope')==='window'?{start:num('from'),end:num('through')}:{})}));
$('mode').onchange=()=>$('budget').disabled=val('mode')==='fps1';
$('tool').onchange=()=>{$('pipeline').hidden=val('tool')!=='cv';$('targetLabel').hidden=!$('pipeline').hidden};
$('run').onclick=guard(async()=>{
 const t=val('tool'),end=num('end'),q={tool:t,box};
 if(t==='cv')Object.assign(q,{frame,ops:JSON.parse(val('ops'))});
 if(t==='diff')q.frames=[frame,end];
 if(t==='flow')Object.assign(q,{frame,end});
 if(t==='match'||t==='frames')Object.assign(q,{start:Math.min(frame,end),end:Math.max(frame,end)});
 if(t==='match')q.frame=frame;
 await act(q)
});
$('find').onclick=guard(async()=>{
 const mode=val('filter'),q={tool:'recall',query:val('search'),limit:12};
 if(mode==='similar')Object.assign(q,{frame,box});else if(mode==='rejected')q.status=mode;else if(mode!=='all')q[mode]=frame;
 library((await act(q)).cards)
});
$('search').onkeydown=e=>{if(e.key==='Enter')$('find').click()};
$('reset').onclick=()=>{$('search').value='';$('filter').value='all';library()};
async function openDesk(name='desk'){
 epoch++;session=name;clip=val('clips');selected=null;artifact=null;state=await api('state');drawState();
 $('artifact').hidden=true;set('resultText','Draw a box above and run a tool.');$('end').value=Math.min(35,state.info.frames-1);
 for(const id of ['samples','hits','json','gaps'])set(id,'');
 $('reset').click();jump(0,full);await choose(state.cards.find(c=>c.status!=='rejected'));
 if(state.calls.length)display(state.calls[0]);
 notice(session==='desk'?'Drag on the video to mark a region. Save observations or select a card to revise it.':'Read-only run. Select an investigation entry to inspect the visual evidence.')
}
$('sessions').onchange=guard(()=>openDesk(val('sessions')));$('clips').onchange=guard(()=>openDesk());
guard(async()=>{const list=await api('clips');options('clips',list,list[0]);await openDesk()})();

