"""Matched prompt, matched number of native video frames. Same data as qwen.py."""
import qwen
from benchmark import *
def controlled_inputs(row,arm):
    f=inputs(row,'video')
    if arm=='repeat':return [recover(f)]*4
    return f
qwen.inputs=controlled_inputs
qwen.prompt=lambda kind,arm:'Four frames of one static image. Black indicates hidden areas. '+prompt(kind,'whole')[11:]
for model,tag in [('Qwen/Qwen3-VL-2B-Instruct','matched3'),('Qwen/Qwen2.5-VL-3B-Instruct','matched2')]:
    qwen.evaluate(model,tag,['video','repeat'])
