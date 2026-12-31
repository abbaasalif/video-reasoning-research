/* Run the shipped viewer against every case offline. Only a small in-memory DOM is needed. */
const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
const read=f=>fs.readFileSync(f,"utf8");
const intro=read("Explore.html"),head=newNode();
function newNode(){
  return {options:[],children:[],events:{},value:"",style:{},setAttribute(k,v){this[k]=v},
    addEventListener(k,f){this.events[k]=f},add(o){this.options.push(o);if(!this.value)this.value=o.value},
    showModal(){this.open=true},close(){this.open=false},remove(){},innerHTML:"",textContent:""};
}
const nodes=Object.fromEntries([...intro.matchAll(/\bid="([\w-]+)"/g)].map(x=>[x[1],newNode()]));
for(const [,id,opts] of intro.matchAll(/<select id="([^"]+)">([\s\S]*?)<\/select>/g)){
  for(const [,value] of opts.matchAll(/<option value="([^"]+)">/g))nodes[id].add({value});
}
nodes.strip.children=Array.from({length:15},newNode);
let loaded=0;
const location={hash:""},ctx={
  document:{getElementById:id=>nodes[id],querySelector:()=>head,querySelectorAll:()=>[],createElement:()=>newNode(),head:{appendChild(node){
    const content=read(node.src);
    assert.match(node.src,/^cases\/F\d{3}\.js$/);loaded++;
    ctx.loadEvidence(JSON.parse(content.slice("loadEvidence(".length,-3)));node.onload();
  }}},
  location,history:{replaceState(a,b,h){location.hash=h}},Option:function(text,value){this.text=text;this.value=value},
  window:{addEventListener(){}},assert
};
vm.createContext(ctx);
const run=x=>vm.runInContext(x,ctx,{timeout:240000});
run(read("casebook.js"));run(read("cases/index.js"));
assert.equal(location.hash,"#F001/qwen/main/matched/forward/short/start/max");
assert.match(nodes.answer.innerHTML,/&nbsp; J/);assert.match(nodes.question.textContent,/starts later/);
assert.match(nodes.decisions.innerHTML,/Use the finish time/);assert.match(nodes.compare.textContent,/finish time to duration/);
nodes.min.onclick();assert.match(nodes.answer.innerHTML,/&nbsp; T/);
nodes.strip.children[0].onclick();assert.equal(nodes.zoom.open,true);assert.match(nodes.zoomtitle.textContent,/frame 0$/);
nodes.ahead.onclick();assert.match(nodes.zoomtitle.textContent,/frame 89$/);nodes.close.onclick();assert.equal(nodes.zoom.open,false);
nodes.max.onclick();nodes.play.value="reverse";nodes.play.events.change();nodes.strip.children[0].onclick();assert.match(nodes.zoomtitle.textContent,/frame 846$/);nodes.close.onclick();
if(nodes.clip.options.length>1){nodes.next.onclick();assert.match(location.hash,/^#F002/);nodes.prev.onclick()}
location.hash="#not-a-recording/invalid/no/invalid/reverse/copy/bad/xxx";run("fromHash()");
assert.match(location.hash,/^#F001\/qwen\/main\/matched\/reverse\/copy\/start\/max/);
const test=String.raw`(()=>{
let total=0,dec=0,allSlots=0,paths=0;
for(const k of keys){
  el("clip").value=k;request();assert.equal(k,record.id);
  for(const [stage,reader] of data.modes){
    const p=record[stage+"_"+reader],seen=new Set();
    for(const [path,v] of Object.entries(p.results)){
      const [mode,input,play,word,field,pick]=path.split("/");
      const item=data.items[k];
      const s={clip:k,reader,mode,input,play,word,field,op:pick};
      const vals=calculate(item,play==="reverse");
      const wanted=vals.find(e=>e[field]===Math[pick](...vals.map(a=>a[field]))).id;
      for(const [name,[q,o,id,eq,ok,reason,slots]] of Object.entries(v)){
        assert.equal(ok,Number(id===wanted));
        if(eq!=="")assert.equal(eq,Number(q===field&&o===pick));
        if(eq!==""&&reason==="valid")assert.equal(id,vals.find(e=>e[q]===Math[o](...vals.map(a=>a[q]))).id);
        for(const ix of slots)seen.add(ix);
        dec++;
      }
      const b=p.probes[[legacy(mode)?"legacy":mode,input,play,word,field,pick].join("/")];
      for(const ix of Object.values(b||{}))seen.add(ix);
      if(k===keys[0]||k===keys[keys.length-1]){
        location.hash="#"+k+"/"+reader+"/"+path;fromHash();assert.equal(location.hash,"#"+k+"/"+reader+"/"+path);
        paths++;
      }else show(s);
      assert(el("answer").innerHTML.includes("&nbsp; "+wanted+"</strong>"));
      assert.equal((el("strip").innerHTML.match(/class="frame"/g)||[]).length,15);
      assert.equal((el("decisions").innerHTML.match(/class="method"/g)||[]).length,Object.keys(v).length);
      assert.equal((el("tracks").innerHTML.match(/class="segment"/g)||[]).length,vals[0].count+vals[1].count);
      for(const id of ["decisions","answer","tracks","branches","strip"])assert(!/undefined|NaN|Infinity/.test(el(id).innerHTML),[id,k,path]);
      assert(p.prompts[p.replies[Object.values(v)[0][6][0]][0]].includes(el("question").textContent));
      total++;
    }
    assert.equal(seen.size,p.replies.length);allSlots+=seen.size;
  }
}
return {total,dec,allSlots,paths};
})()`;
const stats=run(test);console.log("Checked viewer cases, decisions, raw slots and navigation paths",stats);
assert.equal(stats.allSlots,nodes.clip.options.length===1?1344:506880);
assert(loaded>=nodes.clip.options.length);
