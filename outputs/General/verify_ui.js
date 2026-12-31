'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const read=p=>fs.readFileSync(p,'utf8'),el={},data=JSON.parse(read('data.js').slice('const data='.length,-1)),seen=new Set();
class Element{
 constructor(tag){this.tag=tag;this.value='';this.children=[];this.style={}}
 set src(v){assert(fs.existsSync(v),v);seen.add(v);this.source=v}
 get src(){return this.source}
 append(...items){this.children.push(...items)}
 replaceChildren(...items){this.children=items;if(items[0] instanceof Option)this.value=items[0].value}
 scrollIntoView(){}
}
class Option extends Element{constructor(text,v){super('option');this.textContent=text;this.value=v}}
for(let [,id] of read('Study.html').matchAll(/ id="([^"]+)"/g)) el[id]=new Element(id);
el.pool.value='all';el.scoring.value='strict';
vm.runInNewContext(read('viewer.js'),{data,Option,Image:Element,document:{createElement:tag=>new Element(tag),getElementById:id=>el[id]}});
console.log(el.lead.textContent);
const select=(id,v)=>{el[id].value=v;el[id].onchange()};
let turns=0;
for(let t of new Set(data.rows.map(r=>r.model))){
 select('model',t);
 for(let k in data.clips){
  select('clip',k);
  for(let [i,a] of data.methods.entries()){
   el.methods.children[i].onclick();
   let r=data.rows.find(r=>r.model===t&&r.clip===k&&r.method===a);
   for(let [j,s] of r.trace.entries()){
    el.steps.children[j].onclick();turns++;
    assert.strictEqual(s.prompt,el.prompt.textContent);
    assert.strictEqual(s.reply||'(empty)',el.reply.textContent);
    assert.deepEqual(el.media.children.filter(x=>x.tag==='figure').map(x=>x.children[1].children[0].src),s.images)
   }
  }
 }
}
for(let pool of new Set(data.rows.map(r=>r.group))){
 select('pool',pool);
 for(let f in data.families){
  select('family',f);select('scoring','audit');el.persist.onclick();el.next.onclick();el.loss.onclick();
  select('base','dense');select('compare','memory');select('scoring','strict');
  assert(!el.gains.children[0].textContent.includes('NaN'))
 }
}
assert.equal(turns,data.rows.length/8*17);
console.log('Validated',turns,'turns and',seen.size,'media paths')

