"""Read immutable first responses, validate causal replay, score and estimate paired effects."""
from stage import *
import numpy as np,csv,collections
titles=dict(zip(tags,['GPT-5.4 mini','GPT-6.3 Astra','Claude Sonnet 4.6','Claude Sonnet 5.6','Gemini 3.5 Flash Lite','Gemini 4 Neon','Qwen2.5-VL 3B','Qwen3-VL 2B','Qwen3.5 4B','Qwen4 35B-A3B','SmolVLM2 2.2B','Muse Glimmer 1.5 30B']))
planned=tags[:]
tags=[t for t in planned if len(records(Path('runs',t+'.jsonl')))==832]

def write(name,rows):
    with Path(name+'.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def csvrows(name):
    with Path(name+'.csv').open('r',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
