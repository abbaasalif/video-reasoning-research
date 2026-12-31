'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),read=p=>fs.readFileSync(p,'utf8');
const els={},seen=new Set();
for(let [,id]of read('Study.html').matchAll(/ id="([^"]+)"/g))els[id]={
 dataset:{},style:{},pause(){},scrollIntoView(){},set src(path){assert(fs.existsSync(path));seen.add(path);this.path=path}
};
const ctx=vm.createContext({document:{getElementById:k=>els[k],querySelectorAll:()=>[]}});
vm.runInContext(read('data.js')+'\n'+read('viewer.js'),ctx);
const data=vm.runInContext('study',ctx);
for(let [k,c]of Object.entries(data.clips)){
 els.family.onchange({target:{value:c.family}});
 els.clip.onchange({target:{value:k}});
 assert(els.video.path===c.file);
 for(let a of data.arms){els.tabs.onclick({target:{dataset:{arm:a}}});assert(els.sheet.path.includes(c.panels[a]))}
 els.tracks.onclick({target:{dataset:{frame:'7'}}});assert(Math.abs(els.video.currentTime-7.2/c.fps)<1e-6);
 assert(els.question.textContent.length);
 if(c.truth)assert(els.responses.innerHTML.includes('GPT'));
}
console.log(els.intro.textContent,'Checked',seen.size,'unique media assets.');


els.video.play=()=>{};
for(let z=0;z<24;z++){
 els.failure.onclick();els.gap.onclick();
 assert(Number.isFinite(els.video.currentTime));
 els.nextframe.onclick();els.prevframe.onclick();
 assert(els.gapdescription.textContent.includes('seconds'));
}
const clipsList=Object.keys(data.clips);assert(clipsList.length===40);
for(const k of clipsList.filter(k=>k.startsWith('shutter')))assert(fs.existsSync('challenge/'+k+'.mp4'));
console.log('Gap review and matched simulation links checked.');
