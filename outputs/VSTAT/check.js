const fs=require('fs'), vm=require('vm'), assert=require('assert');
const body=fs.readFileSync('Study.html','utf8').split('<script>')[1].split('</script>')[0];
const elems={},options=[];
const ctx={document:{getElementById:id=>elems[id]??={add:x=>options.push(x),selectedIndex:0}},Option:class{constructor(name,i){this.name=name}}};
vm.runInNewContext(body,ctx);
assert.equal(options.length,24);
const files=new Set();
for(let i=0;i<24;i++){
 let src=elems.movie.src;
 assert(fs.existsSync(src));
 files.add(src);
 assert.equal(elems.pred.innerHTML.split('<tr>').length,9);
 const hashes=[...elems.sheets.innerHTML.matchAll(/src="([^"]+)"/g)];
 assert.equal(hashes.length,3);
 for(let m of hashes)assert(fs.existsSync(m[1]));
 elems.next.onclick();
}
assert.equal(files.size,24);console.log('24 clip selections, tables and 72 images verified');
