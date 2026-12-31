"""Copy a research workspace into two private ZIP64 archives and verify each file.

No network, external tools or model calls. Only the workspace owner needs this
script. Never put the resulting private archives in a repository.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import zipfile

CHUNK = 4 * 1024 * 1024
ROOTS = ("AGENTS.md", "RESEARCH_LOG.md", "research", "outputs")
SKIP = {"billing", "publication"}
PACKED = set(".mp4 .avi .zip .npz .gz .tgz .jpg .png .jpeg .webp .pdf .7z .whl .mov .mkv .gif .pptx .tar.gz .xz .zst .bz2 .safetensors .pt .onnx".split())


def stream(reader, writer=None):
    h, size = hashlib.sha256(), 0
    while chunk := reader.read(CHUNK):
        h.update(chunk)
        if writer is not None:
            writer.write(chunk)
        size += len(chunk)
    return h.hexdigest(), size


def entries(workspace, area, links, linux_links):
    for top in ROOTS if area == "studies" else ["work"]:
        base = workspace / top
        if base.is_file():
            yield base
            continue
        assert base.is_dir(), base
        for parent, folders, files in os.walk(base, onerror=lambda e: (_ for _ in ()).throw(e)):
            parent = Path(parent)
            if parent == workspace / "work":
                folders[:] = [d for d in folders if d not in SKIP]
            for name in folders[:]:
                p = parent / name
                if p.is_symlink():
                    links.append([p.relative_to(workspace).as_posix(), "directory", os.readlink(p)])
                    folders.remove(name)
                elif hasattr(p, "is_junction") and p.is_junction():
                    raise ValueError(f"Review junction {p}")
            folders.sort()
            for name in sorted(files):
                p = parent / name
                if p.is_symlink():
                    links.append([p.relative_to(workspace).as_posix(), "file", os.readlink(p)])
                    continue
                tag = getattr(p.lstat(), 'st_reparse_tag', 0)
                if tag == 0xA000001D:
                    key = p.relative_to(workspace).as_posix()
                    if key not in linux_links:
                        raise ValueError(f"Read the Linux target with readlink and record it in {area}.linux-links.json for {key}")
                    links.append([key, "Linux file", linux_links[key]])
                    continue
                if tag:
                    raise ValueError(f"Review filesystem entry {p} ({tag})")
                yield p


def pack(src, vault, area, resume=False):
    if src == vault or vault.is_relative_to(src / "work") or vault.is_relative_to(src / "outputs"):
        raise ValueError("Choose a separate archive destination")
    vault.mkdir(parents=True, exist_ok=True)
    total, n = 0, 0
    zpath, index = vault / (area + ".zip"), vault / (area + ".csv")
    sidecar = vault / (area + ".linux-links.json")
    targets = json.loads(sidecar.read_bytes()) if sidecar.exists() else {}
    previous = {}
    if resume:
        if (vault / (area + ".verified.json")).exists() or not index.is_file() or not zpath.is_file():
            raise ValueError("Resume requires an incomplete archive and index")
        with index.open(encoding='utf8', newline='') as f, zipfile.ZipFile(zpath) as old:
            previous = {r['path']: int(r['bytes']) for r in csv.DictReader(f)}
            if list(previous) != old.namelist():
                raise ValueError("Inconsistent incomplete archive. Start a new one.")
        total, n = sum(previous.values()), len(previous)
    mode = "a" if resume else "x"
    with index.open(mode, newline="", encoding="utf8") as fd, zipfile.ZipFile(
        zpath, mode, allowZip64=True, compression=zipfile.ZIP_DEFLATED, compresslevel=2
    ) as z:
        w = csv.writer(fd, lineterminator="\n")
        if not resume:
            w.writerow(["path", "bytes", "sha256"])
        links = []
        for p in entries(src, area, links, targets):
            name = p.relative_to(src).as_posix()
            if name in previous:
                if p.stat().st_size != previous.pop(name):
                    raise ValueError("Source changed since interruption: " + name)
                continue
            info = zipfile.ZipInfo.from_file(p, name, strict_timestamps=False)
            info.compress_type = zipfile.ZIP_STORED if p.suffix.lower() in PACKED else zipfile.ZIP_DEFLATED
            if hasattr(info, "compress_level"):
                info.compress_level = 2
            with p.open("rb") as f, z.open(info, "w", force_zip64=info.file_size >= 2**31 - 1) as target:
                digest, size = stream(f, target)
            if size != info.file_size:
                raise ValueError(name)
            n += 1
            w.writerow([name, size, digest])
            total += size
            if n % 5000 == 0:
                fd.flush()
                print(area, n, total, flush=True)
    if previous:
        raise ValueError("A previously packed file is no longer present")
    if links:
        with (vault / (area + ".links.csv")).open("x", newline="", encoding="utf8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["path", "kind", "link_target"])
            w.writerows(links)
    print("Saved", area, n, total, "external link records", len(links), flush=True)


def verify(vault, area, dest=None, subset=None):
    zpath, index = vault / (area + ".zip"), vault / (area + ".csv")
    if dest and (not dest.is_dir() or any(dest.iterdir())):
        raise ValueError("Each restore requires its own empty directory")
    total, count, restored = 0, 0, 0
    with index.open(encoding="utf8", newline="") as src, zipfile.ZipFile(zpath) as z:
        rows = list(csv.DictReader(src))
        if not rows or [r["path"] for r in rows] != z.namelist() or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("Archive member list mismatch")
        for row in rows:
            name = row["path"]
            rel = PurePosixPath(name)
            if "\\" in name or ":" in name or rel.is_absolute() or ".." in rel.parts or rel.as_posix() != name:
                raise ValueError("Invalid member path")
            target = None
            if dest and (not subset or name.startswith(subset)):
                output = dest.joinpath(*rel.parts)
                if not output.resolve().is_relative_to(dest):
                    raise ValueError(name)
                output.parent.mkdir(exist_ok=True, parents=True)
                target = output.open("xb")
                restored += 1
            try:
                with z.open(name, "r") as f:
                    digest, size = stream(f, target)
                if digest != row["sha256"] or size != int(row["bytes"]):
                    raise ValueError("Integrity failure for " + name)
            finally:
                if target:
                    target.close()
            total += size
            count += 1
    with index.open("rb") as f:
        seal = stream(f)[0]
    summary = dict(archive=area, members=count, bytes=total, zip_bytes=zpath.stat().st_size, index_sha256=seal)
    links = vault / (area + ".links.csv")
    if links.is_file():
        with links.open("rb") as f:
            summary["links_sha256"] = stream(f)[0]
        with links.open(newline="", encoding="utf8") as f:
            paths = [r["path"] for r in csv.DictReader(f)]
        if len(paths) != len(set(paths)) or set(paths).intersection(r["path"] for r in rows):
            raise ValueError("Invalid link register")
        summary["links"] = len(paths)
        if dest:
            print("Link targets are recorded separately. No symlinks were created.")
    print("Verified", summary, "restored", restored, flush=True)
    if dest and not restored:
        raise ValueError("No files matched prefix")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["create", "verify", "restore"])
    ap.add_argument("vault", type=Path)
    ap.add_argument("--workspace", type=Path, default=Path.cwd())
    ap.add_argument("--area", choices=["studies", "work"], default="studies")
    ap.add_argument("--resume", action="store_true", help="Continue a cleanly closed incomplete archive")
    ap.add_argument("--to", type=Path, help="A new empty directory")
    ap.add_argument("--prefix", help="Optional member path prefix when restoring")
    a = ap.parse_args()
    if a.action == "restore":
        if not a.to:
            ap.error("restore requires --to")
        a.to.mkdir(parents=True, exist_ok=True)
    elif a.to or a.prefix:
        ap.error("Only restore takes --to or --prefix")
    if a.resume and a.action != "create":
        ap.error("Only create can resume")
    if a.action == "create":
        pack(a.workspace.resolve(), a.vault.resolve(), a.area, a.resume)
    receipt = verify(a.vault, a.area, a.to.resolve() if a.to else None, a.prefix)
    proof = a.vault / (a.area + ".verified.json")
    if a.action == "create":
        with proof.open("x", encoding="utf8") as f:
            json.dump(receipt, f, indent=2)
    elif json.loads(proof.read_text(encoding="utf8")) != receipt:
        raise ValueError("Verification receipt differs")


if __name__ == "__main__":
    main()
