"""Test previously reviewed crossing programs against the held-out swaps."""
from audit import *
from matched import control_items,control_frames
import importlib
if __name__=='__main__':
    results=[]
    for tag in ['claude','gemini','gpt']:
        for h in [0,1]:
            solve=importlib.import_module('reviewed.'+tag+'_cross'+str(h)).solve
            for r in control_items():
                fs=control_frames(r)
                start=time.monotonic()
                y=solve(fs)
                results.append(dict(model=tag,program='cross',hint=h,id=r['id'],actual=y,target=r['answer'],correct=int(y==r['answer']),seconds=round(time.monotonic()-start,5)))
    save('control/program_results',results)
    print(Counter((x['model'],x['hint']) for x in results if x['correct']))
