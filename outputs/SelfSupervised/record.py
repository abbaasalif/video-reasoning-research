"""Export trajectories, contact onsets and first crossings. Units are meters and seconds."""
from world import *
import mujoco as mj
from concurrent.futures import ProcessPoolExecutor
def run(item):
    k,w=item
    m=build(w['pins'])
    t,q,c=simulate(m,w['start_y'],True)
    tf,_,_=simulate(build(w['pins'],DT/2),w['start_y'])
    for times in [t,tf]:
        assert np.isfinite(times).all() and answer(times,w['query'],w['ref'])==w['expected']
    assert np.min(q[:,:,2])>.021 and np.max(q[:,:,2])<.06
    assert np.all(abs(q[:,:,0])<=X-R+.003) and np.all(abs(q[:,:,1])<=Y-R+.003)
    for j,x in enumerate(GATES):
        for a in range(4):
            f=int(np.argmax(q[:,a,0]>=x))
            assert 0<=f/FPS-t[a,j]<=1/FPS+1e-6
    Path('xml',k+'.xml').write_text(mjcf(w['pins']))
    save('truth/'+k+'.json',dict(engine=mj.__version__,crossings=t.tolist(),half_step=tf.tolist(),contacts=c,pose=q.tolist()))
    return k
if __name__=='__main__':
    for d in ['truth','xml']:Path(d).mkdir(exist_ok=True)
    rng=random.Random(726291);lst=[]
    letters={typ:rng.sample(range(4),4)for typ in ['before','after','duration']}
    for w in load('worlds.json'):
        typ=w['query'];index=w['index'];ref=COLORS[w['ref']]
        order=[None]*4
        for j,ans in enumerate(w['answers']):order[letters[typ][(index+j)%4]]=ans
        left=list(set(range(4))-set(w['answers']));rng.shuffle(left)
        order=[left.pop()if v is None else v for v in order]
        stem='The marbles roll left to right. Count only the first left-to-right crossing by the center of each marble. The thin white stripe on the left is the first gate and the checkered stripe on the right is the finish.\n'
        if typ=='duration':stem+='Which marble took the LONGEST time from crossing the first gate to crossing the finish?'
        else:stem+=f'Which marble crossed the finish immediately {typ.upper()} the {ref} marble?'
        question=stem+'\n'+'\n'.join('('+c+') '+COLORS[i] for c,i in zip('ABCD',order))
        for j,ys in enumerate(w['ys']):
            ans=w['answers'][j]
            lst.append(dict(query=typ,pair=typ+str(index+1),variant=j,pins=w['pins'],start_y=ys,ref=w['ref'],question=question,choices=[COLORS[i]for i in order],changed=COLORS[w['changed']],expected=ans,answer='ABCD'[order.index(ans)]))
    rng.shuffle(lst)
    labels={f'h{i+1:02d}':v for i,v in enumerate(lst)}
    save('labels.json',labels)
    with ProcessPoolExecutor(5)as pool:print('recorded',list(pool.map(run,labels.items())))

