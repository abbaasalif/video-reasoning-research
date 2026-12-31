"""Read-only task adapter for the race study. Extraction is question-blind."""
import numpy as np
# The palette is a vocabulary for reporting observations, never a set of segmentation thresholds.
PALETTE={'blue':(0,55,255),'white':(255,255,255),'yellow':(255,200,0),'red':(255,0,0)}
def name(rgb):
    def norm(x):return np.array(x)/max(1.,float(np.linalg.norm(x)))
    return min(PALETTE,key=lambda k:np.linalg.norm(norm(rgb)-norm(PALETTE[k])))
def firsts(memory):
    if len(memory['lines'])!=2:return []
    out=[];seen=set()
    for e in sorted(memory['events'],key=lambda s:s['time']):
        if e['direction']!='right':continue
        tr=memory['tracks'][e['track']]
        key=(name(tr['rgb']),e['line'])
        if key in seen:continue
        seen.add(key);out.append(dict(**e,color=key[0]))
    return out
def timeline(events):
    lines=[f"{e['time']:.5f} s | {e['color']} | "+['first gate','finish'][e['line']]for e in events]
    return 'Sensor log of first crossings in seconds, ordered by time.\n'+'\n'.join(lines or ['No reliable crossings recorded.'])
def query(events,op,ref):
    """Diagnostic executor. Fails closed on incomplete measurements. Never sends answers to a model."""
    finish=sorted((e['time'],e['color'])for e in events if e['line']==1)
    first={e['color']:e['time']for e in events if e['line']==0}
    order=[col for _,col in finish]
    if set(order)!=set(PALETTE):return None
    if op=='duration':
        if set(first)!=set(order)or any(t<=first[c]for t,c in finish):return None
        return max(finish,key=lambda v:v[0]-first[v[1]])[1]
    i=order.index(ref)+{'before':-1,'after':1}[op]
    return order[i] if 0<=i<len(order)else None
