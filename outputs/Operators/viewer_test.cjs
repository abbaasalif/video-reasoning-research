/* Run the exact embedded viewer code against a minimal in-memory document. No network access.
   Test the first paint, all recording/question combinations, answer menus and the fallback state. */
const fs=require('node:fs'), vm=require('node:vm'),check=require('node:assert/strict')
const src=fs.readFileSync('Explore.html','utf8')
const intro=src.split('<script type="application/json" id="dataset">')[0]
const json=src.slice(intro.length+'<script type="application/json" id="dataset">'.length,src.indexOf('</script>',intro.length))
const script=src.split('<script>').at(-1).split('</script>')[0]
class N {
 constructor(){this.value='';this.options=[];this.textContent='';this.innerHTML='';this.events={}}
 setAttribute(k,v){this[k]=v}
 add(x){this.options.push(x)}
 addEventListener(k,f){this.events[k]=f}
 replaceChildren(){this.options=[]}
}
const nodes=Object.fromEntries([...intro.matchAll(/ id="([\w-]+)"/g)].map(x=>[x[1],new N]))
nodes.dataset={textContent:json}
nodes.map.value='A';nodes.priority.value='first'
const location={hash:''}
const parts={'#routes tbody':new N,'#facts tbody':new N,'#legal tbody':new N}
let ctx={document:{getElementById:id=>nodes[id],querySelector:s=>parts[s]},location,history:{replaceState:(x,y,h)=>{location.hash=h}},Option:function(text,value){this.text=text;this.value=value},addEventListener(){},innerWidth:1000,check}
const run=code=>vm.runInContext(code,ctx,{timeout:240000})
vm.createContext(ctx)
run(script)
check.match(location.hash,/#O001\/forward\/short\/start\/max/)
check.match(nodes.question.textContent,/starts later/)
check.match(nodes.correct.innerHTML,/start max/)
check.equal(nodes.filter.options.length,25)
check.equal(nodes.code.options.length,256)
for (const opt of nodes.filter.options){
 nodes.filter.value=opt.value
 nodes.filter.events.change()
 check(nodes.correct.innerHTML.includes('Reference'))
 check(nodes.op.options.length===2)
 nodes.next.events.click()
 nodes.prev.events.click()
}
nodes.filter.value='';nodes.filter.events.change()
const stats=run(`(()=>{
 let tested=0,traces=0
 for(const key0 of allKeys){
  go(key0,false)
  check.equal(key,key0)
  check($('question').textContent.includes(D.qs[request]))
  check($('correct').innerHTML.includes(q+' '+op))
  check($('correct').innerHTML.includes('→ &nbsp; '+truth))
  check.equal(($('frames').innerHTML.match(/data-frame=/g)||[]).length,15)
  for(const table of ['#routes tbody','#facts tbody','#legal tbody']){
    const r=document.querySelector(table).innerHTML
    check(r.length>10&&!/undefined|NaN|Infinity/.test(r))
  }
  const p=$('rawPrompt').textContent
  check(p.includes(D.qs[request]))
  check.equal((p.match(/<\\|image_pad\\|>/g)||[]).length,word==='text'?0:15)
  if(code==='O001'||code==='O256'){
    for(const priority of ['last','first'])for(const map of word==='text'?['A']:['B','A']){
      $('map').value=map;$('priority').value=priority
      for(const row of list){
        if(![map,'words','AB'].includes(routeKey(row).split('-')[0]))continue
        selected=method(row);displayRoutes()
        check.equal(row,activeRoute)
        for(const slot of picked(row).slots){
          trace(slot)
          check($('traceMeta').textContent.startsWith('Slot '+slot+' '))
          check($('prompt').textContent.includes(D.qs[request]))
          traces++
        }
      }
    }
  }
  tested++
 }
 go('nonexistent',false)
 check.equal(code,'O001')
 return [tested,traces]
})()`)
check.equal(stats[0],16384)
console.log('All viewer questions',stats[0],'additional checks on individual score traces',stats[1])
