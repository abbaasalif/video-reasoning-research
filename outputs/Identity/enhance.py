from pathlib import Path
def alter(file,updates):
    p=Path(file);s=p.read_text(encoding='utf-8-sig')
    for a,b in updates:
        if a in s:s=s.replace(a,b)
    p.write_text(s,encoding='utf8')
alter('template.html',[('The last two columns count correct model answers.</small></section>','''The last two columns count correct model answers.</small>
<details style="margin-top:16px"><summary>What happened on 46 more clips?</summary><p>These are separate tracker-only checks. Your model and clip filters do not change this table. Losses count as missed endpoints.</p>
<div class="table"><table><thead><tr><th>Group</th><th>Forward</th><th>Reverse</th><th>Revised</th><th>DINO only</th><th>DINO gated</th><th>ARC correct</th><th>ARC retained</th></tr></thead>
<tbody><tr><td>Filmed</td><td>1/3</td><td>1/3</td><td>1/3</td><td>1/3</td><td>0/3</td><td>0/3</td><td>0/3</td></tr>
<tr><td>Rotating</td><td>38/43</td><td>37/43</td><td>39/43</td><td>18/43</td><td>39/43</td><td>7/43</td><td>10/43</td></tr>
<tr><td>All extra clips</td><td>39/46</td><td>38/46</td><td>40/46</td><td>19/46</td><td>39/46</td><td>7/46</td><td>10/46</td></tr></tbody></table></div>
<p>Five opening cues had weak support. Counting each top candidate gives 40/46 for the revised track. Restricting to accepted seeds gives 37/41. The filmed subset is small. <a href="supplemental.csv">View each endpoint</a></p></details></section>'''),('See Findings.md','See <a href="Findings.md">Findings.md</a>')])
alter('viewer.js',[("ex ? 'Direct vs evolved · '","ex ? 'Trajectory review · '"),("v.paths[0].length-1))+v.offset","v.paths[0].length-1))+v.offset"),(" if(next){$('clip').value=next.clip;current='evolve';inspect()}"," if(next){$('clip').value=next.clip;current='evolve';inspect()}else{$('caseNote').textContent='All evolved answers for this model and selection were correct.'}")])
alter('README.md',[('Usage.csv','usage.csv'),('Start.py calls','The start.py script calls'),('Boot.py and launch.py','The boot.py and launch.py scripts'),('Queue_control.py schedules','The queue_control.py script schedules'),('python render.py','python metrics.py\npython render.py')])
