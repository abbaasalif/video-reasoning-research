'use strict';
const {models,methods,clips,rows,actions}=study,$=id=>document.getElementById(id),unique=a=>[...new Set(a)],make=(p,tag,text='',css='')=>{let x=document.createElement(tag);x.className=css;x.textContent=text;p.append(x);return x};
const input=(id,vals,describe)=>{let old=$(id).value;$(id).replaceChildren(...vals.map(v=>new Option(describe(v),v)));if(vals.includes(old))$(id).value=old};
const pairIds=unique(Object.values(clips).map(x=>x.pair)).sort(),members=id=>Object.keys(clips).filter(k=>clips[k].pair===id).sort((a,b)=>clips[a].variant-clips[b].variant);
const videos=[$('a'),$('b')];
let showing=false, arm='direct',turn=-1,playing=false,raf=0;
const metric=r=>$('metric').value==='both'?r.both:r.correct;
function clock(frame){setClockPosition(frame);
 $('clock').textContent='F'+String(frame).padStart(3,'0')+' · '+(frame/40).toFixed(3)+' s';$('seek').value=frame
}
function pause(){
 playing=false;cancelAnimationFrame(raf);videos.forEach(v=>v.pause());$('play').textContent='Play both'
}
function seek(f){
 pause();f=Math.min(111,Math.max(0,f));videos.forEach(v=>v.currentTime=(f+.1)/40);clock(f)
}
function tick(){
 if(!playing)return;
 let t=videos[0].currentTime;clock(Math.min(111,Math.floor(t*40)));
 if(videos[0].ended||t>=2.798){seek(111);return}
 if(Math.abs(videos[1].currentTime-t)>.035&&!videos[1].seeking)videos[1].currentTime=t;
 raf=requestAnimationFrame(tick)
}
$('play').onclick=async()=>{
 if(playing){seek(+$('seek').value);return}
 if(+$('seek').value>=111)seek(0);
 playing=true;$('play').textContent='Pause';
 try{await Promise.all(videos.map(v=>{v.playbackRate=+$('speed').value;return v.play()}));tick()}catch(e){pause();$('clock').textContent='Check MP4 support.'}
};
$('speed').onchange=()=>videos.forEach(v=>v.playbackRate=+$('speed').value);
$('seek').oninput=()=>seek(+$('seek').value);$('prev').onclick=()=>seek(+$('seek').value-1);$('step').onclick=()=>seek(+$('seek').value+1);
function answers(){
 members($('pair').value).forEach((k,i)=>{
  let c=clips[k],out=$(i?'ab':'aa');out.className=showing?'revealed':'';
  out.textContent=showing?c.answer+' · '+c.choices[c.answer.charCodeAt(0)-65]:'112 frames · 40 fps'
 });
 $('reveal').textContent=showing?'Hide answers':'Show answers'
}
$('reveal').onclick=()=>{showing=!showing;answers()};
function matchPair(){
 pause();clock(0);showing=false;$('truth').open=false;
 let keys=members($('pair').value),[a,b]=keys.map(k=>clips[k]),offset=Math.round(1000*Math.max(...a.start_y.map((x,i)=>Math.abs(x-b.start_y[i]))));
 keys.forEach((k,i)=>{
  videos[i].src='videos/'+k+'.mp4';
  $(i?'lb':'la').textContent=(i?'Changed':'Original')+' · '+k.toUpperCase();
  $(i?'t2':'t1').textContent=clips[k].log
 });
 $('prompt').textContent=a.question.split('\n')[1];
 $('choices').textContent=a.choices.map((x,i)=>'ABCD'[i]+'  '+x).join('     ·     ');
 $('change').textContent='The '+a.changed+' marble starts '+offset+' mm away from its original position. Compare the first crossing of each marble’s center.';
 ruler(keys);input('clip',keys,k=>(clips[k].variant?'Changed ':'Original ')+k.toUpperCase());answers()
}
function view(){
 const k=$('clip').value,tag=$('model').value,c=clips[k],list=rows.filter(x=>x.tag===tag&&x.clip===k);
 const r=list.find(x=>x.arm===arm);
 if(!r)return;
 $('qa').textContent=c.question.split('\n')[1]+'\n'+c.choices.map((s,i)=>'ABCD'[i]+' · '+s).join('      ');
 $('methods').replaceChildren();for(const x of list){
  const b=make($('methods'),'button',methods[x.arm]+' ',x.arm===arm?'active':'');make(b,'span',(x.correct?'✓ ':'× ')+(x.pred||'—'),x.correct?'right':'wrong');
  b.onclick=()=>{turn=-1;arm=x.arm;view()}
 }
 let other=rows.find(x=>x.pair===c.pair&&x.clip!==k&&x.arm===arm&&x.tag===tag);
 $('outcome').textContent='Reference '+c.answer+' · '+c.choices[c.answer.charCodeAt(0)-65]+'    /    '+models[tag]+' answered '+(r.pred||'without a valid letter')+'    /    '+(r.correct+other.correct)+' of 2 correct';
 let info=r.n_frames?[r.n_frames+' distinct indexed frames',r.events_nearby+' of 8 crossing times within 25 ms of a frame']: [arm==='timeline'?'Verified sensor timeline':'No visual evidence'];
 if(r.decisions)info.push(r.decisions.slice(0,2).split('').map(a=>actions[a]).join(' → '),r.revised?'Revised evidence':'Kept both records',r.fallback+' default actions');
 $('trace').textContent=info.join('   ·   ');$('steps').replaceChildren();
 let j=turn<0?r.steps.length-1:Math.min(turn,r.steps.length-1),step=r.steps[j];
 if(r.steps.length>1)r.steps.forEach((x,i)=>make($('steps'),'button',['Inspect 1','Inspect 2','Review','Answer'][i],j===i?'active':'').onclick=()=>{turn=i;view()});
 $('views').replaceChildren();
 for(let h of step.images){
  let link=make($('views'),'a');link.href='cache/'+h+'.jpg';link.target='_blank';link.rel='noopener';let img=make(link,'img');img.src=link.href;img.alt='Evidence for '+k+' under '+methods[arm]
 }
 $('text').textContent=step.prompt;$('reply').textContent=step.output||'(empty)'
}
function update(){
 let team=$('pool').value,task=$('query').value;
 let sub=rows.filter(x=>(team==='all'||team===x.cohort)&&(task==='all'||task===x.query)),tags=unique(sub.map(x=>x.tag));
 input('model',tags,t=>models[t]);
 let lookup=new Map(sub.map(x=>[[x.tag,x.arm,x.clip].join(':'),x]));
 let base=sub.filter(x=>$('metric').value==='single'||!clips[x.clip].variant).map(x=>({...x,both:x.correct*lookup.get([x.tag,x.arm,members(x.pair)[1]].join(':')).correct}));
 let count=(m,t)=>base.filter(x=>x.arm===m&&(!t||x.tag===t)).reduce((n,x)=>n+metric(x),0);
 let n=base.length/Object.keys(methods).length;
 $('cards').replaceChildren();for(let m of ['direct','event','memory','timeline']){
  let el=make($('cards'),'div','','card'),s=count(m);make(el,'span',methods[m]);make(el,'b',(100*s/n).toFixed(1)+'%');make(el,'small',s+' / '+n+' correct')
 }
 $('status').textContent=tags.length+' checkpoints · '+n/tags.length+($('metric').value==='single'?' races per checkpoint':' paired tests per checkpoint')+'. '+(task==='all'?'': 'Results filtered by question type. ');
 let table=$('scores');table.replaceChildren();let head=make(table,'tr');
 for(let s of ['Model',...Object.values(methods),'Out of'])make(head,'th',s);
 for(let t of [...tags,null]){
  let line=make(table,'tr'),first=make(line,'td');if(t){make(first,'button',models[t]).onclick=()=>{$('model').value=t;view();$('evidence').scrollIntoView()}}else first.textContent='Total';
  for(let m in methods){let value=count(m,t),delta=value-count('direct',t);make(line,'td',value,delta>0?'good':delta<0?'bad':'')}
  make(line,'td',t?n/tags.length:n)
 }
 view()
}
function choosePair(id){
 $('pair').value=id;matchPair();turn=-1;view()
}
$('pair').onchange=()=>choosePair($('pair').value);
$('next').onclick=()=>choosePair(pairIds[(pairIds.indexOf($('pair').value)+1)%pairIds.length]);
$('model').onchange=$('clip').onchange=()=>{turn=-1;view()};
$('pool').onchange=$('metric').onchange=update;
$('query').onchange=()=>{let q=$('query').value;if(q!=='all')choosePair(pairIds.find(i=>i.startsWith(q)));update()};
$('miss').onclick=()=>{
 const group=rows.filter(x=>x.tag===$('model').value&&x.arm===arm&&($('query').value==='all'||x.query===$('query').value));
 const idx=group.findIndex(x=>x.clip===$('clip').value),hit=group.slice(idx+1).concat(group.slice(0,idx+1)).find(x=>!x.correct);
 if(!hit){$('trace').textContent='No misses in this selection.';return}
 choosePair(hit.pair);$('clip').value=hit.clip;view()
};
input('pair',pairIds,id=>({before:'Before',after:'After',duration:'Duration'})[id.slice(0,-1)]+' · Pair '+id.slice(-1));
let args=new URLSearchParams(location.search),clip=args.get('clip');
$('pair').value=clips[clip]?.pair||'before2';matchPair();update();
if(clips[clip])$('clip').value=clip;
if(rows.some(r=>r.tag===args.get('model')))$('model').value=args.get('model');
if(Object.keys(methods).includes(args.get('arm')))arm=args.get('arm');
view();

