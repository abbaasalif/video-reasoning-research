"""Separate image-free program-writing probe. Store text only."""
from hosted import *
base='Write Python using cv2 and numpy. frames is a list of 8 or 16 equal sized 256x256 BGR uint8 arrays in time order. Return only imports and a short function solve(frames). No file access, display or examples. '
qs={'merge':'Each frame shows some tiles of a static color image, other pixels are black. Tiles may repeat. Restore and return the original uint8 BGR array.',
    'cross':'Each frame shows a solid red disk and a solid blue disk on a dark background with small yellow distractors and a white dashed vertical line at x=128. Each disk crosses once. Return "RED" or "BLUE" for the disk whose center crosses first, for motion in either direction.'}
tips={'merge':' Use a pixel operation with zero as identity and no change for repeated observations.',
      'cross':' Compare the horizontal centroids to 128 in each frame. Detect the first side change separately by color. Use signed channel differences to reject yellow.'}
if __name__=='__main__':
    target=Path('code',p+'.jsonl')
    done={(r['task'],r['hint']) for r in read(target)}
    for k in qs:
        for h in (0,1):
            if (k,h) in done:continue
            msg=base+qs[k]+(tips[k] if h else '')
            c=ask(msg,[],'coding',{'id':k+str(h)})
            append(target,dict(task=k,hint=h,prompt=msg,utc=utc(),**c))
            print(p,k,h,c['stop'],flush=True)
