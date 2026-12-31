const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('Explore.html','utf8'),nodes={};
function element(){return {style:{},children:[],append(x){this.children.push(x)},replaceChildren(...kids){this.children=kids},insertRow(){let y=element();this.append(y);return y},insertCell(){let y=element();this.append(y);return y}}}
const document={getElementById(id){assert(html.includes('id="'+id+'"'),id);return nodes[id]??=element()},createElement:element,querySelector(){return element()}};
const extra=`
assert.equal(D.rows.length,1236)
for(let r of D.rows){
 locate(r.id);
 assert.equal($('stem').textContent,r.question);
 assert.equal($('scores').children.length,5);
 assert.equal($('scores').children[3].children[1].textContent,r.joint)
 assert.equal($('grid').children.length,16);
 assert(fs.existsSync($('full').href));
 if(r.back){
  assert.equal($('scores').children[3].children[2].textContent,r.back.joint)
  $('reverse').onclick();assert.equal($('orientation').textContent,'Reverse playback');
  assert($('stamp').textContent.startsWith('Source frame '+D.test[r.video].f[15]+' '))
 }
}
$('sample').value='footage';$('task').value='any';$('kind').value='published';$('result').value='any';fill();assert.equal(list.length,575)
$('prev').onclick();assert.equal(pos,574);$('next').onclick();assert.equal(pos,0)
$('kind').value='paired';fill();assert.equal(list.length,80)
$('result').value='repeat';fill();assert(list.every(r=>r.joint===r.back.joint))
console.log('Verified all 1,526 presentations, filters and playback navigation')
`;
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+extra,{assert,document,console,fs,Option:function(l,v){this.text=l;this.value=v}});
for(const name of ['Explore','Findings','README','protocol']){
 const source=fs.readFileSync(name+'.html','utf8');
 for(const m of source.matchAll(/(?:href|src)="([^"]+)"/g))if(!m[1].startsWith('http'))assert(fs.existsSync(m[1].split('#')[0]),m[1])
}
console.log('All links resolved')
