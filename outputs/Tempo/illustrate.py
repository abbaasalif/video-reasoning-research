"""Build post-hoc illustrated cases using the exact frozen visual requests."""
from tables import *
def main():
    x=read('examples')
    q=load('questions.json');keys=load('keys.json')
    d={r['id']:r for r in read('reader_spread')}
    out=[];add=out.append
    def figure(k,method,sheet):
        path=load('records/'+k[:-1]+'.json')['routes'][method]
        name=dict(zip(arms,names))[method]
        add('**'+name+'** · '+('first' if sheet==0 else 'second')+' sheet for '+k)
        add('!['+name+' input frames, '+k+', sheet '+str(sheet+1)+'](cache/'+path['hashes'][sheet]+'.jpg)')
    def case(k,model):
        a=[r for r in x if r['id']==k]
        r=d[k];text=q[k]['question'].splitlines()
        ans=next(t for t in text if t.startswith('('+r['key']+')'))
        add('**'+text[0]+'** The published answer is **'+ans+'**. [Open '+k+' in the viewer](Study.html#'+k+'/'+model+'/adapter).')
        add(table(['Readers','Frozen physics','Adapter','Fixes','Losses','Never right'],[
            [name]+[str(sum(t[m]==t['key']for t in sub))+' / '+str(len(sub))for m in ['simulation','adapter']]+
            [sum(t['simulation']!=t['key']==t['adapter']for t in sub),sum(t['adapter']!=t['key']==t['simulation']for t in sub),sum(int(t['right'])==0 for t in sub)]for name,group in [('Hosted',tags[:6]),('Open weights',tags[6:])]if (sub:=[t for t in a if t['model']in group])]))
    add('# Where the selected frames help and where they fail')
    add('[Study results](Findings.md) · [All model scores](Tables.md) · [Error analysis](Diagnostics.md)')
    add('We chose these examples after seeing the outcomes. Each picture is one of two actual input sheets. Open a case to see the other sheet, original video, intervals, all answer choices and every response. “Never right” counts readers that missed this question under all seven methods.')
    add('## A missing presentation becomes visible')
    case('v08x','neon')
    assert (d['v08x']['simulation_hits'],d['v08x']['adapter_hits'])==('6','7')
    add('The person repeatedly holds up objects against a white background. The frozen selector samples six of the seven annotated presentations. At frames 615 and 637 we see the tabletop, and by frame 732 the hand is gone again. The sixth presentation lasts from frame 662 through 724. The adapter selects frame 666, which shows the hand returning with a dark object. All seven presentations now have at least one sampled frame.')
    figure('v08x','simulation',1);figure('v08x','adapter',1)
    add('The hosted readers all missed the original count. GPT-6.3 Astra, Claude Sonnet 5.6 and Gemini 4 Neon recovered it with the adapter. Uniform sampling also worked for these three readers. Multiple frames changed, so this comparison cannot isolate the effect of frame 666.')
    add('## Same count and complete coverage, different answers')
    case('v55x','gpt')
    assert (d['v55x']['simulation_hits'],d['v55x']['adapter_hits'])==('7','7')
    add('Here both methods cover all seven presentations. The person shows a fork and several plates. Neighboring frames can show the same object twice within one presentation. The same object can also return in a later presentation. The two situations require different counts.')
    figure('v55x','simulation',0);figure('v55x','adapter',0)
    add('With the adapter, GPT-5.4 mini and Claude Sonnet 4.6 chose three presentations and Gemini 3.5 Flash Lite chose eight. All three had chosen seven with the frozen selector. The evidence includes the relevant intervals, but the final letters do not tell us whether an error came from grouping, visibility or an answer preference.')
    add('## Matching a cover to the right container')
    case('v61x','astra')
    figure('v61x','adapter',0)
    add('A thin turquoise lid is visible on a transparent container by frame 94. A green cover sits at an angle on the large blue container by frame 182. The reader must determine which attempts count, decide whether each cover belongs and preserve the order. This is harder to verify from a distant view than a simple change of position. The published key marks the first and second attempts as mismatches.')
    case('v61y','neon')
    add('These two questions share identical unguided images. One asks about identity and order, the other about the count. The choice sets differ, so a score difference alone cannot isolate order reasoning.')
    add('## Small camera motions and ambiguous wording')
    case('v25x','neon');case('v32y','astra')
    figure('v32y','adapter',1)
    add('Both recordings are labeled “moving” in the source metadata. All six hosted readers chose “static or shaking” under every method, even though the letter assigned to that answer changes between clips. On these small images much of the background stays in place, and the alternative explicitly includes shaking. The benchmark does not give the reader a motion threshold. This is an error against the supplied key, with possible ambiguity about the category. We kept the original score.')
    add('Source recordings and questions from Google DeepMind’s [Perception Test](https://github.com/google-deepmind/perception_test), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We resized frames and added timestamps. [Original video IDs](sources.csv) · [All reader choices](examples.csv)')
    Path('Examples.md').write_text('\n\n'.join(out)+'\n',encoding='utf-8')
if __name__=='__main__':main()
