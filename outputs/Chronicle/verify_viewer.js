'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),read=p=>fs.readFileSync(p,'utf8');
const els={},seen=new Set();
for(let [,id]of read('Study.html').matchAll(/ id="([^"]+)"/g))els[id]={
 dataset:{},style:{},pause(){},scrollIntoView(){},set src(path){assert(fs.existsSync(path));seen.add(path);this.path=path}
};
const ctx=vm.createContext({document:{getElementById:k=>els[k],querySelectorAll:()=>[]}});
vm.runInContext(read('data.js')+'\n'+read('viewer.js'),ctx);
const data=vm.runInContext('study',ctx);
els.video.play=()=>{};
Object.assign(els.video,{clientWidth:600,clientHeight:400,videoWidth:1920,videoHeight:1080,currentTime:0});
els.visible.checked=true;
for(let [k,c]of Object.entries(data.clips)){
 els.family.onchange({target:{value:c.family}});
 els.clip.onchange({target:{value:k}});
 assert(els.video.path===c.file);
 for(let a of data.arms){els.tabs.onclick({target:{dataset:{arm:a}}});assert(els.sheet.path.includes(c.panels[a]))}
 els.tracks.onclick({target:{dataset:{frame:'7'}}});assert(Math.abs(els.video.currentTime-(vm.runInContext('when(7)',ctx)+.2/c.fps))<1e-6);
 assert(els.question.textContent.length);
 if(c.events.length){els.returns.onchange();els.replay.onclick();assert(Number.isFinite(els.video.currentTime))}
 if(c.actions.length){els.actions.onclick({target:{dataset:{event:0}}});assert(Number.isFinite(els.video.currentTime))}
 els.video.ontimeupdate();assert(!els.overlay.innerHTML.includes('NaN'));
 assert(Object.keys(c.predictions).length===Object.keys(data.models).length);
 if(c.truth)assert(els.responses.innerHTML.includes('GPT'));
}
console.log(els.intro.textContent,'Checked',seen.size,'unique media assets.');


els.video.play=()=>{};
for(let z=0;z<36;z++){
 els.failure.onclick();els.gap.onclick();
 assert(Number.isFinite(els.video.currentTime));
 els.nextframe.onclick();els.prevframe.onclick();
 assert(els.gapdescription.textContent.includes('seconds'));
}
const clipsList=Object.keys(data.clips);assert(clipsList.length===36);
for(const k of ['r16','r28','r24','r06']){
 els.examples.onclick({target:{dataset:{clip:k}}});assert(els.attention.textContent.length>0);assert(els.video.path===data.clips[k].file)
}
console.log('Gap, action, return, overlay and case checks passed.');
