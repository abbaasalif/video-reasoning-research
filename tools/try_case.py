"""Try a comparison on saved action intervals. No models or third party packages."""
from argparse import ArgumentParser
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('start', 'end', 'length', 'count')
REQUESTS = {
    ('start', 'min'): 'Which action started earlier?',
    ('start', 'max'): 'Which action started later?',
    ('end', 'min'): 'Which action finished earlier?',
    ('end', 'max'): 'Which action finished later?',
    ('length', 'min'): 'Which action was active for fewer frames?',
    ('length', 'max'): 'Which action was active for more frames?',
    ('count', 'min'): 'Which action occurred fewer times?',
    ('count', 'max'): 'Which action occurred more times?',
}


def measures(event, n, reverse=False):
    """Frame numbering starts at zero. Each marked end frame counts."""
    spans = event['spans']
    if reverse:
        spans = [[n - 1 - b, n - 1 - a] for a, b in reversed(spans)]
    if not spans or not all(0 <= a <= b < n for a, b in spans):
        raise ValueError('Invalid event spans')
    return dict(start=spans[0][0], end=spans[-1][1],
                length=sum(b - a + 1 for a, b in spans), count=len(spans))


def answer(table, pair, field, op):
    a, b = pair
    x, y = table[a][field], table[b][field]
    if x == y:
        return 'tie'
    return a if (x < y) == (op == 'min') else b


def load_item(name):
    study = {'O': 'Operators', 'F': 'Fluency', 'D': 'Fluency', 'R': 'Relations'}.get(name[0:1])
    if not study:
        raise ValueError('Choose O001..O256, F001..F160, D001..D016 or R001..R144')
    path = ROOT / 'outputs' / study / 'inputs.json'
    matches = [r for r in json.loads(path.read_bytes()) if r['id'] == name]
    if len(matches) != 1:
        raise ValueError('Unknown example ' + name)
    return matches[0]


def example(name, reverse=False):
    r = load_item(name)
    table = {e['id']: measures(e, r['frames'], reverse) for e in r['events']}
    pair = [r['events'][k]['id'] if isinstance(k, int) else k for k in r['pair']]
    assert len(set(pair)) == 2
    print(name, 'in reverse' if reverse else 'forward', '| Compare', 'and'.join(' '+s+' ' for s in pair).strip())
    print('Numbers count frames, except for count, which counts intervals.')
    for e in r['events']:
        k = e['id']
        print(f"\n{k}  {e['title']} | intervals in original order {e['spans']}")
        print('   ' + '   '.join(f'{q} {v}' for q, v in table[k].items()))
    print()
    for (field, op), question in REQUESTS.items():
        if field == 'end' and name.startswith('R'):
            continue
        print(f'{question:<49} {op:3} {field:6} -> {answer(table, pair, field, op)}')
    if name == 'F007' and not reverse:
        print('\nOn the short later-start question the recorded Qwen prefix reply selected')
        print('the smaller count. Both rules return V here. Try F001 next.')
    if name == 'F001' and not reverse:
        print('\nHere the smaller count gives T and the later start gives J.')
        print('On the short later-start question the Qwen prefix reply used the longer duration.')
    print('\nThese are calculations on recorded intervals, not new model predictions.')
    return table, pair


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('case', nargs='?', default='F007')
    parser.add_argument('--reverse', action='store_true')
    args = parser.parse_args()
    try:
        example(args.case.upper(), args.reverse)
    except ValueError as exc:
        parser.error(str(exc))
