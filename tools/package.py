"""Prepare or verify the standalone Overleaf upload. Uses Python 3.10+ only."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / 'paper'
TARGET = PAPER / 'What-happened-first.zip'
TEX = {
    'main', 'style', 'front', 'research-story', 'research-decisions',
    'research-design', 'research-training', 'research-reproduction',
    'research-replies', 'reader-changes', 'study-index', 'studies',
    'research-countkey', 'counts', 'research-sources',
}
IMAGES = {f'{track}-{i:02d}' for track in ('T', 'C') for i in (0, 3, 7)}
IMAGES.update({'mosaic-0','mosaic-1','mosaic-2','mosaic-3','mosaic-opencv','race'})


def sources():
    files = {f'{n}.tex' for n in TEX} | {f'figures/{n}.png' for n in IMAGES}
    blobs = {path:(PAPER/path).read_bytes() for path in sorted(files)}
    reachable=set()
    queue=['main']
    while queue:
        leaf=queue.pop()
        if leaf in reachable:
            continue
        reachable.add(leaf)
        text=blobs[leaf+'.tex'].decode('utf8')
        queue.extend(re.findall(r'\\input\{([^{}]+)\}',text))
    if reachable != TEX:
        raise ValueError(f'Review TeX files {reachable^TEX!r}')
    return blobs


def build(check=False):
    blobs = sources()
    if not check:
        with zipfile.ZipFile(TARGET, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            for name,content in blobs.items():
                item = zipfile.ZipInfo(name, (2026, 12, 31, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                z.writestr(item, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(TARGET) as z:
        if z.namelist()!=list(blobs) or z.testzip() is not None:
            raise ValueError('Upload file list or CRC mismatch')
        for name,content in blobs.items():
            if z.read(name)!=content:
                raise ValueError('Source differs in '+name)
    print(f'OK. {TARGET.name} has {len(TEX)} TeX files and {len(IMAGES)} figures. main.tex is at the root.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true',help='Only validate the existing ZIP')
    build(ap.parse_args().check)
