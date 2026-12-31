"""Run from the directory containing benchmark.py and data/. Colab T4."""
from benchmark import *
from PIL import Image
import torch, transformers, os, datetime
from transformers import AutoProcessor, AutoModelForImageTextToText
def evaluate(name,tag,arms):
    print(name,torch.__version__,transformers.__version__,torch.cuda.get_device_name(),flush=True)
    model=AutoModelForImageTextToText.from_pretrained(name,dtype=torch.float16,device_map={"":"cuda:0"},attn_implementation="sdpa").eval()
    proc=AutoProcessor.from_pretrained(name)
    path=Path(tag+'.jsonl')
    done={(x['id'],x['arm']) for x in map(json.loads,path.read_text().splitlines())} if path.exists() else set()
    @torch.inference_mode()
    def ask(frames,question,video):
        content=[{'type':'video'}] if video else [{'type':'image'} for _ in frames]
        content.append({'type':'text','text':question})
        s=proc.apply_chat_template([{'role':'user','content':content}],tokenize=False,add_generation_prompt=True)
        rgb=np.array([cv.cvtColor(f,cv.COLOR_BGR2RGB) for f in frames])
        args=dict(videos=[rgb],video_metadata=[dict(fps=2,total_num_frames=4,duration=2.0,frames_indices=np.arange(4))],do_sample_frames=False) if video else dict(images=[Image.fromarray(f) for f in rgb])
        b=proc(text=[s],return_tensors="pt",**args).to("cuda")
        ids=model.generate(**b,do_sample=False,max_new_tokens=32)
        return proc.batch_decode(ids[:,b.input_ids.shape[1]:],skip_special_tokens=True)[0],b.input_ids.shape[1]
    for row in items():
        for arm in arms:
            if (row['id'],arm) in done:continue
            base='video' if arm=='images' else arm
            msg=prompt(row['kind'],base)
            ans,n=ask(inputs(row,base),msg,arm in ('video','reverse','repeat'))
            rec=dict(id=row['id'],arm=arm,model=name,revision=getattr(model.config,'_commit_hash',None),prompt=msg,output=ans,tokens=n,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
            with path.open('a') as f:f.write(json.dumps(rec)+'\n')
            if row['id']=='M01' or arm==arms[-1]:print(row['id'],arm,repr(ans),n,flush=True)
    print('finished',tag)
if __name__=='__main__':
    evaluate('Qwen/Qwen2.5-VL-3B-Instruct','qwen',['video','whole','grid','opencv','images','reverse','repeat','single'])
    evaluate('Qwen/Qwen3-VL-2B-Instruct','qwen3',['video','whole','grid','opencv','images','reverse','repeat','single'])
