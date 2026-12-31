"""Stage pinned official llama.cpp binaries and Qwen4 GGUF on a CUDA Linux runtime."""
from trial import *
import tarfile,subprocess,requests
repo='ggml-org/Qwen4-35B-A3B-GGUF'
rev='3491e7cd686ae33d406931faf76db98fc6cb9c06'
release='b13681'
def env():
    root=Path('llama')
    exe=next(root.rglob('llama-server'))
    folders=sorted({str(f.parent.resolve()) for f in root.rglob('*.so*')})
    return str(exe.resolve()),dict(os.environ,LD_LIBRARY_PATH=':'.join(folders+[os.environ.get('LD_LIBRARY_PATH','')]))
def setup():
    os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DOWNLOAD_TIMEOUT='150',HF_XET_HIGH_PERFORMANCE='1')
    from huggingface_hub import snapshot_download
    for prefix,checksum in [('', '1ba2852245ae961174b8ba04551446062ed22659da6a158b509431746ff86c0c'),('cudart-', '2a06ccf7f64d8fd337fe950ca08296bf93de1cea2d5a4e15f3026a88dc94544a')]:
        name=prefix+'llama-'+release+'-bin-ubuntu-cuda-12.8-x64.tar.gz'
        file=Path(name)
        if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest()!=checksum:
            r=requests.get('https://github.com/ggml-org/llama.cpp/releases/download/'+release+'/'+name,stream=True,timeout=110)
            assert r.ok,r.status_code
            with file.open('wb') as f:
                for a in r.iter_content(1048576):f.write(a)
        assert hashlib.sha256(file.read_bytes()).hexdigest()==checksum
        with tarfile.open(file) as t:t.extractall('llama',filter='data')
        print(name,'verified',flush=True)
    exe,variables=env()
    subprocess.run([exe,'--version'],env=variables,check=True)
    for k in range(3):
        try:
            snapshot_download(repo,revision=rev,local_dir='gguf',allow_patterns=['*Q4_K_M*.gguf','mmproj*Q8_0.gguf'],max_workers=4)
            break
        except Exception as e:
            print(type(e).__name__,flush=True)
            import huggingface_hub.constants as hfc
            hfc.HF_HUB_DISABLE_XET=True
    print([(x.name,x.stat().st_size) for x in Path('gguf').glob('*.gguf')],flush=True)
    assert len(list(Path('gguf').glob('*.gguf')))==4
    print('Prepared GGUF',flush=True)
if __name__=='__main__':setup()


