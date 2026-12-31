const fs=require('fs'),vm=require('vm'),assert=require('assert');
const nodes={},html=fs.readFileSync('Study.html','utf8');
const document={getElementById(id){assert(html.includes('id="'+id+'"'),id);return nodes[id]??={options:[{}],pause(){}}}};
const test=String.raw`
assert(k==='v00x'&&m===models[0]&&a==='simulation');
for(const t of models){
  m=t;
  for(let id of keys){
    k=id;
    for(let z of methods){
      a=z;draw();
      let r=D.out[m][id][a];
      assert(($('compare').innerHTML.match(/<button/g)||[]).length===16);assert($('stem').textContent===D.questions[id].stem);
      assert($('player').src==='videos/'+D.questions[id].clip+'.mp4');
      assert(($('options').innerHTML.match(/<p /g)||[]).length===3,id);
      assert(($('matrix').innerHTML.match(/<button/g)||[]).length===7*models.length);
      assert(($('images').innerHTML.match(/<button/g)||[]).length===(a==='initial'?8:16));
      for(let h of D.routes[D.questions[id].clip][r.route].hashes)assert($('images').innerHTML.includes(h));
    }
  }
  for(let f of ['all','gain','loss','fail','guided','temporal','random']){
    $('filter').value=f;refresh();assert(list.includes(k));let tmp=k;
    $('prev').onclick();$('next').onclick();assert(k===tmp);
    $('partner').onclick();assert(k!==tmp&&k.slice(0,-1)===tmp.slice(0,-1));choose(t,'uniform');assert(a==='uniform');
  }
}
jump(1.2);assert($('player').currentTime===1.2);console.log(896*models.length,'views checked');
`;
vm.runInNewContext(['data.js','viewer.js'].map(p=>fs.readFileSync(p,'utf8')).join('\n')+'\n'+test,{document,assert,console,location:{hash:'#v00x/any/simulation'}});
