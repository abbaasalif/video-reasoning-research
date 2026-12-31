from pathlib import Path
def read(p):return Path(p).read_text(encoding='utf-8-sig')
s=read('../Joint/joint.py')
p=s[:s.index('class Joint')].replace('seed=541217','seed=61543').replace('spatiotemporal residual','persistent motion layer')
p+=s[s.index('@torch.no_grad()\ndef embed'):s.index('def sample')]
p+=read('network.part')+'\n'+read('infer.part')+'\n'+s[s.index("if __name__=="):].replace('questions.json','movies.json')
Path('tracks.py').write_text(p,encoding='utf8')
for k in ['transfer.py','launch_remote.py','ship.py','warmup.py','report_html.py','bundle.py']:
    s=read('../Joint/'+k).replace('jointfit','tracksfit').replace('joint.py','tracks.py').replace('work/joint','work/tracks').replace('questions.json','movies.json').replace("'joint.safetensors'","'tracks.safetensors','probes.safetensors'").replace("'effects.json'","'features.jsonl'").replace('Joint/','Tracks/').replace('Joint-study','Tracks-study').replace("'verify.js'","'verify.js','masks/*.npz'").replace("'fix.py'","'setup.py','fix.py'")
    Path(k).write_text(s,encoding='utf8')
Path('../../work/tracks/attach.py').write_text(read('../../work/joint/attach.py').replace('jointfit','tracksfit'),encoding='utf8')
