"""Download the two revisions to the approved Colab VM. No hosted model APIs."""
import sys,torch,subprocess
from pathlib import Path
gpu=torch.cuda.get_device_name()
assert any(k in gpu.lower()for k in ('l4','a100','h100','rtx pro 6000'))
print('Device',gpu,flush=True)
code="""import os,torch,transformers
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180')
from huggingface_hub import snapshot_download
print(torch.cuda.get_device_name(),torch.__version__,transformers.__version__,flush=True)
for name,revision in [('Qwen/Qwen3-VL-2B-Instruct','89644892e4d85e24eaac8bacfd4f463576704203'),('HuggingFaceTB/SmolVLM2-2.2B-Instruct','be92141c8d0ceb98596a923c308ac2bbb4a7c466')]:
    snapshot_download(name,revision=revision,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja','*.model'],ignore_patterns=['onnx/*','original/*','*onnx*'])
    print('Cached',name,flush=True)
print('ready',flush=True)
"""
with Path('/content/flow39-weights.log').open('w')as f:
    job=subprocess.Popen([sys.executable,'-u','-c',code],stdout=f,stderr=subprocess.STDOUT,cwd='/content',start_new_session=True)
print('Started pinned downloads',job.pid,flush=True)
