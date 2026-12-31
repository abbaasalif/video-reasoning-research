"""Frozen E36 question and evidence templates. No key, score or model imports."""
from itertools import product
AXES=('horizontal','vertical')
DIR=(('left','right'),('up','down'))
POS=('rightmost','lowest')
NEG=('leftmost','highest')
TIMES=('first frame','last frame')
GLOSS='Positive horizontal means right. Positive vertical means down. '
BOTH='Positive horizontal means right. Negative horizontal means left. Positive vertical means down. Negative vertical means up. '
DUAL=tuple(k+suffix for k in ('xy','yx')for suffix in ('','_other','_target','_both'))
SIMPLE=('xy','single','word','positions')
CORE=('image',)+DUAL+('single','explicit','bare','polarity','word_gloss','word','positions')
def texts(keys):return tuple('text_'+k for k in keys)
MAIN=CORE+texts(('xy','single','polarity','word','positions'))
PLAN={
 'direction':MAIN,
 'endpoint':MAIN,
 'axis':('image','xy','text_xy'),
 'lookup':('xy','yx','text_xy','text_yx'),
 'sign':('xy','yx','xy_other','yx_other','single','bare','text_xy','text_single','text_bare'),
 'rephrase_dir':SIMPLE,
 'rephrase_end':SIMPLE,
 'opposite':SIMPLE,
 'rename':SIMPLE,
}
def blocks():
    for axis in (0,1):
        for question,options in PLAN.items():
            for arm in options:
                yield axis,question,arm
def versions():
    return product((0,1),(0,1)) # swap options then reverse playback
def supplied(ends,axis,arm,rev):
    kind=arm.removeprefix('text_')
    initial,final=ends[::-1] if rev else ends
    vec=[b-a for a,b in zip(initial,final)]
    main=kind.split('_')[0]
    if kind in DUAL:
        if kind.endswith(('_target','_both')):vec[axis]*=-1
        if kind.endswith(('_other','_both')):vec[1-axis]*=-1
    return kind,initial,final,vec
def evidence(ends,axis,arm,rev):
    kind,initial,final,vec=supplied(ends,axis,arm,rev)
    head=''if arm.startswith('text_')else'These 15 frames are in playback order. '
    head+='The target is the object marked by a magenta dot in the middle frame. Use image coordinates, including any camera movement. '
    if kind=='image':return head
    name=AXES[axis].capitalize()
    if kind=='positions':
        return head+f'Visible center positions in pixels at the two endpoints, in playback order. {name} [{initial[axis]:.3f}, {final[axis]:.3f}]. '+GLOSS
    if kind in ('word','word_gloss'):
        word=DIR[axis][int(vec[axis]>0)]
        return head+f'From the first frame to the last, the visible center moved {word} on the {AXES[axis]} image axis. '+(GLOSS if kind=='word_gloss'else'')
    head+='Estimated change of the object center from first to last in pixels. '
    if kind in DUAL:
        x,y=vec
        head+=f'Horizontal {x:+.3f}, vertical {y:+.3f}. 'if kind.startswith('xy')else f'Vertical {y:+.3f}, horizontal {x:+.3f}. '
    elif kind=='polarity':
        head+=name+(' positive. 'if vec[axis]>0 else' negative. ')
    else:
        assert kind in ('single','explicit','bare')
        head+=f'{name} {vec[axis]:+.3f}. '
    return head+(''if kind=='bare'else BOTH if kind=='explicit'else GLOSS)
def prompt(ends,axis,question,arm,order,rev):
    assert arm in PLAN[question] and order in (0,1)and rev in (0,1)
    context=evidence(ends,axis,arm,rev)
    name=AXES[axis]
    if question=='axis':
        stem=f'To decide in which of the first and last frames the visible center is {POS[axis]}, which image axis should you compare?'
        opts=AXES
    elif question=='lookup':
        stem=f'Which of the two printed changes is the {name} change in pixels?'
        opts=tuple(f'{v:+.3f}'for v in supplied(ends,axis,arm,rev)[-1])
    elif question=='sign':
        stem=f'What is the sign of the printed {name} change?'
        opts=('negative','positive')
    elif question=='direction':
        stem=f'From the first frame to the last, which way does its visible center move on the {name} image axis?'
        opts=DIR[axis]
    elif question=='rephrase_dir':
        stem=f'Compare the two ends of this clip. On the {name} image axis, where does its center finish relative to where it started?'
        opts=DIR[axis]
    elif question=='rephrase_end':
        phrase=('farther to the right','lower down')[axis]
        stem=f'Looking only at the two ends of this clip, when is the visible center {phrase} on the screen?'
        opts=TIMES
    else:
        assert question in ('endpoint','opposite','rename')
        side=(NEG if question=='opposite'else POS)[axis]
        stem=f'In which frame is its visible center {side} in the image? Compare the first and last frames only.'
        opts=('start','end')if question=='rename'else TIMES
    assert opts[0]!=opts[1]
    return context+stem+'\nA. '+opts[order]+'\nB. '+opts[1-order]+'\nReply with only A or B.'
if __name__=='__main__':
    cases=list(blocks())
    print('Per video',len(cases),'blocks,',len(cases)*4,'decisions,',sum(not a.startswith('text_')for u,q,a in cases)*4,'visual decisions')
    print('Total',len(cases)*4*160)
