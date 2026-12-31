"""Test retrieval actions after locking, separate from loss and QA."""
from harness import *
from score import bank,labels,dump
@torch.inference_mode()
def run():
    records=[]
    nets=models()
    for k,r in bank.items():
        x=decode(r['file'])[0];p,d,g=trace(x)
        b=tensors(examples(p,d,g))
        mask=b['ok_memory'].numpy()
        # Score only valid query rows with two or more valid past candidates.
        use=mask.sum(-1)>=2
        gain=b['memory'].numpy()
        values={m:forward(net,b)['memory'].numpy()for m,net in nets.items()}
        # Simple control. Match current and previous patch mean color.
        rgb=d.reshape(len(d),K,13,9,3).mean(-2)
        values['color']=-np.linalg.norm(rgb[:,:,None,6,:]-rgb[:,None,:,0,:],axis=-1)
        values['oracle']=gain
        base=dict(clip=k,domain='VSTAT'if k in labels else'simulation',family=labels[k]['family']if k in labels else k.rstrip('0123456789'),n=int(use.sum()))
        # A retrieval is useful when it lowers future texture error over a zero texture.
        for name,val in values.items():
            selection=np.where(mask,val,-np.inf).argmax(-1)
            result=np.take_along_axis(gain,selection[...,None],axis=2).squeeze(2)[use]
            records.append(dict(**base,method=name,benefit=float(result.mean()),helps=float((result>0).mean())))
        print(k,flush=True)
    dump('lookup',records)
    sums=[]
    for domain in ['simulation','VSTAT']:
        for name in values:
            a=[r for r in records if r['domain']==domain and r['method']==name]
            sums.append(dict(domain=domain,method=name,benefit=round(np.mean([r['benefit']for r in a]),5),helps=round(np.mean([r['helps']for r in a]),5)))
    dump('lookup_summary',sums)
if __name__=='__main__':run()
