from pathlib import Path
p=Path('score.py')
s=p.read_text(encoding='utf8').replace("('tracks','with_vector')","('tracks','with_vector'),('text','with_vector')").replace('p=round(p,5)','p=float("%.6g"%p)')
p.write_text(s,encoding='utf8')
p=Path('bundle.py');p.write_text(p.read_text().replace("'setup.py',","'setup.py','patch_remote.py','finish.py',"),encoding='utf8')
p=Path('README.md')
p.write_text(p.read_text(encoding='utf-8-sig').replace("python extra.py","python extra.py\npython alignment.py\npython sensitivity.py").replace("prepare.py creates the test images, binary mask copies, questions and labels.","prepare.py creates the test images, binary mask copies, questions and labels. correct.py and merge.py record and apply the geometry correction described below.").replace('## Rebuilding the inputs',"""## Marker correction and additional checks

An audit before scoring found ten center dots whose centers were outside the resized mask due to rounding at image edges. We padded the reduced mask with a one-pixel background and chose the most interior location on that grid. We reran all six prompts and all readers for each affected object. The supplied exam.zip includes the corrected cases. Use that file directly for evaluation. The corrections.json file contains before and after locations and hashes. The initial predictions and features files preserve the superseded rows. sensitivity.py compares the two passes and excludes the ten cases for a further check. The original labels, clip selection, architecture and weights stayed fixed.

The exploratory alignment.py script checks how well the displacement for a different target in the same scene would work. It rotates vectors in object ID order among retained objects and evaluates on the queried axis. It also tests pairs of different targets moving in opposite directions on the same axis. Such pairs share videos and objects. These are descriptive checks. In the raw predictions, text stores the text-only answer and the prompt fields preserve the full question.

## Rebuilding the inputs"""),encoding='utf8')
