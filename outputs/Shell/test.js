const fs=require('fs'),vm=require('vm'),assert=require('assert')
const source=fs.readFileSync('Study.html','utf8').split('<script>')[1].split('</script>')[0]
const elems={}, options=[], paint=new Proxy({},{get:(o,k)=>o[k]||(()=>{})})
function byId(id){
 if(!elems[id]){
   let e={options:[{},{}],value:'0.5',videoWidth:512,clientWidth:500,clientHeight:320,currentTime:0,duration:20,offsetLeft:0,style:{},getContext:()=>paint,add:o=>options.push(o),pause(){},play(){},scrollIntoView(){},children:[]}
   Object.defineProperty(e,'innerHTML',{set(v){this.html=v;this.children=Array.from(v.matchAll(/<span>/g),()=>({}))},get(){return this.html}})
   elems[id]=e
 }
 return elems[id]
}
const c={document:{getElementById:byId},Option:class{constructor(t,k){this.k=k}},window:{}}
vm.runInNewContext(source,c)
assert.equal(options.length,56)
let seen=0;
for(let opt of options){
 elems.clip.value=opt.k;elems.clip.onchange()
 assert(fs.existsSync(elems.movie.src))
 if(elems.clipRows.innerHTML.includes('<table>')){
    seen++;assert.equal(elems.clipRows.innerHTML.split('<tr>').length,14)
 }
 for(let mode of ['frozen','audit']){
   elems.method.value=mode;elems.method.onchange()
   for(let t of [0,2,8,20,45,80]){elems.movie.currentTime=t;elems.movie.onseeked()}
   assert(elems.moves.children.length>0)
 }
}
assert.equal(seen,12);elems.example.onclick();assert(elems.answer.innerHTML.includes('Center'))
elems.next.onclick()
console.log('56 videos, both trajectory modes, 12 model tables, navigation and 672 playhead updates checked.')

