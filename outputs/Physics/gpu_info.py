import torch,json
from pathlib import Path
hardware=dict(device=torch.cuda.get_device_name(),bytes=torch.cuda.get_device_properties(0).total_memory,capability=torch.cuda.get_device_capability(),torch=str(torch.__version__))
Path('hardware.json').write_text(json.dumps(hardware))
print(hardware)
