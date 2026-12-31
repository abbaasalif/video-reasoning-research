const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('Study.html','utf8'),nodes={};
function element(){return {style:{},children:[],append(x){this.children.push(x)},replaceChildren(...kids){this.children=kids}}}
const document={getElementById(id){assert(html.includes('id="'+id+'"'),id);return nodes[id]??=element()},createElement:element,querySelector(){return element()}};
document.getElementById('where').value='adapter';document.getElementById('filter').value='all';
const extra=`
assert.equal(list.length,128)
for(const a of ['uniform','simulation','adapter']){
  id('where').value=a;let n=0;
  for(const f of ['all','fix','lost','wrong','always','pair']){
    id('filter').value=f;fill();
    if(f==='all'||f==='pair')n+=list.length;
    for(let i=0;i<list.length;i++){
      pos=i;show();
      assert.equal(id('stem').textContent,list[i].question);
      assert.equal(id('res').children.length,(a==='adapter'&&list[i].vision_only)?4:2);
      assert.equal(id('options').children.length,3);
      assert(fs.existsSync(id('one').src));assert(fs.existsSync(id('two').src));
      assert.equal(id('timeline').hidden,f!=='pair')
    }
    if(list.length>0){id('next').onclick();assert.equal(pos,0);id('back').onclick();assert.equal(pos,list.length-1)}
  }
  assert.equal(n,156);
}
for(const r of data.rows){locate(r.id);assert.equal(list[pos].id,r.id);assert.equal(id('counter').hidden,r.group!=='published')}
console.log('All 468 evidence displays and navigation checks passed')`;
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+extra,{assert,document,console,fs,Option:function(l,v){this.text=l;this.value=v}});
for(const name of ['Study','Findings','README','design']){
 const source=fs.readFileSync(name+'.html','utf8');
 for(const match of source.matchAll(/(?:href|src)="([^"]+)"/g)){
  if(!match[1].startsWith('http'))assert(fs.existsSync(match[1].split('#')[0]),match[1]);
 }
}
console.log('All local report links resolved');
