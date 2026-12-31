"""Cache the pinned large checkpoint during other readers. No inference."""
from open_vl import models
from huggingface_hub import snapshot_download
name,rev=models['muse']
snapshot_download(name,revision=rev,allow_patterns=['*.json','*.txt','*.safetensors','*.jinja','*.model'],max_workers=4)
