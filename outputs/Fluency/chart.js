/* Rows are drawn exclusively from paired, fully scored observations in the local study. */
(()=>{
"use strict";
const content=JSON.parse(document.getElementById("figures").textContent);
const get=k=>document.getElementById(k);
const set=(k,v)=>{get(k).textContent=v};
const labels={independent:"Separate",conditional:"Prefix",joint:"Joint",followup:"Reminder",direct:"Direct ID"};
const reasons={fixed:"ID pair fixed",lost:"ID pair lost",fixed_rule:"Rule pair fixed",lost_rule:"Rule pair lost",accidental:"Right IDs, wrong rule",wrong:"Wrong ID",invalid:"Unusable reply",exact:"Both rules right",correct_id:"Both IDs right"};
const word=(n,unit)=>n.toLocaleString("en-US")+" "+unit+(n===1?"":"s");
const pct=(n,d)=>(100*n/d).toFixed(1)+"%";
function choose(k,allowed){
  const a=get(k);
  for(const opt of a.options)opt.disabled=!allowed.includes(opt.value);
  if(!allowed.includes(a.value))a.value=allowed[0];
  a.disabled=allowed.length===1;
  return a.value;
}
function render(){
  const tag=get("tag").value,qty=get("quantity").value;
  const reply=choose("reply",tag==="qwen"?["main","extra","restricted","tie","free"]:["main","extra"]);
  const media=choose("evidence",reply==="main"?["matched","text","other","bare","wrong","names"]:["matched"]);
  const early=!["main","extra"].includes(reply);
  const task=choose("task",!early&&media==="matched"?["questions","copy"]:["questions"]);
  const key=[tag,reply,media,task,qty].join("/");
  const rows=content[key],methods=Object.keys(labels).filter(k=>rows[k]);
  let selected=choose("inspect",methods);
  if(methods.length>1&&get("inspect").dataset.alone==="yes"&&methods.includes("conditional")){
    get("inspect").value="conditional";selected="conditional";
  }
  get("inspect").dataset.alone=methods.length===1?"yes":"no";
  const count=rows[methods[0]].n;
  const num=task==="copy"?1:early?2:3;
  const target=qty==="all"?" × 4 quantities":"";
  set("scope",word(count,"pair")+" per method · 160 recordings × "+word(num,task==="copy"?"supplied rule per direction":"wording")+" × 2 playbacks"+target+".");
  const legend={a:"correct rules",b:"correct IDs by another rule",d:"correct direct IDs",c:"wrong IDs",e:"unusable replies"};
  function bar(m){
    const r=rows[m];
    const parts={a:r.exact,b:r.incidental,d:m==="direct"?r.answers:0,c:r.valid-r.answers,e:r.n-r.valid};
    const spans=Object.entries(parts).filter(([k,n])=>n).map(([k,n])=>'<span class="'+k+'" style="width:'+(100*n/r.n)+'%" title="'+legend[k]+' · '+n+'"></span>').join("");
    const desc=Object.entries(parts).map(([k,n])=>n+" "+legend[k]).join(", ");
    const exact=m==="direct"?"—":pct(r.exact,r.n);
    return '<div class="series'+(m===selected?" current":"")+'"><div class="slabel">'+labels[m]+'</div><div class="band" role="img" aria-label="'+desc+'">'+spans+'</div><div class="score"><small>Rules </small>'+exact+'</div><div class="score"><small>IDs </small>'+pct(r.answers,r.n)+'</div><div class="score"><small>Every ID </small>'+r.strictID+'/160</div></div>';
  }
  get("bars").innerHTML='<div class="series colheads"><div>Method</div><div>Share of opposite pairs</div><div>Rules</div><div>IDs</div><div>Every ID</div></div>'+methods.map(bar).join("");
  const t=rows[selected];
  const result=(selected==="direct"?"":word(t.exact,"exact pair")+". ")+t.answers.toLocaleString("en-US")+" of "+word(t.n,"pair")+" returned both correct IDs. ";
  const shift=(selected==="independent"||!rows.independent)?"":"Compared with Separate, "+labels[selected]+" fixed "+t.fixed+" ID pairs and lost "+t.lost+". ";
  set("detail",result+shift+word(t.n-t.valid,"pair")+" had an unusable reply.");
  get("examples").innerHTML=Object.entries(t.samples).map(([k,url])=>'<a href="'+url+'">'+reasons[k]+' <span>↗</span></a>').join("");
  const note=task==="copy"?"The comparison and quantity were supplied. This is a copying control. ":early?"The two original wordings give four pairs per quantity on each recording. ":reply==="extra"?(tag==="qwen"?"Qwen receives the same sentence instruction before the question. ":"SmolVLM2 sees a list of English phrases before the question. "):"";
  set("scopeNotes",note+"Each bar counts both directions together. “Every ID” counts recordings with no ID errors across all "+2*count/160+" questions in this view. Direct answers have no observable rule. The example links open individual recordings.");
}
for(const k of ["tag","quantity","reply","evidence","task","inspect"])get(k).addEventListener("change",render);
render();
})();
