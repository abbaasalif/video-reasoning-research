import os,sys,subprocess,zipfile,shutil,importlib.util,time
from pathlib import Path
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
os.environ['HF_HUB_DOWNLOAD_TIMEOUT']='120'
os.environ['HF_XET_HIGH_PERFORMANCE']='1'
import torch,transformers
gpu=torch.cuda.get_device_name()
print(gpu,transformers.__version__,shutil.disk_usage('/content'),flush=True)
if not importlib.util.find_spec('num2words'):subprocess.run([sys.executable,'-m','pip','install','-q','num2words'],check=True)
if torch.cuda.mem_get_info()[1]<66e9:subprocess.run([sys.executable,'-m','pip','install','-q','--no-deps','bitsandbytes==0.51.0'],check=True)
from huggingface_hub import snapshot_download
import psutil
print('System memory',psutil.virtual_memory().available,flush=True)
if psutil.virtual_memory().available<29e9:raise RuntimeError('High RAM required')
patch="""    if tag=='muse' and torch.cuda.mem_get_info()[1]<19e9:
        conf['quantization_config'].llm_int8_enable_fp32_cpu_offload=True
        conf['device_map']={'model.vision_tower':0,'model.vision_adapter':0,'model.vision_projection':0,
            'model.language_model.embed_tokens':'cpu','model.language_model.norm':0,'lm_head':'cpu',
            'model.language_model.rotary_emb':0}
        for j in range(52):conf['device_map']['model.language_model.layers.'+str(j)]=0 if j<33 else 'cpu'
        print('NF4 with CPU offload',flush=True)
"""
orig=Path('open_vl.py').read_text()
Path('muse_low.py').write_text(orig.replace('    model=tr.AutoModel',patch+'    model=tr.AutoModel').replace("'nf4' if","'nf4_partial_offload' if"))
os.environ['BATCH']='4'
from open_vl import models
tags=['muse']
for tag in tags:
    name,rev=models[tag]
    print('Preparing',tag,flush=True)
    for j in range(4):
        try:
            snapshot_download(name,revision=rev,allow_patterns=['*.json','*.txt','*.safetensors','*.jinja','*.model'],max_workers=6)
            break
        except Exception as e:
            print(type(e).__name__,flush=True)
            import huggingface_hub.constants as hfc
            hfc.HF_HUB_DISABLE_XET=True
    else:
        print(tag,'download failed',flush=True);continue
    print('Running',tag,time.strftime('%H:%M:%S'),flush=True)
    with open(tag+'.log','w') as log:
        rc=subprocess.run([sys.executable,'-u','muse_low.py',tag],stdout=log,stderr=subprocess.STDOUT)
    print(Path(tag+'.log').read_text()[-800:],flush=True)
    if rc.returncode:print(tag+' runner failed',flush=True)
with zipfile.ZipFile('povout.zip','w',8) as z:
    for file in Path('runs').glob('*.jsonl'):z.write(file)
print('Finished all',flush=True)



