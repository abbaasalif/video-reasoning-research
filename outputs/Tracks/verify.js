const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('Explore.html','utf8'),nodes={};
function element(){return {style:{},children:[],append(x){this.children.push(x)},replaceChildren(...kids){this.children=kids},insertRow(){let y=element();this.append(y);return y},insertCell(){let y=element();this.append(y);return y}}}
const document={getElementById(id){assert(html.includes('id="'+id+'"'),id);return nodes[id]??=element()},createElement:element,querySelector(){return element()}};
const extra=`
assert.equal(D.length,134);$('show').checked=true;
for(let r of D){
 locate(r.id);assert.equal(list[pos].id,r.id);assert(fs.existsSync($('full').href));assert.equal($('strip').children.length,15);
 for(let n=0;n<3;n++){
    $('task').value=String(n);$('task').onchange();
    assert.equal($('question').textContent,r.q[n]);assert.equal($('results').children.length,6);
    for(let [j,key]of ['truth','original','tracks','with_vector','text'].entries())for(let i=0;i<2;i++)assert.equal($('results').children[j+1].children[i+1].textContent,r.pairs[n][r.pairs[n][key][i]])
 }
 for(let j=0;j<15;j++){
   $('strip').children[j].onclick();assert($('caption').textContent.endsWith('frame '+r.frames[j]))
 }
 $('flip').onclick();assert($('caption').textContent.endsWith('frame '+r.frames[0]))
}
locate(D[0].id);$('prev').onclick();assert.equal(pos,133);$('next').onclick();assert.equal(pos,0)
for(let v of ['gain','loss','repeat','gap','bad','drift','help']){$('filter').value=v;fill()}
console.log('Verified 804 evaluations, frame links and reverse navigation')
`;
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+extra,{assert,document,console,fs,Option:function(l,v){this.text=l;this.value=v}});
for(const name of ['Explore','Findings','README','protocol']){
 const source=fs.readFileSync(name+'.html','utf8');
 for(const m of source.matchAll(/(?:href|src)="([^"]+)"/g))if(!m[1].startsWith('http'))assert(fs.existsSync(m[1].split('#')[0]),m[1])
}
console.log('Local links resolved')
