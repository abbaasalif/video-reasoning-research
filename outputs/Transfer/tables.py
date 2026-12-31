from score import *
def table(head,body):
    return '\n'+'| '+' | '.join(head)+' |\n|'+'---|'*len(head)+'\n'+''.join('| '+' | '.join(str(t)for t in r)+' |\n'for r in body)+'\n'
def label(f):return f.replace('_',' ').capitalize()
def report():
    s=rows('scores');p=rows('paired');q=rows('quality_summary');tr=rows('trials')
    idx={(r['model'],r['family'],r['method']):r for r in s}
    pair={(r['model'],r['family'],r['baseline']):r for r in p}
    def perf(m,f):
        a=[idx[m,f,u]for u in arms];b=pair[m,f,'raw']
        return [a[0]['n']]+[r['correct']for r in a]+[b['gained'],b['lost'],b['delta'],b['low']+' to '+b['high']]
    keys=['all','hosted','open']+tags
    head=['N','Uniform','Raw','Learned','Gains','Losses','Δ pp','95% interval']
    body=['# Cross-scenario transfer results','[Main findings](Findings.md) · [Open viewer](Study.html) · [Reproduction](README.md)',
    'Each condition shows the number correct. Gains, losses, changes in percentage points and intervals compare learned with raw. Each model answers the same 24 videos. They are the sampling units. The two model groups differ in decoding and should be interpreted separately.',
    '## Models',table(['Model']+head,[[models.get(m,m.capitalize()),*perf(m,'all')]for m in keys]),
    '## Activities',table(['Activity']+head,[[label(f),*perf('all',f)]for f in families]),
    'We used 20,000 bootstrap samples with seed 701, resampling four videos with replacement within each family and carrying the entire set of paired model outputs together. These percentile intervals are conditional on the chosen videos, families and models. Four videos per family give very unstable intervals. No correction for multiple exploratory comparisons was made.',
    '## Sensitivity to the baseline and parser',
    table(['Group','Learned vs','Gained','Lost','Δ pp','95% interval'],[[r['model'],r['baseline'],r['gained'],r['lost'],r['delta'],r['low']+' to '+r['high']]for r in p if r['family']=='all'and r['model']in keys[:3]]),
    table(['Group','Method','N','Correct','Invalid','Alternative parse correct'],[[r['model'],r['method'],r['n'],r['correct'],r['invalid'],r['audit']]for r in s if r['family']=='all'and r['model']in keys[:3]]),
    'A missing or unparseable answer counts as wrong. The alternative parser also checks for an explicit option or its exact text. Hosted outputs were parsed from provider text. Open checkpoints constrained generation to a legal letter. The GPU was a Colab L4 with Torch 2.14.1+cu130 and Transformers 5.24.1. Qwen4 used llama.cpp build 13681 with Q4_K_M weights. Muse Glimmer used 4-bit NF4 with its vision input projection restored in floating point. Checkpoint identifiers and usage are in [usage.csv](usage.csv).',
    '## Influence of individual families',
    'These retrospective omissions change only the scoring population. Nothing is retrained or retuned. The remaining five families have 240 paired model answers.',
    table(['Omitted','Uniform','Raw','Learned','Learned − raw, pp'],[[label(f),*[int(idx['all','all',a]['correct'])-int(idx['all',f,a]['correct'])for a in arms],round(100*sum(int(r['change_vs_raw'])for r in tr if r['family']!=f and r['method']=='learned')/240,2)]for f in families]),
    '## What was learned',
    'Each of 24 unlabeled simulated videos contributes 512 randomly drawn pairs of different frames. At 36 × 24 pixels we summarize absolute color change, pooled local change, channel maxima and horizontal change gradients. Four statistics per map give 16 inputs. A small network with hidden widths 32 and 16 and ReLU activations predicts log-transformed detail loss. It has 1,089 parameters. We minimize mean squared error for 24 epochs with AdamW. The self-supervised target comes from the same video at 192 × 128. No generator labels, trajectories, questions or task-specific rules enter the learner.',
    'The target is a blend of 65% absolute channel-averaged difference and 35% difference in blurred Laplacian edge magnitude. For each pair we compute 16 × 16 tile means, then combine 40% of the global mean with 60% of the top three tile means. The target definition is hand chosen. It trains a visual difference estimator, with no supervision for event meaning or object identity.',
    'The raw control uses the mean thumbnail difference. Each adaptive policy divides pair costs by its own 75th percentile with a floor of 0.01 and adds 0.25 times temporal distance in units of the ideal uniform gap. A dynamic program chooses twelve ordered observations, fixing the first and last and assigning skipped candidates to their closest timestamp. All simulated frames and up to 120 evenly spaced VSTAT candidates are eligible. Uniform uses the full timeline. The vision-language models receive one 888 × 555 sheet of twelve frames with identical question wording and no family or method labels. The sheets are built from the original video to preserve aspect ratio.',
    '## Memory diagnostics',
    'For every original frame, reconstruct it with the nearest stored timestamp. Pixel error is mean absolute difference on the 0–255 scale. Detail uses the training target, so it is a check of that objective. Tail is the within-clip 95th percentile of detail loss. Gap is the longest interval between stored frames in seconds. We average these quantities equally over clips.',
    table(['Set','Policy','Clips','Pixel error','Detail','Tail','Gap, s','Raw lookup %','Learned lookup %'],[[r['group'],r['method'],r['clips'],*[f"{float(r[k]):.3f}"for k in ['mae','detail_loss','tail','gap_seconds']],*[f"{100*float(r[k]):.1f}"for k in ['pixel_recall','encoder_recall']]]for r in q]),
    'Retrieval uses 40 evenly spaced ranks from the frames excluded by every selector in the clip. Each query is an image with no timestamp. Each lookup chooses the nearest visual match from the twelve stored images. A hit is within a twelfth of the clip duration. Repeated scenes can be visually indistinguishable. Neither the lookup nor an edit was used during the QA comparison.',
    '## Physical state at the selected timestamps',
    'Exploratory analysis after freezing. Give each policy the exact object states at its chosen times, keeping simulator identity fixed. Measure mean center error using the nearest stored state and linear interpolation, plus rotation error from the nearest state. The tail column averages each clip’s 95th percentile interpolated center error. The probe includes all bodies, including stationary and off-camera bodies. It tests the best available information under these reconstruction rules. It does not measure visual tracking.',
    table(['Family','Policy','Nearest mm','Linear mm','Angle °','Tail mm'],[list(r.values())for r in rows('states_summary')]),
    '']
    stable=rows('stability')
    body+=['## Response stability and historical controls',
    'Same across all three counts identical legal letters among cases with three valid answers. Repeat changes compare the prior uniform run with the current uniform run on byte-identical sheets, using pairs where both answers parsed. The historical columns give numbers correct from the earlier General study, in order of question only, uniform 12 and uniform 36. The trials were run at different times and provider behavior can change. Historical calls are excluded from the main comparison.',
    table(['Model','Same across all three','Repeat changes','Prior blind','Prior 12','Prior 36'],[[models.get(r['model'],r['model'].capitalize()),r['same_all']+' / '+r['valid_all'],r['changed_repeat']+' / '+r['valid_repeat'],r['blind'],r['direct'],r['dense']]for r in stable]),
    '## Per-model breakdown']
    for name in tags:
        body+=['### '+models[name],table(['Family','Uniform / 4','Raw / 4','Learned / 4'],[[label(f),*[idx[name,f,a]['correct']for a in arms]]for f in families])]
    Path('Tables.md').write_text('\n\n'.join(body),encoding='utf8')
if __name__=='__main__':report()

