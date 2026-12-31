"""An accessible interval plot. All intervals resample source clips."""
def forest(tags,models,changes):
    h=104+len(tags)*36
    def text(x,y,s,anchor='start',b=False,c='#173540'):
        return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="14" font-weight="{650 if b else 400}">{s}</text>'
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 {h}" role="img" aria-label="Change in accuracy with ordered memory versus direct viewing, in percentage points" style="display:block;background:white;min-width:860px;width:100%">']
    bottom=h-38
    for i,t in enumerate(tags):
        y=79+i*36
        if i%2 or t=='combined':svg.append(f'<rect x="0" y="{y-22}" width="1010" height="36" fill="#eef4f1"/>')
        svg.append(text(14,y+5,models[t],b=t=='combined'))
    for g,center,title in [('events',360,'Original event accuracy'),('pairs',775,'Both directions correct')]:
        svg.append(text(center,26,title,'middle',True))
        limit=max(50,max(abs(float(changes[t,g,'direct','memory'][w])) for w in ('lo_pp','hi_pp') for t in tags))
        scale=145/limit
        for x in [-50,-25,0,25,50]:
            xx=center+x*scale
            svg.append(f'<path d="M{xx} 54V{bottom}" stroke="{("#546e78" if not x else "#c7d6d4")}"/>')
            svg.append(text(xx,48,str(x),'middle'))
        for i,t in enumerate(tags):
            y=79+i*36
            r=changes[t,g,'direct','memory']
            d,lo,hi=(float(r[k]) for k in ('delta_pp','lo_pp','hi_pp'))
            color='#007668' if d>0 else '#a63726' if d<0 else '#35505b'
            svg.append(f'<path d="M{center+scale*lo} {y}H{center+scale*hi}" stroke="{color}" stroke-width="3"/><circle cx="{center+scale*d}" cy="{y}" r="5.5" fill="{color}"/>')
            svg.append(text(center+206,y+5,f'{d:+.1f}','end',True,color))
    svg.append(text(14,h-12,'Dots show changes in percentage points. Lines show 95% intervals from resampling clips. Positive values favor ordered notes.'))
    return '<div class="scroll">'+''.join(svg)+'</svg></div>'
