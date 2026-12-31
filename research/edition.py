"""Storage adapter for the portable research edition. No remote access.

The historical release manifests cover images, executables and visual boards
that stay in the private archive. For those files we compare the two recorded
hashes, never imply we have the bytes. For transformed files we check this
edition's bytes and compare its source hash with the original inventory.
"""
from collections import Counter
import csv
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import atexit

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
CHECKS = Counter()


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


@lru_cache(None)
def inventory():
    p = EV / 'studies.csv'
    proof = json.loads((EV / 'studies.verified.json').read_bytes())
    result = {r['path']: r for r in rows(p)}
    if (sha(p) != proof['index_sha256'] or len(result) != proof['members'] or
            sum(int(r['bytes']) for r in result.values()) != proof['bytes']):
        raise ValueError('Original inventory does not match the stored archive receipt')
    return result


@lru_cache(None)
def exported():
    return {r['source']: r for r in rows(EV / 'export.csv')}


@lru_cache(None)
def scratch():
    d = tempfile.TemporaryDirectory(prefix='video-recount-')
    atexit.register(d.cleanup)
    return Path(d.name)


@lru_cache(None)
def expanded(path):
    key = path.relative_to(ROOT).as_posix()
    row = exported()[key]
    src = ROOT / (key + '.gz')
    if row['copy'] != key + '.gz' or sha(src) != row['sha256']:
        raise ValueError('Compressed predictions changed in ' + key)
    target = scratch() / key
    target.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(src, 'rb') as f, target.open('xb') as out:
        shutil.copyfileobj(f, out)
    if sha(target) != inventory()[key]['sha256']:
        raise ValueError('Original prediction stream mismatch in ' + key)
    return target


@lru_cache(None)
def original_digest(path):
    key = path.relative_to(ROOT).as_posix()
    original = inventory()[key]['sha256']
    row = exported().get(key)
    if row is None:
        CHECKS['archive-only hash comparisons'] += 1
        return original
    if row['copy'] == key + '.gz':
        expanded(path)
        CHECKS['expanded streams'] += 1
    elif row['copy'] != key or sha(path) != row['sha256']:
        raise ValueError('Changed edition file ' + key)
    elif row['sha256'] != original:
        if key in ('outputs/Operators/screen.md', 'outputs/Fluency/screen.md'):
            if sha(EV/'original'/(path.parent.name+'-screen.md.txt')) != original:
                raise ValueError('Original screen record changed')
            CHECKS['original screening files'] += 1
        else:
            CHECKS['transformed files'] += 1
    else:
        CHECKS['unchanged files'] += 1
    if row['source_sha256'] != original:
        raise ValueError('Unmatched source hash for ' + key)
    return original


def compare(results):
    expected = rows(EV / 'comparisons.csv')
    measured = []
    for j, (i, panel, methods, n, counts, path) in enumerate(sorted(results, key=lambda r: r[0]), 1):
        for k, (arm, num) in enumerate(zip(methods.split(' / '), counts, strict=True), 1):
            measured.append(dict(comparison=f'C{j:03}', study=f'E{i:02}', scope=panel,
                                 order=str(k), measure=arm, count=str(num), denominator=str(n),
                                 percent=f'{100*num/n:.4f}', source=path.resolve().relative_to(ROOT).as_posix()))
    if expected != measured:
        for x, y in zip(expected, measured):
            if x != y:
                raise ValueError(f'Numerical table mismatch {x} vs {y}')
        raise ValueError('Unexpected number of rows in comparisons.csv')
    print(f'All {len(measured)} records in evidence/comparisons.csv match.')
    print('Release manifests, distinct paths by verification type:', dict(CHECKS))
    print('Withheld files were compared by recorded hashes only. No original media were inspected.')
