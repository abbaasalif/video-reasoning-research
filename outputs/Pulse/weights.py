from pathlib import Path
import hashlib,requests
root=Path('../../work/pulse')
model='vit_small_patch16_dinov3.lvd1689m'
rev='3bf4720a82ec2066db88137180ff1f83a675cef0'
file=root/'model.safetensors'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
if __name__=='__main__':
    root.mkdir(exist_ok=True,parents=True)
    for name in ['LICENSE.md','config.json','model.safetensors']:
        u='https://huggingface.co/timm/'+model+'/resolve/'+rev+'/'+name
        head=requests.head(u,timeout=25)
        r=requests.get(u,timeout=170);r.raise_for_status()
        dest=root/name;dest.write_bytes(r.content)
        print(name,sha(dest),len(r.content))
        if name.endswith('safetensors'):assert sha(dest)==head.headers['X-Linked-Etag'].strip('"')

    dest=root/'ssd.pth'
    r=requests.get('https://download.pytorch.org/models/ssdlite320_mobilenet_v3_large_coco-a79551df.pth',timeout=80);r.raise_for_status()
    dest.write_bytes(r.content);assert sha(dest).startswith('a79551df')
