from benchmark import *
import subprocess
def board(ims):
    return np.vstack([np.hstack([cv.copyMakeBorder(cv.resize(x,(384,384),interpolation=cv.INTER_AREA),5,5,5,5,cv.BORDER_CONSTANT,value=(119,119,119)) for x in ims[i:i+4]]) for i in range(0,8,4)])
# Each column alternates reading and counting, independently shuffled within task.
out=Path('boards')
out.mkdir(exist_ok=True)
for j in range(4):
    ids=items()[8*j:8*j+8]
    for arm in ['video','whole','grid','opencv']:
        rows=ids[::2]+ids[1::2]
        random.Random(2026+j*5+['video','whole','grid','opencv'].index(arm)).shuffle(rows)
        # prevent any correspondence from leaking via filenames
        path=out/(arm+str(j+1))
        path.with_suffix('.json').write_text(json.dumps([r['id'] for r in rows]))
        seq=[inputs(r,arm) for r in rows]
        if arm=='video':
            ims=[board(x) for x in zip(*seq)]
            subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1576x788','-r','1/2','-i','-','-r','8','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',str(path.with_suffix('.mp4'))],input=b''.join(im.tobytes() for im in ims),check=True)
        else:cv.imwrite(str(path.with_suffix('.png')),board([x[0] for x in seq]))
