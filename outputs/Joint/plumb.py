from pathlib import Path
p=Path('joint.py')
s=p.read_text(encoding='utf-8-sig')
if 'def evaluate()'not in s:s+='\n'+Path('infer.part').read_text(encoding='utf-8-sig')
p.write_text(s.replace('def forward(self,x,local=False):','def forward(self,x):'),encoding='utf8')
for file in ['ship.py','transfer.py','launch_remote.py']:
    s=Path('../Vision/'+file).read_text(encoding='utf-8-sig').replace('visionfit','jointfit').replace('work/visual','work/joint').replace('reader.py','joint.py').replace("'train'","'learn'").replace('testin','exam').replace("'ssl.json'","'learn.json'").replace('requests.json','questions.json')
    if file=='transfer.py':
        s=s.split("if sys.argv[1]=='weights'")[0]+"if sys.argv[1] in ['learn','exam']:upload()\nelse:download()\n"
        s=s.replace("and 'L4' in str(s.accelerator)","and any(k in str(s.accelerator)for k in ['L4','G4','A100','H100'])")
        s=s[:s.index('assert f in')]+"""assert f in ['hardware.json','joint.safetensors','steps.jsonl','validation.json','predictions.jsonl','effects.json']
"""+s[s.index('            Path(f).write_bytes'):]
    Path(file).write_text(s,encoding='utf8')
