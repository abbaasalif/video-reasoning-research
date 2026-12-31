// Run from tests.py against a fresh disposable workspace.
const fs=require('fs'),assert=require('assert/strict'),vm=require('vm');
const src=fs.readFileSync('index.html','utf8'),base='http://127.0.0.1:'+Number(process.argv[2]);
class El {
 constructor(){this.children=[];this.value='';this.style={}}
 set textContent(s){this.children=[];this.text=s}
 get textContent(){return this.text}
 append(...e){this.children.push(...e)}
 replaceChildren(...e){this.children=e}
 click(){return this.onclick()}
 getContext(){return {drawImage(){},fillRect(){},strokeRect(){}}}
 setPointerCapture(){}
 getBoundingClientRect(){return {left:0,top:0,width:100,height:100}}
}
let e={};
for(const [,id] of src.matchAll(/id="(\w+)"/g))e[id]=new El();
Object.assign(e.style,{value:'outline'});e.filter.value='all';e.mode.value='adaptive';e.budget.value=12;
const get=global.fetch;
global.document={getElementById:k=>e[k],createElement:()=>new El()};
global.Option=El;global.Image=class extends El{set src(s){this.path=s;this.width=this.height=512;this.onload?.()}};
global.fetch=(p,args)=>get(base+p,args);
vm.runInThisContext(fs.readFileSync('ui.js','utf8')).then(async()=>{
 assert.equal(e.sessions.value,'desk',e.notice.textContent);
 await e.sample.click();assert.equal(e.samples.children.length,12,e.notice.textContent);
 e.seek.value=20;e.seek.oninput();
 e.view.onpointerdown({clientX:45,clientY:35});
 e.view.onpointermove({clientX:54,clientY:47});e.view.onpointerup();
 e.label.value='test cup';e.attach.checked=true;await e.save.click();
 assert.equal(e.count.textContent,'1 of 1 cards',e.notice.textContent);
 let crop=e.library.children[0].children[0].path;
 for(const path of [crop,e.view?'/frame?clip=shell_game_rotate-0047&f=20':'',e.artifact.src]){
    const r=await global.fetch(path);assert.equal(r.status,200,path);assert.ok((await r.arrayBuffer()).byteLength>300)
 }
 e.tool.value='flow';e.end.value=45;await e.run.click();assert.ok(e.hits.children.length>0,e.notice.textContent);
 e.note.value='correction';await e.save.click();
 await e.history.children.at(-1).click();assert.equal(e.note.value,'',e.notice.textContent);
 await e.fork.click();assert.equal(e.count.textContent,'2 of 2 cards',e.notice.textContent);
 e.filter.value='similar';await e.find.click();assert.equal(e.library.children.length,2,e.notice.textContent);
 assert.equal((await global.fetch('/state?clip=bad')).status,404);
 assert.equal((await global.fetch('/clips',{headers:{Origin:'https://invalid.example'}})).status,403);
 console.log('UI handlers and HTTP passed');
}).catch(err=>{console.error(err);process.exitCode=1})

