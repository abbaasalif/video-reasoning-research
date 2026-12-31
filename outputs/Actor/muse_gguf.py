import os
mrepo='meta-models/Muse-Glimmer-1.5-30B-GGUF'
mrev='916bf4e6737f6e99751310a7d4c569f21da516aa'
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS='1',HF_HUB_DOWNLOAD_TIMEOUT='150',HF_XET_HIGH_PERFORMANCE='1')
    from huggingface_hub import snapshot_download
    for k in range(4):
        try:
            snapshot_download(mrepo,revision=mrev,local_dir='mg',allow_patterns=['Muse-*.gguf','mmproj*.gguf'],max_workers=2)
            break
        except Exception as e:
            print(type(e).__name__,flush=True)
            import huggingface_hub.constants as hfc
            hfc.HF_HUB_DISABLE_XET=True
    else:raise RuntimeError('Download failed')
    print('Prepared Muse GGUF')
