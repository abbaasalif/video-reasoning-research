"""Feature extraction only. Input pixels BGR 192 x 128, output DINOv3 tokens H x W x C."""
from weights import *
import torch,numpy as np,cv2 as cv,timm
cv.setNumThreads(1)
torch.set_num_threads(5)
def unit(z):return z/np.linalg.norm(z,axis=-1,keepdims=True).clip(1e-8)
class Encoder:
    def __init__(self,objects=False):
        assert sha(file)=='2a1ec16ae28ffa07bc0ead0241ee7df9fc26451fe6f9f839b7b3afa0a906b040'
        self.net=timm.create_model(model,pretrained=False,num_classes=0,dynamic_img_size=True,checkpoint_path=str(file)).eval()
        assert self.net.num_prefix_tokens==5
        self.det=None
        if objects:
            from torchvision.models.detection import ssdlite320_mobilenet_v3_large
            assert sha(root/'ssd.pth')=='a79551df90c79834bcd3bb3845ef9d966b5449a3a9b2833ae8404778ca5d65d2'
            self.det=ssdlite320_mobilenet_v3_large(weights=None,weights_backbone=None,num_classes=91,score_thresh=.14,detections_per_img=18).eval()
            self.det.load_state_dict(torch.load(root/'ssd.pth',map_location='cpu',weights_only=True))
    @torch.inference_mode()
    def __call__(self,images):
        tokens=[];boxes=[]
        for i in range(0,len(images),10):
            batch=images[i:i+10]
            x=torch.from_numpy(np.ascontiguousarray(batch[:,:,:,::-1])).permute(0,3,1,2).float()/255.
            if self.det is not None:
                for pred in self.det(list(x)):
                    boxes.append(np.column_stack([pred['boxes'].numpy(),pred['scores'].numpy()]))
            x=torch.nn.functional.interpolate(x,(160,240),mode='bicubic',align_corners=False).clamp(0,1)
            x=(x-torch.tensor([.485,.456,.406])[None,:,None,None])/torch.tensor([.229,.224,.225])[None,:,None,None]
            tokens.append(self.net.forward_features(x)[:,5:].numpy().reshape(len(x),10,15,384))
        return unit(np.concatenate(tokens)),boxes
def desc(tok,im,b):
    # Gaussian pooling over a region with a low-resolution pixel fallback.
    if not len(b):return np.empty((0,432),'f')
    b=np.asarray(b,'f')
    y,x=np.mgrid[0:10,0:15].astype('f')
    p=np.stack([x+.5,y+.5],-1).reshape(-1,2)*12.8
    d=(p[None,:,:]-b[:,None,:2])/np.maximum(b[:,None,2:]*.32,6.4)
    feat=unit(np.exp(-.5*(d*d).sum(-1))@tok.reshape(-1,384))
    color=np.stack([cv.resize(cv.getRectSubPix(im,(max(4,int(w)),max(4,int(h))),(float(x),float(y))),(4,4),interpolation=cv.INTER_AREA).reshape(-1) for x,y,w,h in b]).astype('f')/255.
    return np.column_stack([feat,color])

