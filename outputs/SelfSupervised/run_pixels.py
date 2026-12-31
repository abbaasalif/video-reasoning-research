"""Isolated data flow. No reference files, task prompts or scene programs are read."""
from extract import *
import time
@torch.inference_mode()
def process(src,out,weights,wait=False):
    net=loadnet(weights);out.mkdir(exist_ok=True,parents=True)
    for i in range(24):
        path=src/f'h{i+1:02d}.mp4'
        while wait and not path.is_file():time.sleep(2)
        obj=extract(path,net,True)
        x,fps=read(path)
        # Majority identical initial frames force the temporal median to be the initial image.
        # The scenes are static. No initial idle frames are supplied to the object tracker.
        obs=[candidates(pseudo(im,x[0]),im)for im in x]
        obj['idle']=collect(obs,landmarks(x[0]),fps)
        obj['weights']=digest(weights)
        (out/(path.stem+'.json')).write_text(json.dumps(obj))
        print(path.stem,'committed',flush=True)
if __name__=='__main__':process(Path('videos'),Path('memory'),Path('frozen/weights.pt'),'--wait'in __import__('sys').argv)
