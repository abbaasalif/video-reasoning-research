from dense import *
from engine import direction,window
global32=list(range(2,128,4))
layout='Read two numbered contact sheets in row order from left to right. Views 01-32 sample a single video chronologically. Missing pixels were reconstructed from nearby frames and can cause artifacts. '
def emit(t,a,trace,ref,tr,add,queries,seen):
    uid,key,g=t['id'],t['key'],t['group']
    assert sha(a.tobytes())==trace['frames_hash']
    full=[board(a,global32[:16]),board(a,global32[16:],17)]
    q=t['question'];rel=direction(q)
    opt=t['options'].splitlines()
    assert 'cannot answer' in opt[-1].lower(),opt
    letters=''.join(o[0] for o in opt[:-1])
    ask='\n'+q+'\n'+t['options']+'\nReply with only one option letter.'
    add(uid,key,'direct',layout+ask,full)
    c=0 if ref['start'] else tr['center']
    ix=window(c,rel) if ref['start'] or tr['status']!='absent' else []
    n=len(ix)
    if ix:
        assert all(i<c if rel=='before' else i>c for i in ix)
        ix=[ix[round(j*(n-1)/15)] for j in range(16)]
        first=list(range(4,128,8))
        zoom=[board(a,first),board(a,ix,17)]
        prompt=f'Read each sheet left to right in row order. Views 01-16 sample the whole video. Views 17-32 restart a separate timeline with {n} distinct chronological samples strictly {rel.upper()} the estimated reference ({ref["phrase"]}). Some may repeat. The reference estimate and pixel reconstruction can be wrong. Check both sheets.'
    else:zoom,prompt=full,layout
    add(uid,key,'focus',prompt+ask,zoom)
    def times(indices):return [trace['slots'][j]['seconds'] for j in indices]
    queries.append(dict(id=uid,key=key,group=g,relation=rel,letters=letters,start=ref['start'],order_only=q.startswith('Which of the listed views'),reference=ref['phrase'],status=tr['status'],center=c,seconds=times([c])[0],window=ix,window_seconds=times(ix),global_seconds=times(global32),source_sha=trace['sha'],frames_hash=trace['frames_hash']))
    if g in seen:assert seen[g]==t['options']
    else:
        seen[g]=t['options']
        lines='\n'.join(['Reference. '+ref['phrase']]+opt[:-1])
        k=len(opt)
        msg=layout+f'Locate each description independently. For each, give the single view number (1 to 32) that shows it most clearly, or 0 if it never appears. Include the reference first, then one number per option in order. Output exactly {k} integers separated by spaces. No labels or explanation.\n'+lines
        add(g,key,'locate',msg,full)
