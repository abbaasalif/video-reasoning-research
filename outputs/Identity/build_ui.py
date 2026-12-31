from pathlib import Path
def old(f):return Path('../Compare',f).read_text(encoding='utf-8-sig')
html=old('template.html').replace('Four ways to inspect a video','Identity under occlusion').replace('Experiment 04','Experiment 05').replace('Which cup still holds the target?','Can a model keep track of the same cup?').replace('repeat(4,minmax','repeat(5,minmax')
html=html.replace('</style>','''#trajectory{width:100%;height:140px;display:block;cursor:crosshair;background:#182a29;border-radius:8px;margin-top:10px}#read{font-variant-numeric:tabular-nums}#interval{margin:10px 0}#interval button{font-size:13px}#extra{margin:18px 0}#extra table{font-variant-numeric:tabular-nums}#extra button{padding:0 5px}#extra td:first-child{font-weight:650}#lead{max-width:1050px}#tiles .tile:last-child{background:#f3eee4}#output{white-space:pre-wrap;overflow-wrap:anywhere}#review{scroll-margin:15px}@media(max-width:500px){.tile span{font-size:14px}nav a{margin:0 9px 0 0}}</style>''')
html=html.replace('<section id="review">','''<section id="extra"><div class="kicker">Specialist evaluation &nbsp; / &nbsp; one endpoint per clip</div><h2>Which tracker held on?</h2><p>Choose a clip to open its evidence. Shaded cells compare each estimate with the reference. A lost ARC-SORT track has no final prediction. DINO and ARC ran separately from the model inputs.</p><div class="table"><table id="trackers"></table></div><small>R indicates a filmed shuffle. S indicates a rotating table. Coverage gives the share of tracked frames where ARC returned the original ID. The last two columns count correct model answers.</small></section>
<section id="review">''')
html=html.replace('<details><summary>Play original clip for review</summary>','''<details id="play"><summary>Review the trajectory and original clip</summary>
<canvas width="1100" height="168" id="trajectory" aria-label="Horizontal position of the selected cup over time"></canvas>
<p class="muted">Vertical position on the graph runs from screen left at the bottom to screen right at the top. Mint shows the revised path, orange shows forward tracking, blue shows reverse tracking. Shading marks disputed intervals. Click the chart or an interval to seek.</p>
<div id="interval" class="bar"></div><p id="read"></p>''')
html=html.replace('<p id="trace"></p>','<p id="trace"></p><h3>Model response</h3><p id="output"></p>')
html=html[:html.index('<p><b>Direct')]+'''<p><b>Direct</b> uses 12 uniform frames. <b>Tools</b> adds two model-selected inspections. A shows the reveal. B and C show forward and reverse paths. D, E and F sample the highest-risk neighborhood in each third. Duplicate image requests are blocked.</p>
<p><b>Memory</b> uses adaptive sampling and supplies both visual paths and a written estimate of the final position. <b>Evolved</b> selects sampling settings and probes model guidance on two development videos. <b>No end text</b> repeats only the evolved answer turn using the same pictures, without the written endpoint estimates. Markers still show estimated positions.</p>
<p>All checkpoints saw the same 12 questions. Each answer is one observation on those clips. A change in the scores can reflect extra images, the tracker, or the model’s use of the evidence. These videos were used in earlier work. The scores do not establish general temporal reasoning ability.</p>
'''+html[html.index('<p>Source clips'):]
Path('template.html').write_text(html)
js=old('viewer.js').replace("'memory','evolve']","'memory','evolve','hidden']").replace("'Memory + adaptive','Self-evolving'","'Memory','Evolved','No end text'").replace("'Memory','Evolved'].forEach","'Memory','Evolved','No end text'].forEach")
js=js[:js.index('const examples=')]+'''const examples=data.examples;
'''+js[js.index('for(const [model,clip,name]'):]
js=js[:js.index(' const n=ev.reduce')]+''' const tr=ev.filter(r=>r.tracker===r.truth).length;
 $('recommend').textContent='Choosing Right every time scores '+safe+'/'+ref.length+'. The revised tracker alone scores '+tr/models.length+'/'+clips.length+'. Evolved answers match it '+ev.filter(r=>r.agreement).length+'/'+ev.length+' times. '+ev.filter(r=>r.fallback).length+' evolved trials needed a substitute action.';
 const tbl=$('trackers');tbl.replaceChildren();
 const th=create('tr',tbl,'');
 ['Clip','Truth','Forward','Reverse','Revised','DINO only','DINO gated','ARC','Coverage','Direct','Evolved'].forEach(x=>create('th',th,x));
 const bykey=['forward','reverse','stitched','appearance','gated','arc'];
 for(const k of clips){
   const v=data.clips[k],row=create('tr',tbl,'');
   create('button',create('td',row,''),v.short).onclick=()=>{$('clip').value=k;inspect();$('review').scrollIntoView({behavior:'smooth'})};
   create('td',row,v.truth);
   bykey.forEach(key=>create('td',row,v[key],v[key]==='Lost'?'':v[key]===v.truth?'hot':'cold'));
   create('td',row,Math.round(100*v.arc_fraction)+'%');
   for(const group of [ref,ev])create('td',row,count(group.filter(r=>r.clip===k))+'/'+models.length)
 }
 const total=create('tr',tbl,'');create('th',total,'Correct');create('th',total,'');
 for(const key of bykey)create('th',total,clips.filter(k=>data.clips[k][key]===data.clips[k].truth).length+'/'+clips.length);
 create('th',total,'');create('th',total,count(ref));create('th',total,count(ev));
 inspect()
}
function drawPath(v){
 const canvas=$('trajectory'),p=canvas.getContext?.('2d');if(!p)return;
 const movie=$('original'),W=canvas.width,H=canvas.height;
 const seek=f=>{movie.currentTime=f/v.fps;$('read').textContent='F'+f+'  ·  '+(f/v.fps).toFixed(2)+' seconds'};
 const x=i=>i*W/(v.paths[0].length-1);
 p.clearRect(0,0,W,H);
 p.fillStyle='rgba(255,172,94,.20)';
 for(const [a,b] of v.disputed)p.fillRect(x(a),0,x(b-a),H);
 for(const [i,path] of v.paths.entries()){
   p.strokeStyle=['#f6ac66','#82b9ff','#6eeac4'][i];p.lineWidth=i===2?2.6:1.5;
   p.beginPath();path.forEach((val,j)=>p.lineTo(x(j),H-8-val*(H-16)));p.stroke()
 }
 canvas.onclick=e=>seek(Math.round(e.offsetX/canvas.clientWidth*(v.paths[0].length-1))+v.offset);
 $('read').textContent='Tracking begins at F'+v.offset+' · '+v.conflicts+' disputed intervals · '+v.edits+' reverse replacements';
 $('interval').replaceChildren();
 for(const f of v.risk_frames.split(' '))create('button',$('interval'),'Risk · F'+f).onclick=()=>seek(Number(f));
 for(const [a,b] of v.disputed)create('button',$('interval'),'F'+(a+v.offset)+'–'+(b+v.offset)).onclick=()=>seek(a+v.offset)
}
'''+js[js.index('function inspect()'):]
js=js.replace(" $('truth').textContent=", " drawPath(data.clips[r.clip]);$('output').textContent=r.output;\\n $('truth').textContent=".replace('\\n','\n'))
js=js[:js.index(" $('diagnosis').textContent")]+''' $('diagnosis').textContent=(r.choices?'Executed '+r.choices.split('').join(' → ')+' · ':'')+r.seen+' displayed frames · maximum gap '+r.gap+' frames'+(r.guidance?' · guidance '+r.guidance:'')+(r.fallback?' · requested '+r.requested+' · fallback used':'')+' · '+r.diagnosis+(r.previous?' · prior run '+r.previous:'');
'''+js[js.index(" $('images').replaceChildren"):]
js=js.replace('Retrieved anchors · one row per action','Memory · revised path above a single sweep')
Path('viewer.js').write_text(js)
Path('verify_ui.js').write_text(old('verify_ui.js').replace('children.length,4','children.length,5').replace('[1,3,4,4]','[1,3,4,4,4]'))
