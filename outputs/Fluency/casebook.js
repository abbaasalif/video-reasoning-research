/* E39 evidence viewer. All results are local. Every decision links to its saved slots. */
"use strict";
const el = id => document.getElementById(id);
const labels = {start:"start time",end:"finish time",length:"duration",count:"count"};
const short = {start:"Start",end:"Finish",length:"Active",count:"Count"};
const order = {min:"smaller",max:"larger"};
const action = {independent:"Separate",conditional:"Prefix",joint:"Joint",followup:"Reminder",direct:"Direct ID"};
const explain = {
  independent:"The model chooses a comparison and a column in separate requests.",
  conditional:"The first choice is shared with Separate. The same model completes an answer beginning with its chosen comparison.",
  joint:"The model names a comparison and a column together.",
  followup:"The second request quotes the model’s first choice and asks for the column.",
  direct:"The model names the winning action itself. We cannot observe its calculation."
};
const ids = ["clip","reader","mode","input","play","word","field"];
const ordinary = ["main","extra"];
const hiddenLog = ["bare","names","wrong"];
const safe = v => String(v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const text = (id,v) => {el(id).textContent=v};
const legacy = m => !ordinary.includes(m);
const closed = m => m==="restricted"||m==="tie";
const names = (f,o) => (order[o]||"…")+" "+(labels[f]||"…");
const failure = {cap:"Hit token limit",malformed:"Unparsed"};
let data,record,keys,op="max",images=[],zoom=0;
const pending=new Set();
function mask(id, allowed, fallback){
  const node=el(id);
  for(const opt of node.options)opt.disabled=!allowed.includes(opt.value);
  if(!allowed.includes(node.value))node.value=fallback||allowed[0];
  node.disabled=allowed.length===1;
}
function normalize(){
  mask("reader",Array.from(new Set(data.modes.map(p=>p[1]))));
  const reader=el("reader").value;
  const modes=data.modes.filter(p=>p[1]===reader).map(p=>p[0]);
  if(reader==="qwen")modes.push("restricted","tie","free");
  mask("mode",modes);
  const mode=el("mode").value;
  mask("input",mode==="main"?["matched","text","other","bare","wrong","names"]:["matched"]);
  const media=el("input").value;
  mask("word",legacy(mode)?["short","alternate"]:media==="matched"?["short","alternate","new","copy"]:["short","alternate","new"]);
  mask("field",data.fields);
  mask("play",["forward","reverse"]);
  mask("clip",keys);
  const clip=el("clip").value;
  el("prev").disabled=keys.indexOf(clip)===0;
  el("next").disabled=keys.indexOf(clip)===keys.length-1;
  const s=Object.fromEntries(ids.map(k=>[k,el(k).value]));
  s.op=op;
  const address="#"+ids.map(k=>s[k]).join("/")+"/"+op;
  if(location.hash!==address){
    try {history.replaceState(null,"",address)} catch {location.hash=address}
  }
  return s;
}
function request(){
  const s=normalize();
  if(record&&record.id===s.clip){el("error").hidden=true;show(s);return}
  text("error","Loading "+s.clip+"…");
  el("error").hidden=false;
  if(pending.has(s.clip))return;
  pending.add(s.clip);
  const script=document.createElement("script");
  script.src="cases/"+s.clip+".js";
  script.onerror=()=>{
    pending.delete(s.clip);script.remove();
    if(el("clip").value===s.clip){
      text("error","Could not load "+s.clip+". Keep Explore.html, cases and sheets in the same folder.");
      el("error").hidden=false;
    }
  };
  script.onload=()=>script.remove();
  document.head.appendChild(script);
}
function loadEvidence(one){
  pending.delete(one.id);
  if(!data||one.id!==el("clip").value)return;
  record=one;
  el("error").hidden=true;
  show(normalize());
}
function fromHash(){
  const values=location.hash.slice(1).split("/");
  ids.forEach((k,i)=>{if(values[i])el(k).value=values[i]});
  op=values[ids.length]==="min"?"min":"max";
  request();
}
function loadIndex(meta){
  data=meta;keys=Object.keys(meta.items);
  for(const k of keys)el("clip").add(new Option(k,k));
  for(const id of ids)el(id).addEventListener("change",request);
  for(const [id,step] of [["prev",-1],["next",1]])el(id).onclick=()=>{
    const key=keys[keys.indexOf(el("clip").value)+step];
    if(key){el("clip").value=key;request()}
  };
  for(const id of ["min","max"])el(id).onclick=()=>{op=id;request()};
  el("close").onclick=()=>el("zoom").close();
  el("back").onclick=()=>enlarge(zoom-1);
  el("ahead").onclick=()=>enlarge(zoom+1);
  el("zoom").onkeydown=e=>{
    if(e.key==="ArrowLeft"&&zoom>0)enlarge(zoom-1);
    if(e.key==="ArrowRight"&&zoom<images.length-1)enlarge(zoom+1);
  };
  if(meta.preview){
    text("eyebrow","Preview · one recording · Qwen3-VL 2B");
    text("home","Study protocol");
    el("home").href="../../../outputs/Fluency/protocol.md";
    for(const link of document.querySelectorAll("footer a")){
      const path=link.getAttribute("href");
      if(path==="README.md")link.href="../../../outputs/Fluency/registration.json";
      else link.href="../../../outputs/Fluency/"+path;
      if(path==="README.md")link.textContent="Study registration";
    }
  }
  window.addEventListener("hashchange",fromHash);
  fromHash();
}
function calculate(item,reverse){
  return item.events.map(e=>{
    const spans=reverse?e.spans.slice().reverse().map(([a,b])=>[item.frames-1-b,item.frames-1-a]):e.spans;
    return {...e,spans,start:spans[0][0],end:spans[spans.length-1][1],length:spans.reduce((acc,[a,b])=>acc+b-a+1,0),count:spans.length};
  });
}
function heading(s){
  const high=s.op==="max";
  const arr={
    start:["Which action starts earlier?","Which action starts later?"],
    end:["Which action finishes earlier?","Which action finishes later?"],
    length:["Which action lasts less time?","Which action lasts more time?"],
    count:["Which action happens fewer times?","Which action happens more times?"]
  };
  document.querySelector("h1").textContent=s.word==="copy"?"Can the model repeat the rule?":arr[s.field][+high];
  const choices={length:["Shorter","Longer"],count:["Fewer","More"]}[s.field]||["Earlier","Later"];
  ["min","max"].forEach((k,i)=>{text(k,choices[i]);el(k).setAttribute("aria-pressed",String(k===s.op))});
  const item=data.items[s.clip];
  text("source",s.clip+" · "+item.source+" · "+s.play+" playback · "+(s.word==="copy"?"Copy control":"Question"));
  const prompt=s.word==="copy"?"The requested operation is given. Use the "+names(s.field,s.op)+".":data.wordings[s.word][s.field][+high];
  text("question","Compare ID "+item.ids[0]+" with ID "+item.ids[1]+". "+prompt);
}
function plot(s,item,events,win){
  const visible=!hiddenLog.includes(s.input);
  text("logtitle",visible?"Values given to the model":"Reference values hidden from the model");
  text("context",item.frames+" frames · "+Number(item.fps).toFixed(2)+" fps · "+(item.camera?"Moving camera":"Fixed camera"));
  el("tracks").innerHTML=events.map((e,i)=>{
    const segments=e.spans.map(([a,b])=>'<div class="segment" title="'+a+'–'+b+'" style="left:'+100*a/item.frames+'%;width:'+100*(b-a+1)/item.frames+'%"></div>').join("");
    const cols=data.fields.map(k=>'<div class="num '+(k===s.field?e.id===win.id?"winner":"highlight":"")+'"><small>'+short[k]+'</small>'+e[k]+'</div>').join("");
    return '<div class="track" style="--series:'+(i?"#345993":"#04746a")+'"><div class="event"><span class="label">'+safe(e.id)+'</span>'+safe(e.title)+'</div><div class="rail"><div class="duration" role="img" aria-label="Active frames '+e.spans.map(p=>p.join(" to ")).join(", ")+'">'+segments+'</div><div class="ruler"><span>0</span><span>Frame '+(item.frames-1)+'</span></div></div><div class="nums">'+cols+'</div></div>';
  }).join("");
  const loose=events.find(e=>e.id!==win.id);
  const unit=s.field==="count"?"occurrences":s.field==="length"?"active frames":"frame indices";
  el("answer").innerHTML='<strong>Answer &nbsp; '+safe(win.id)+'</strong><span>Choose the '+names(s.field,s.op)+'.</span><span>'+win[s.field]+(s.op==="max"?" &gt; ":" &lt; ")+loose[s.field]+' &nbsp; ('+unit+')</span>';
}
function getForced(options,mode){
  const pairs=Object.entries(options);
  if(mode==="tie")pairs.reverse();
  return pairs.find(p=>p[1]===Math.max(...pairs.map(p=>p[1])))[0];
}
function callView(p,index,s,lead){
  const [prompt,prefix,answer,stop,nt,gen,options]=p.replies[index];
  const forced=closed(s.mode);
  const chosen=forced?getForced(options,s.mode):answer;
  const style=prefix?'<span class="prefill" title="Supplied at the start of the assistant reply">'+safe(prefix)+'</span>':"";
  const scores=options?'<div>'+Object.entries(options).map(([k,v])=>'<span class="rank">'+safe(k.trim())+' &nbsp; '+Number(v).toFixed(3)+'</span>').join("")+'</div>':"";
  const summary=forced?"Highest allowed token score"+(s.mode==="tie"?" · last on tie":" · first on tie"):stop==="cap"?"Capped reply":"End of reply";
  const measured=forced?"1 scored":gen+" generated";
  return '<div class="call"><div class="lead">'+safe(lead)+' · slot '+index+'</div><div class="reply">'+style+safe(chosen)+(chosen===""?"<em> (empty)</em>":"")+'</div><p class="meta">'+summary+' · '+nt+' input tokens · '+measured+'</p>'+scores+'<details><summary>Show request'+(prefix?" and prefix":"")+'</summary><pre>'+safe(p.prompts[prompt])+'</pre>'+(prefix?'<p>Beginning of reply supplied by the harness</p><pre>'+safe(prefix)+'</pre>':"")+'</details></div>';
}
function method(p,s,key,value,opposite){
  const [q,o,id,exact,ok,reason,slots]=value;
  const both=ok&&opposite[4],bothRule=exact&&opposite[3];
  const lookup=key==="direct";
  const caption=lookup?"ID only":q||o?names(q,o):"—";
  const state=ok?lookup||exact?"pass":"lucky":"wrong";
  const label=reason!=="valid"?failure[reason]:ok?lookup?"Right ID":exact?"Right rule + ID":"Right ID only":"Wrong ID";
  const detail=slots.map((slot,i)=>callView(p,slot,s,slots.length>1||["independent","conditional","followup"].includes(key)?"Call "+(i+1):"Model reply")).join("");
  const mark=both?bothRule?"Both rules + IDs":"Both IDs":"Pair failed";
  return '<div class="method"><div class="summary"><strong>'+action[key]+'</strong><div><small>Rule</small>'+safe(caption)+'</div><div class="id"><small>ID</small>'+safe(id==="INVALID"?"—":id)+'</div><span class="tag '+state+'">'+label+'</span><div class="both '+(both?"good":"")+'">'+mark+'</div></div><details><summary>Read '+(slots.length===1?"the response":"both responses")+'</summary><p>'+explain[key]+'</p><div class="trace">'+detail+'</div></details></div>';
}
function decisions(p,s){
  const stem=[s.mode,s.input,s.play,s.word,s.field].join("/")+"/";
  const rows=p.results[stem+s.op],opp=p.results[stem+(s.op==="min"?"max":"min")];
  const area=legacy(s.mode)?"legacy":s.mode;
  const probes=p.probes[[area,s.input,s.play,s.word,s.field,s.op].join("/")];
  const kind=s.mode==="extra"?data.styles.extra[s.reader]:s.mode==="main"?data.styles.main[s.reader]:"";
  const syntax=hiddenLog.includes(s.input)?"Action ID only":s.mode==="free"?"Free completion of the E38 request":closed(s.mode)?"Highest allowed token score":kind==="list"?"Listed phrases · question last":kind==="last"?"One sentence · question last":"One sentence · instructions last";
  text("syntax",syntax);
  text("about",(s.word==="copy"?"The calculation was supplied. This measures copying. ":hiddenLog.includes(s.input)?"The model knew both action names and their IDs. ":"For each rule, the computer returns the ID from the verified log. ")+"The final column checks both opposite questions on this same evidence.");
  const header='<div class="summary cols"><span>Method</span><span>Selected rule</span><span>ID</span><span>This question</span><span>Opposite pair</span></div>';
  el("decisions").innerHTML=header+Object.entries(rows).map(([key,v])=>method(p,s,key,v,opp[key])).join("");
  let comparison="The answer ID is read directly from the model’s reply.";
  if(rows.conditional){
    const [a,b]=[rows.independent,rows.conditional];
    const c=a[1]?("Both methods chose “"+order[a[1]]+"”. "):"The shared first reply could not be read. ";
    const d=a[5]!=="valid"||b[5]!=="valid"?"An incomplete rule earns no credit.":a[0]===b[0]?"Both used "+labels[a[0]]+".":"The prefix changed the column from "+labels[a[0]]+" to "+labels[b[0]]+".";
    comparison=c+d+" Text shaded blue was supplied by the harness.";
  }
  if(closed(s.mode))comparison+=" Only one allowed token is scored at each step. The free reply is available in the E38 free generation view.";
  text("compare",comparison);
  el("probes").open=false;
  el("probes").hidden=!probes;
  el("branches").innerHTML=probes?'<div class="trace">'+Object.entries(probes).map(([part,num])=>callView(p,num,s,part==="o_first"?"Joint request":(part.startsWith("ask_")?"Reminder":"Prefix")+" · "+order[part.split("_").pop()])).join("")+'</div>':"";
}
function background(k,j){
  return 'background-image:url("sheets/'+k+'.jpg");background-position:'+(j%5)*25+'% '+Math.floor(j/5)*50+'%';
}
function enlarge(i){
  if(i<0||i>=images.length)return;
  zoom=i;
  const entry=images[i];text("zoomtitle",entry.title);
  el("bigframe").style.cssText=entry.css;
  el("back").disabled=i===0;el("ahead").disabled=i===images.length-1;
  if(!el("zoom").open)el("zoom").showModal();
}
function frames(s,item){
  const donor=["other","wrong"].includes(s.input),none=["names","text"].includes(s.input);
  const key=donor?item.donor:s.clip;
  const values=donor?item.other_samples:item.indices;
  text("frametitle",none?"Reference frames · hidden from the model":donor?"Unrelated frames shown to the model":"Frames shown to the model");
  text("imagedetails",key+" · "+s.play+" playback");
  text("imagecaption",(none?"This was a text-only request. ":donor?"These images came from a different recording. The reference action labels stayed fixed. ":"The selection includes the midpoint of every annotated occurrence. ")+"Numbers below the frames refer to the original video. Select any frame to enlarge it.");
  images=values.map((v,j)=>({number:v,title:key+" · source frame "+v,css:background(key,j)}));
  if(s.play==="reverse")images.reverse();
  el("strip").innerHTML=images.map(v=>'<button class="frame" aria-label="Enlarge '+v.title+'"><div style="'+v.css.replaceAll('"',"'")+'"></div><span>Frame '+v.number+'</span></button>').join("");
  [...el("strip").children].forEach((b,i)=>b.onclick=()=>enlarge(i));
}
function show(s){
  const item=data.items[s.clip],events=calculate(item,s.play==="reverse");
  const win=events[+(s.op==="max"?events[0][s.field]<events[1][s.field]:events[0][s.field]>events[1][s.field])];
  const p=record[(s.mode==="extra"?"extra":"main")+"_"+s.reader];
  heading(s);plot(s,item,events,win);decisions(p,s);frames(s,item);
}
