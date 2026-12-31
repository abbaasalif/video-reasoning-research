/* Exercise every combination of the chart selectors offline using the study's own chart JS. */
'use strict'
const fs = require('node:fs'),vm = require('node:vm'),assert=require('node:assert/strict')
const page=fs.readFileSync('Findings.html','utf8')
const [_,json,script]=page.match(/<script type="application\/json" id="chartdata">([\s\S]+?)<\/script>\s*<script>([\s\S]+?)<\/script>/)
const data=JSON.parse(json)
const nodes={chartdata:{textContent:json},explain:{},bars:{},footnote:{}}
const keys={}
for (const [_,name,options] of page.matchAll(/<select id="(\w+)">(.+?)<\/select>/g)){
  keys[name]=[...options.matchAll(/<option value="(\w+)">/g)].map(a=>a[1])
  nodes[name]={value:keys[name][0],addEventListener(k,f){this[k]=f}}
}
assert.deepEqual(Object.keys(keys),['field','endpoint','scope','tie'])
vm.runInNewContext(script,{document:{getElementById:id=>nodes[id]}},{timeout:5000})
const methods=['separate','joint','plain','q_first','plain','o_first']
let tests=0,bars=0,ci=0
for(const tie of keys.tie) for(const scope of keys.scope)for(const field of keys.field)for(const endpoint of keys.endpoint){
  Object.entries({tie,scope,field,endpoint}).forEach(([k,v])=>{nodes[k].value=v})
  nodes.field.change()
  const html=nodes.bars.innerHTML
  const pcts=[...html.matchAll(/<b>([0-9.]+)%<\/b><span class="num">([0-9,]+) \/ ([0-9,]+)<\/span>/g)]
  assert.equal(pcts.length,6)
  pcts.forEach((m,i)=>{
     const counts=data.data[tie][[scope,field,methods[i]].join('/')]
     assert.equal(+m[2].replaceAll(',',''),counts[endpoint])
     assert.equal(+m[3].replaceAll(',',''),counts.n)
     assert.ok(Math.abs(+m[1]-counts[endpoint]*100/counts.n)<=0.05001)
     bars++
  })
  const expected=scope=='main'&&['all','start'].includes(field)&&['exact','right'].includes(endpoint)?3:0
  assert.equal((html.match(/95% interval/g)||[]).length,expected)
  assert.equal(nodes.footnote.textContent.includes('Planned comparison'),expected>0)
  assert(!/undefined|NaN|Infinity/.test(html))
  assert.equal((html.match(/ pts<\/strong>/g)||[]).length,3)
  ci+=expected
  tests++
}
assert.equal(tests,250)
assert.equal(ci,24)
console.log('Checked every chart state',tests,'bars',bars,'intervals',ci)
