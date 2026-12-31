// Lightweight offline smoke test of the report logic and every linked image.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const h=fs.readFileSync('Study.html','utf8'), els={};
class Element{
 constructor(){this.children=[];this.value='';this.style={};this.classList={toggle(){}}}
 append(e){this.children.push(e)}
 replaceChildren(...items){this.children=items;if(items[0]?.value)this.value=items[0].value}
 scrollIntoView(){}
}
for(const x of h.matchAll(/id="(\w+)"/g))els[x[1]]=new Element();
els.pool.value=els.split.value='all';
const data0=JSON.parse(h.split('const data=')[1].split(';</script>')[0]);
const env={document:{getElementById:k=>els[k],createElement:()=>new Element()},Option:class{constructor(label,id){this.value=id}},Image:class extends Element{set src(path){assert(fs.existsSync(path),path)}},data:data0};
vm.runInNewContext(fs.readFileSync('viewer.js','utf8'),env);
for(const pool of ['hosted','open','all']){
 for(const split of ['real','rotation','other','all']){
  els.split.value=split;els.pool.value=pool;els.pool.onchange();
  assert.equal(els.tiles.children.length,5);
  assert.equal(els.model.children.length,els.ranking.children.length-1);
  assert.equal(els.clip.children.length,split==='all'?12:split==='other'?10:6);
  for(const m of els.model.children){
   els.model.value=m.value;els.model.onchange();
   for(const c of els.clip.children){
    els.clip.value=c.value;els.clip.onchange();
    assert.equal(els.tabs.children.length,5);
    els.tabs.children.forEach((b,i)=>{b.onclick();assert.equal(els.images.children.length,[1,3,4,4,4][i])});
   }
   els.next.onclick();
  }
 }
}
console.log(data0.rows.length,'trial panels passed')
