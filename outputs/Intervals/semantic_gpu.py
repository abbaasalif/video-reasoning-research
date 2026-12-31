"""Independent global image-text retrieval and appearance checks. No annotations or answer options."""
import os
from pathlib import Path
import torch,transformers,json,zipfile,hashlib
from PIL import Image
from huggingface_hub import model_info
from transformers import AutoModel,AutoProcessor
os.chdir('/content')
root=Path('visual_search')
root.mkdir(exist_ok=True)
zipfile.ZipFile('semantic.zip').extractall(root)
os.chdir(root)
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DOWNLOAD_TIMEOUT='140')
repo='google/siglip2-base-patch16-224'
rev=os.environ.get('VISION_REVISION') or '75de2d55ec2d0b4efc50b3e9ad70dba96a7b2fa2'
print(repo,rev,flush=True)
processor=AutoProcessor.from_pretrained(repo,revision=rev,trust_remote_code=False)
model=AutoModel.from_pretrained(repo,revision=rev,trust_remote_code=False,use_safetensors=True).cuda().eval()
torch.set_grad_enabled(False)
def pooled(v):
    a=v if isinstance(v,torch.Tensor) else v.pooler_output
    return torch.nn.functional.normalize(a.float(),dim=-1)
def vectors(imgs):
    pixels=processor.image_processor(images=imgs,return_tensors='pt').pixel_values.cuda()
    return pooled(model.get_image_features(pixel_values=pixels))
def visual(h):
    p=Path('media',h+'.jpg')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    im=Image.open(p).convert('RGB')
    assert im.size==(896,576)
    return [im.crop((x,y+18,x+224,y+144)) for y in range(0,576,144) for x in range(0,896,224)]
jobs=json.loads(Path('search.json').read_text())
phrases=[v['phrase'].lower() for v in jobs]
inp=processor.tokenizer(phrases,padding='max_length',max_length=64,truncation=True,return_tensors='pt')
text_vec=pooled(model.get_text_features(input_ids=inp.input_ids.cuda()))
out=[];cache={}
for j,v in enumerate(jobs):
    if v['key'] not in cache:
        imgs=[im for h in v['hashes'] for im in visual(h)]
        cache[v['key']]=vectors(imgs)
    frames=cache[v['key']]
    scores=(frames@text_vec[j]).tolist()
    out.append(dict(group=v['group'],scores=scores))
    if j%20==0:print(j,flush=True)
checks={}
for h in json.loads(Path('checks.json').read_text()):
    a,b=vectors([Image.open(h+'_'+suffix+'.jpg').convert('RGB') for suffix in ('seed','cand')])
    checks[h]=float(a@b)
Path('/content/similarities.json').write_text(json.dumps(dict(repo=repo,revision=rev,device=torch.cuda.get_device_name(),transformers=transformers.__version__,torch=str(torch.__version__),matches=out,check=checks)))
print('complete',len(out),len(checks))

