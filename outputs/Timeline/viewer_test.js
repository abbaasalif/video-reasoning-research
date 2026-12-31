const fs=require('fs'),vm=require('vm'),assert=require('assert')
class E{
 constructor(){this.options=[];this.selectedIndex=0;this.style={};this.innerHTML=''}
 set value(x){this.selectedIndex=this.options.findIndex(y=>y.value===x)}
 get value(){return this.options[this.selectedIndex]?.value||''}
 add(x){this.options.push(x)}
 replaceChildren(){this.options=[];this.selectedIndex=0}
}
const ui={},doc={getElementById:id=>ui[id]??=new E()}
const html=fs.readFileSync('Study.html','utf8')
let ctx={document:doc,Option:class{constructor(t,v){this.value=v}}}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx)
let n=0
for(let m of ui.mode.options)for(let s of ui.subset.options){
 ui.mode.value=m.value;ui.subset.value=s.value;ui.mode.onchange()
 assert(ui.matrix.innerHTML.includes('%'))
 for(let t of ui.model.options){
 ui.model.value=t.value;ui.filter.options=[{value:'all'},{value:'residual'},{value:'lost'},{value:'shuffle'},{value:'rescue'}]
 for(let f of ui.filter.options){
 ui.filter.value=f.value;ui.model.onchange()
 for(let i of ui.item.options){
 ui.item.value=i.value;ui.item.onchange();assert(fs.existsSync(ui.frame.src));assert(ui.result.innerHTML.includes('Verified answer'))
 for(let a of ui.arm.options){ui.arm.value=a.value;ui.arm.onchange();assert(ui.log.textContent.includes('Reply with'))}
 n++
 }
 ui.next.onclick()
 }
 }
}
console.log(n,'viewer states verified')
