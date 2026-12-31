from viewer import *
def md(head,rows):
    return '\n'.join(['| '+' | '.join(map(str,x))+' |' for x in [head,['---']+['---:']*(len(head)-1)]+rows])
def fmt(a,b):return f"{100*int(a)/int(b):.1f}%"
def table_scores(prefix,subset,detail=False):
    z=[r for r in read(prefix+'scores') if r['subset']==subset and r['tag']!='all']
    cols=arms if subset=='controlled' else arms[:3]
    if detail:
        return md(['Checkpoint','N','Frames','Ordered','Shuffled','Lookup','Invalid per arm'],[[names[x['tag']],x['n']]+[x[a] for a in cols]+[' / '.join(x[a+'_invalid'] for a in cols)] for x in z])
    return md(['Checkpoint','N','Frames','Ordered','Shuffled']+(['Lookup'] if len(cols)==4 else []),[[names[x['tag']],x['n']]+[fmt(x[a],x['n']) for a in cols] for x in z])
def operator(prefix,arm):
    v={(r['tag'],r['subset']):r for r in read(prefix+'scores')}
    tags=[t for t in names if (t,'controlled') in v]
    return md(['Checkpoint','Before','After','Between','Repeat'],[[names[t]]+[v[t,k][arm] for k in kinds] for t in tags])
def order():
    z={(r['tag'],r['kind']):r for r in read('order_scores')}
    return md(['Checkpoint','Before ↑','Before ↓','After ↑','After ↓','Aligned / 128','Opposed / 128'],[[names[t]]+[z[t,k][a] for k in ['before','after'] for a in ['ascending','descending']]+[z[t,'both'][a] for a in ['aligned','opposed']] for t in names if (t,'both') in z])
def make():
    text=['# Accuracy and response validity','All main controlled cells share the same 256 questions. The last column of each count table lists invalid answers in the same order as the four conditions. Invalid replies count as errors. Read the one-letter tables for open checkpoints with many cutoffs.']
    text.extend(['## Main comparison','Hosted checkpoints include cutoff retries. Open checkpoints use single-letter decoding. Compare conditions within rows. The [paired changes](main_effects.csv) include gains, losses and schedule bootstrap intervals.',table_scores('main_','controlled',True),table_scores('main_','controlled'),'### Ordered timelines by operation','Each operation has 64 questions.',operator('main_','ordered'),'### Real-video pilot','Each checkpoint answered ten questions on five selected clips.',table_scores('main_','real')])
    for prefix,title in [('','First pass'),('expanded_','Longer retries for hosted responses that reached the token limit'),('fixed_','Single-letter decoding for open checkpoints')]:
        if not Path(prefix+'scores.csv').exists():continue
        text.extend(['## '+title,table_scores(prefix,'controlled',True),table_scores(prefix,'controlled')])
        for arm in arms[:3]:
            text.extend(['### '+arm.capitalize()+' by operation','Each cell counts correct answers out of 64.',operator(prefix,arm)])
        text.extend(['### Real pilot',table_scores(prefix,'real')])
    text.extend(['## Fourth-crossing follow-up','Arrows indicate timestamps increasing ↑ or decreasing ↓ down the page. Each direction and display cell counts correct answers out of 64. Aligned means descending for before and ascending for after. The opposite arrangement is called opposed. The hosted checkpoints used free generation. The open checkpoints used restricted decoding.',order()])
    Path('Tables.md').write_text('\n\n'.join(text)+'\n',encoding='utf8')
if __name__=='__main__':make()
