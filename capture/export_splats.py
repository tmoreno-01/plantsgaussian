"""Export real St4RTrack pointmaps to time-indexed anisotropic Gaussian splats.
Private research prototype; these are reconstructed splats, not optimised 4DGS.
Requires numpy, scipy. Run from the St4RTrack environment.
"""
import argparse, json, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

def convert(src, confpath, dst, stride, percentile):
    data=np.load(src).astype(np.float32)
    if data.ndim!=3 or data.shape[-1]!=6:
        raise ValueError(f"Expected H x W x 6 pointmap, got {data.shape}")
    xyz=data[...,:3].copy()
    xyz[...,1:]*=-1  # OpenCV world -> Three.js camera world
    rgb=np.clip(data[...,3:6],0,1)
    conf=np.load(confpath).squeeze() if confpath.exists() else np.ones(xyz.shape[:2])
    if conf.shape!=xyz.shape[:2]: raise ValueError("Confidence shape mismatch")
    finite=np.isfinite(xyz).all(-1)&np.isfinite(rgb).all(-1)&np.isfinite(conf)
    if not finite.any(): raise ValueError("No finite points")
    thresh=np.percentile(conf[finite],percentile)
    mask=finite&(conf>=thresh)
    # Local surface derivatives determine orientation and footprint, instead of
    # arbitrary isotropic points. Discontinuities are rejected/clamped.
    dy,dx=np.gradient(xyz,axis=(0,1))
    nx=np.linalg.norm(dx,axis=-1);ny=np.linalg.norm(dy,axis=-1)
    valid=mask&np.isfinite(nx)&np.isfinite(ny)&(nx>1e-8)&(ny>1e-8)
    if not valid.any(): raise ValueError("No valid surface derivatives")
    local=np.sqrt(nx*ny)
    med=float(np.median(local[valid]))
    # Depth-adaptive footprint; avoid huge ellipsoids on occlusion boundaries.
    good=valid&(local<max(med*25,1e-5))
    if stride>1:
        sample=np.zeros_like(good);sample[::stride,::stride]=True;good &= sample
    x=xyz[good];c=rgb[good];u=dx[good];v=dy[good]
    u=u/np.maximum(np.linalg.norm(u,axis=-1,keepdims=True),1e-9)
    n=np.cross(u,v);nn=np.linalg.norm(n,axis=-1)
    keep=nn>1e-8
    x,c,u,v,n,nn=x[keep],c[keep],u[keep],v[keep],n[keep],nn[keep]
    if len(x)<10: raise ValueError("Too few points after filtering")
    n/=nn[:,None];v=np.cross(n,u)
    rot=Rotation.from_matrix(np.stack([u,v,n],axis=-1)).as_quat()
    sizes=np.stack([nx[good][keep],ny[good][keep]],axis=-1)*stride*.68
    sizes=np.clip(sizes,max(med*.18,1e-6),med*9)
    z=np.minimum(sizes[:,0],sizes[:,1])*.14
    sizes=np.column_stack([sizes,z]).astype('<f4')
    rgba=np.empty((len(x),4),np.uint8);rgba[:,:3]=np.round(c*255).astype(np.uint8)
    rgba[:,3]=225
    # Standard 32-byte .splat format: XYZ, scales, RGBA, quaternion WXYZ.
    dtype=np.dtype([('xyz','<f4',(3,)),('scale','<f4',(3,)),('rgba','u1',(4,)),('quat','u1',(4,))])
    out=np.empty(len(x),dtype=dtype);out['xyz']=x;out['scale']=sizes;out['rgba']=rgba
    out['quat']=np.clip(np.round(rot[:,[3,0,1,2]]*128+128),0,255).astype(np.uint8)
    out.tofile(dst)
    return len(out),float(np.median(np.abs(x[:,2])))

def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--fps',type=float,default=12);p.add_argument('--stride',type=int,default=1)
    p.add_argument('--confidence-percentile',type=float,default=12)
    a=p.parse_args()
    if a.stride<1 or a.fps<=0 or not 0<=a.confidence_percentile<100: p.error('Invalid stride, fps or confidence percentile')
    files=sorted(a.results.glob('pts3d2_p*.npy'),key=lambda x:int(re.search(r'p(\d+)\.npy$',x.name)[1]))
    if not files: p.error('No pts3d2_p*.npy files in results directory')
    a.output.mkdir(parents=True,exist_ok=True);frames=[];depths=[]
    for i,f in enumerate(files):
        idx=re.search(r'p(\d+)\.npy$',f.name)[1];name=f'frame_{i:05d}.splat'
        n,d=convert(f,a.results/f'conf2_p{idx}.npy',a.output/name,a.stride,a.confidence_percentile)
        frames.append({'file':name,'splats':n});depths.append(d);print(name,n)
    manifest={'version':1,'method':'St4RTrack reconstructed pointmaps converted to oriented Gaussians (not trained 4DGS)','fps':a.fps,'medianDepth':float(np.median(depths)),'frames':frames}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print('Exported',len(frames),'frames to',a.output)
if __name__=='__main__':main()
