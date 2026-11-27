"""Run a small capture experiment on an NVIDIA CUDA machine, not the website.
Run with Python from the official St4RTrack conda environment.
"""
from pathlib import Path
import argparse, subprocess, sys, urllib.request, shutil
SOURCE="https://videos.pexels.com/video-files/30285973/12982693_3840_2160_30fps.mp4"
def run(*cmd,cwd=None): subprocess.run([str(x) for x in cmd],cwd=cwd,check=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--st4rtrack',type=Path,required=True)
    p.add_argument('--video',type=Path)
    p.add_argument('--work',type=Path,default=Path('kelp_capture_work'))
    p.add_argument('--start',type=float,default=0)
    p.add_argument('--seconds',type=float,default=4)
    p.add_argument('--fps',type=int,default=12)
    p.add_argument('--batch',type=int,default=2)
    p.add_argument('--stride',type=int,default=1)
    a=p.parse_args()
    if a.batch<2 or a.fps<1 or a.seconds<=0 or a.start<0: p.error('Invalid options')
    st=a.st4rtrack.resolve()
    if not (st/'infer.py').exists(): p.error('Not an official St4RTrack checkout')
    if not shutil.which('ffmpeg'): p.error('Install ffmpeg first')
    import torch
    if not torch.cuda.is_available(): p.error('CUDA unavailable; use the NVIDIA PC')
    work=a.work.resolve();work.mkdir(parents=True,exist_ok=True)
    video=a.video.resolve() if a.video else work/'kelp-source.mp4'
    if not video.exists():
        if a.video: p.error('Input video does not exist')
        print('Downloading source footage by Stephen Martin / Pexels')
        try:
            req=urllib.request.Request(SOURCE,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=90) as src, video.with_suffix('.part').open('wb') as out:
                shutil.copyfileobj(src,out)
            video.with_suffix('.part').replace(video)
        except Exception as e:
            raise SystemExit(f'Download failed: {e}. Download manually from https://www.pexels.com/video/vibrant-underwater-kelp-forest-exploration-30285973/ and run with --video.')
    frames=work/'input_frames';frames.mkdir(exist_ok=True)
    for f in frames.glob('*.png'): f.unlink()
    run('ffmpeg','-hide_banner','-loglevel','error','-y','-ss',a.start,'-i',video,'-t',a.seconds,'-vf',f'fps={a.fps},scale=1024:-2','-an',frames/'%05d.png')
    if len(list(frames.glob('*.png')))<2: p.error('Need at least two extracted frames')
    result=work/'reconstruction'
    if (result/'kelp').exists():
        shutil.rmtree(result/'kelp')
    run(sys.executable,st/'infer.py','--input_dir',frames,'--output_dir',result,'--seq_name','kelp','--hf_model','yupengchengg147/St4RTrack','--hf_variant','seq','--device','cuda','--image_size','512','--batch_size',a.batch,'--num_frames',len(list(frames.glob('*.png'))),cwd=st)
    output=work/'browser_sequence'
    run(sys.executable,Path(__file__).with_name('export_splats.py'),result/'kelp',output,'--fps',a.fps,'--stride',a.stride)
    print('Open https://tmoreno-01.github.io/plantsgaussian/capture/ and select:',output)
if __name__=='__main__':main()
