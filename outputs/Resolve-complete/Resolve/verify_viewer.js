const fs=require('fs'),vm=require('vm'),assert=require('assert');
const nodes={},html=fs.readFileSync('Study.html','utf8');
const document={getElementById(id){assert(html.includes('id="'+id+'"'),id);return nodes[id]??={options:[{}],pause(){}}}};
const test=String.raw`
for(const t of readers){
  model=t;
  for(let id of keys){
    k=id;
    for(let a of arms){
      arm=a;draw();
      let r=D.out[model][id][arm];
      assert($('stem').textContent===D.questions[id].stem);
      assert($('status').textContent===(r.ok?'Correct':'Incorrect'));
      assert($('player').src==='videos/'+D.questions[id].clip+'.mp4');
      assert(($('options').innerHTML.match(/<div/g)||[]).length===3,id);
      assert(($('matrix').innerHTML.match(/<button/g)||[]).length===6*readers.length);
      assert(($('timeline').innerHTML.match(/<button/g)||[]).length===16);
      for(let im of sheets(D.questions[id].clip,r))assert($('stages').innerHTML.includes(im.hash));
    }
  }
  for(let f of ['all','gain','loss','fail','zoom','same','change']){
    $('filter').value=f;refresh();assert(list.includes(k));let tmp=k;
    $('prev').onclick();$('next').onclick();assert(k===tmp);
    $('partner').onclick();assert(k===swap(tmp));pick(t,'blind');assert(arm==='blind');
  }
}
seek(1.2);assert($('player').currentTime===1.2);console.log(384*readers.length,'views checked');
`;
vm.runInNewContext(['data.js','viewer.js'].map(p=>fs.readFileSync(p,'utf8')).join('\n')+'\n'+test,{document,assert,console});
