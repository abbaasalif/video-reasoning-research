/* Offline check of every switch and clickable example in the E39 summary chart. */
const fs=require("node:fs"),vm=require("node:vm"),check=require("node:assert/strict");
const src=fs.readFileSync("Findings.html","utf8");
const payload=src.split('<script type="application/json" id="figures">')[1].split('</script>')[0];
check.deepEqual(JSON.parse(payload),JSON.parse(fs.readFileSync("chart.json","utf8")));
const code=src.split('<script>').at(-1).split('</script>')[0];
check.equal(code,fs.readFileSync("chart.js","utf8"));
function item(){return {dataset:{},options:[],events:{},value:"",textContent:"",innerHTML:"",addEventListener(k,fn){this.events[k]=fn}}}
const nodes=Object.fromEntries([...src.matchAll(/\bid="([\w-]+)"/g)].map(x=>[x[1],item()]));
nodes.figures.textContent=payload;
for(const [,key,text] of src.matchAll(/<select id="([^"]+)">([\s\S]*?)<\/select>/g)){
  for(const m of text.matchAll(/<option value="([^"]+)">/g))nodes[key].options.push({value:m[1]});
  nodes[key].value=nodes[key].options[0].value;
}
const data=JSON.parse(payload),env={document:{getElementById:id=>nodes[id]}};
vm.createContext(env);vm.runInContext(code,env,{timeout:20000});
const results={};let count=0,links=0;
const initial=data['qwen/main/matched/questions/start'].conditional;
check(nodes.detail.textContent.includes(initial.answers.toLocaleString('en-US')+' of 960 pairs'));
for(const [key,methods] of Object.entries(data)){
  const [tag,reply,evidence,task,quantity]=key.split('/');
  for(const [id,v] of Object.entries({tag,reply,evidence,task,quantity}))nodes[id].value=v;
  nodes.quantity.events.change();
  check.equal([nodes.tag,nodes.reply,nodes.evidence,nodes.task,nodes.quantity].map(x=>x.value).join("/"),key);
  for(const [method,stats] of Object.entries(methods)){
    nodes.inspect.value=method;nodes.inspect.events.change();
    check.equal(nodes.inspect.value,method);
    check(nodes.detail.textContent.includes(stats.answers.toLocaleString('en-US')+' of '+stats.n.toLocaleString('en-US')+' pairs'));
    check.equal((nodes.bars.innerHTML.match(/class="band"/g)||[]).length,Object.keys(methods).length);
    check.equal((nodes.bars.innerHTML.match(/series current"/g)||[]).length,1);
    check(!/undefined|NaN|Infinity/.test(nodes.bars.innerHTML+nodes.scope.textContent+nodes.examples.innerHTML+nodes.detail.textContent));
    for(const [type,link]of Object.entries(stats.samples)){
      check(nodes.examples.innerHTML.includes('href="'+link+'"'));
      const [k,t,m,i,p,w,q,o]=link.split('#')[1].split('/');
      check.equal(t,tag);check.equal(m,reply);check.equal(i,evidence);check(quantity==="all"||q===quantity);
      if(!results[k]){
        const rec=JSON.parse(fs.readFileSync('cases/'+k+'.js','utf8').slice('loadEvidence('.length,-3));
        results[k]=Object.fromEntries(Object.entries(rec).filter(([k])=>k!=='id').map(([k,r])=>[k,r.results]));
      }
      const source=results[k][(m==='extra'?'extra':'main')+'_'+t];
      const pair=['min','max'].map(x=>source[[m,i,p,w,q,x].join('/')]);
      const pass=(name,num)=>pair.every(v=>v[name][num]===1);
      const valid=pair.every(v=>v[method][5]==='valid');
      if(type==='invalid')check(!valid);
      if(type==='wrong')check(valid&&!pass(method,4));
      if(type==='exact')check(pass(method,3));
      if(type==='correct_id')check(method==='direct'&&pass(method,4));
      if(type==='accidental')check(!pass(method,3)&&pass(method,4));
      if(type==='fixed'||type==='lost'||type==='fixed_rule'||type==='lost_rule'){
        const i=type.endsWith('rule')?3:4;
        check.equal(pass(method,i),type.startsWith('fixed'));
        check.equal(pass('independent',i),type.startsWith('lost'));
      }
      links++;
    }
    count++;
  }
}
check.equal(count,295);check.equal(Object.keys(data).length,105);
console.log("Verified 105 chart views,",count,"method rows and",links,"case links");
