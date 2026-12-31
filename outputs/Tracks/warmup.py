import os,sys,subprocess
os.chdir('/content')
code="""import os,torch,transformers
os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='160')
from huggingface_hub import snapshot_download
print(torch.cuda.get_device_name(),torch.__version__,transformers.__version__,flush=True)
snapshot_download('Qwen/Qwen3-VL-2B-Instruct',revision='89644892e4d85e24eaac8bacfd4f463576704203',allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'])
print('ready',flush=True)
"""
p=subprocess.Popen([sys.executable,'-u','-c',code],stdout=open('weights.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
print(p.pid)
