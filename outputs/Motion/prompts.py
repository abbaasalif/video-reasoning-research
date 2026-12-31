"""The full prompt generator. Shared across the GPU run and offline verification."""
from itertools import product
ARMS=('image','estimate','guided','exact','wrong','text_estimate','text_exact','explicit_estimate','explicit_exact')
FORMS=('direction','endpoint')
def conditions(axes):
    for u,form,arm,order,rev in product(axes,FORMS,ARMS,(0,1),(0,1)):
        yield dict(axis=u,form=form,arm=arm,order=order,rev=rev)
def wording(axis,form,order):
    if form=='endpoint':
        side=('rightmost','lowest')[axis]
        stem=f'In which frame is its visible center {side} in the image? Compare the first and last frames only.'
        opts=('first frame','last frame')
    elif form=='direction':
        name=('horizontal','vertical')[axis]
        stem=f'From the first frame to the last, which way does its visible center move on the {name} image axis?'
        opts=(('left','right'),('up','down'))[axis]
    else:raise ValueError(form)
    return stem+'\nA. '+opts[order]+'\nB. '+opts[1-order]
def stimulus(row,values):
    arm=row['arm']
    assert arm in ARMS
    images=not arm.startswith('text_')
    desc='These 15 frames are in playback order. ' if images else ''
    desc+='The target is the object marked by a magenta dot in the middle frame. Use image coordinates, including any camera movement. '
    if arm!='image':
        field=arm.rsplit('_',1)[-1]
        x,y=values['exact' if field=='wrong'else field]
        if (field=='wrong')^bool(row['rev']):x,y=-x,-y
        desc+=f'Estimated change of the object center from first to last in pixels. Horizontal {x:+.3f}, vertical {y:+.3f}. '
        if arm.startswith('explicit_'):
            desc+='Positive horizontal means right. Negative horizontal means left. Positive vertical means down. Negative vertical means up. '
        else:
            desc+='Positive horizontal means right. Positive vertical means down. '
    return desc+wording(row['axis'],row['form'],row['order'])+'\nReply with only A or B.'
