'use strict';
const assert=require('assert'),fs=require('fs'),vm=require('vm');
const read=p=>fs.readFileSync(p,'utf8'),html=read('Study.html'),script=read('timeline.js')+'\n'+read('viewer.js'),study=JSON.parse(read('data.js').slice(12,-1)),seen=new Set();
class Element{
 constructor(tag){this.tag=tag;this.value='';this.children=[];this.style={};this.textContent=''}
 set src(v){assert(fs.existsSync(v),v);seen.add(v);this.source=v}
 get src(){return this.source}
 append(...items){this.children.push(...items)}
 replaceChildren(...items){this.children=items;if(items[0] instanceof Option)this.value=items[0].value}
 scrollIntoView(){} pause(){} play(){return Promise.resolve()}
}
class Option extends Element{constructor(text,v){super('option');this.textContent=text;this.value=v}}
const el={};
for(let [,id] of html.matchAll(/ id="([^"]+)"/g))el[id]=new Element(id);
Object.assign(el.pool,{value:'all'});el.query.value='all';el.metric.value='single';el.speed.value='0.5';
vm.runInNewContext(script,{study,Option,document:{getElementById:id=>el[id],createElement:tag=>new Element(tag)},URLSearchParams,location:{search:'?clip=r05&model=gpt&arm=timeline'},cancelAnimationFrame:()=>{},requestAnimationFrame:()=>{}});
assert.equal(el.clip.value,'r05');assert(el.text.textContent.startsWith('Sensor log'));
const select=(id,v)=>{el[id].value=v;el[id].onchange()};
let n=0;
for(let t of new Set(study.rows.map(x=>x.tag))){
 select('model',t);
 for(let k in study.clips){
  select('pair',study.clips[k].pair);select('clip',k);el.reveal.onclick();
  for(let [i,m]of Object.keys(study.methods).entries()){
   el.methods.children[i].onclick();let row=study.rows.find(x=>x.tag===t&&x.arm===m&&x.clip===k);
   for(let [j,r]of row.steps.entries()){
    if(row.steps.length>1)el.steps.children[j].onclick();
    n++;assert.equal(el.text.textContent,r.prompt);assert.equal(el.reply.textContent,r.output||'(empty)');
    assert.deepEqual(el.views.children.map(link=>link.children[0].src),r.images.map(h=>'cache/'+h+'.jpg'))
   }
  }
 }
}
for(let c of new Set(study.rows.map(r=>r.cohort)))for(let q of ['before','after','duration','all'])for(let m of ['both','single']){
 select('pool',c);select('query',q);select('metric',m);el.next.onclick();el.miss.onclick();el.step.onclick();el.prev.onclick();
 const sub=study.rows.filter(r=>r.cohort===c&&(q==='all'||r.query===q));
 let last=el.scores.children.at(-1);
 for(let [i,a]of Object.keys(study.methods).entries()){
  let count=0,acc={};
  for(let v of sub.filter(r=>r.arm===a&&r.correct)){
   let key=v.tag+'-'+v.pair;if(m==='single'||acc[key])count++;acc[key]=true
  }
  assert.equal(+last.children[i+1].textContent,count)
 }
}
assert.equal(n,study.rows.length/8*11);console.log(n,'turns',seen.size,'assets, paired and single filters verified')

