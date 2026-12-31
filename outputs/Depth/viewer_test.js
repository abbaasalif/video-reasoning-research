const fs=require('fs'),vm=require('vm'),assert=require('assert')
class E{
 constructor(id){this.options=[];this.selectedIndex=0;this.style={};this.innerHTML='';this.v=''}
 set value(x){this.v=x;if(this.options.length)this.selectedIndex=this.options.findIndex(y=>y.value===x)}
 get value(){return this.options.length?this.options[this.selectedIndex]?.value:this.v}
 add(x){this.options.push(x)}
 replaceChildren(){this.options=[];this.selectedIndex=0}
 setAttribute(k,v){this[k]=v}
}
const ui={},doc={getElementById:id=>ui[id]??=new E(id)},html=fs.readFileSync('Study.html','utf8')
ui.panel=doc.getElementById('panel');ui.panel.value='main';doc.getElementById('length').value='0';doc.getElementById('outcome').value='all'
const ctx=vm.createContext({document:doc,Option:class{constructor(t,v){this.value=v}},assert})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
vm.runInContext(`
let seen=new Set(),cnt=0
for(let p of ['main','help','stress']){
 $('panel').value=p;matrix()
 for(let tag in d.models){
 $('model').value=tag;$('kind').value='all';$('outcome').value='all';pick()
 for(let v of selected){
 seen.add(tag+v.id)
 assert(d.res[tag][v.id][2]===Number(d.res[tag][v.id][0]===v.target))
 if(tag==='astra'){
 $('item').value=v.id;inspect();assert($('log').textContent===d.prompts[v.id]);assert(!$('plot').innerHTML.match(/NaN|undefined/));assert(!$('evidence').textContent.includes('undefined'));$('clock').value=$('clock').max;tick()
 cnt++}
 }
 for(let f of ['hit','miss','invalid','false abstention','missed ambiguity']){$('outcome').value=f;pick();$('next').onclick()}
 }
}
assert(seen.size===840*Object.keys(d.models).length)
`,ctx)
console.log(vm.runInContext("seen.size+' model decisions, '+cnt+' timeline displays verified'",ctx))
