"""Extra checks of the primary comparisons on prespecified exclusions. No added hypotheses."""
from collections import Counter
from panel import load,read,write,table
from inference import match_table,blocks,pairs_for,contrast,CONTRASTS,MEASURES,SCOPES,correct
def selections():
    set0={'O200'}
    metadata=set(load('preflight.json')['count_discrepancies'])
    close={r['id']for r in read('overlap.csv')if min(float(r['panel_distance']),float(r['previous_distance']))<=.30}
    assert set0<=metadata
    return dict(remove_O200=set0,exact_frame_count=metadata,omit_similar=close,both_filters=close|metadata)
def main():
    exclusions=selections()
    write('exclusions.json',{key:sorted(v)for key,v in exclusions.items()})
    result=[]
    for tie,path in [('first','pairs.csv'),('last','pairs_last.csv')]:
        rows=read(path)
        for key,excl in exclusions.items():
            keep=[r for r in rows if r['id']not in excl]
            ids=sorted({(r['id'],r['cell'])for r in keep})
            assert len(ids)==256-len(excl)
            wide=match_table(keep)
            ix=blocks(ids);out=[]
            for name,a,b in CONTRASTS:
                for scope in SCOPES:
                    g=list(pairs_for(wide,a,b,scope))
                    for metric in MEASURES:
                        out.append(dict(subset=key,analysis=tie,interface=name,base=a,alternative=b,scope=scope,**contrast(g,metric,ix)))
            correct(out);result.extend(out)
        del rows
    table('sensitivity.csv',result)
    print('Sensitivity exclusions',[(k,len(v))for k,v in exclusions.items()])
if __name__=='__main__':main()
