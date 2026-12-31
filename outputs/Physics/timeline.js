/* Human-only time ruler, using the full interpolated measurements from MuJoCo. */
const indicator=[];
function ruler(pairKeys){
 indicator.length=0;
 for(let i=0;i<2;i++){
  const box=$('ruler'+i),c=clips[pairKeys[i]];
  box.replaceChildren();
  const title=make(box,'div','','axis');make(title,'span','0 s');make(title,'span','1.4 s');make(title,'span','2.8 s');
  const grid=make(box,'div','','chart');
  const names=['Red','Blue','Yellow','White'];
  const colors=['#fa7869','#7db9ff','#f8ce56','#eff2e8'];
  c.measures.forEach(([start,end],idx)=>{
   const line=make(grid,'div','','track'),span=make(line,'button','','segment');
   span.style.background=colors[idx];span.style.left=(100*start/2.8)+'%';span.style.width=(100*(end-start)/2.8)+'%';
   span.title=names[idx]+' · start '+start.toFixed(4)+' s · finish '+end.toFixed(4)+' s';
   span.textContent=names[idx][0]+'   '+(end-start).toFixed(3)+' s';
   span.onclick=e=>{let b=span.getBoundingClientRect(),fromStart=(e.clientX-b.left)<b.width/2;seek(Math.ceil((fromStart?start:end)*40))}
  });
  const line=make(grid,'div','','indicator');line.style.left=(+$('seek').value/112*100)+'%';indicator.push(line)
 }
}
function setClockPosition(frame){for(let el of indicator)el.style.left=(frame*100/112)+'%'}

