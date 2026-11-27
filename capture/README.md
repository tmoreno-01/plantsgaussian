# Undercurrent — capture experiment

This is a private research prototype, separate from the existing procedural V16 website.
It reconstructs a short clip of actual kelp footage using St4RTrack, then exports
time-indexed anisotropic Gaussian splats. It is **not** a trained/deformation-field
4DGS model, and does not hallucinate unseen parts of a forest. Novel viewpoints
will be restricted and may have holes or flicker. Do not publish commercial work
derived from St4RTrack without appropriate permission: the upstream code and
weights are licensed for non-commercial scientific research.

## First test on the NVIDIA PC (Linux / WSL2)

Install Git, conda, FFmpeg and a working CUDA-compatible NVIDIA driver. Follow
the upstream St4RTrack installation instructions at
https://github.com/HavenFeng/St4RTrack#installation .

From a WSL2/Linux terminal, for example:

```bash
git clone https://github.com/HavenFeng/St4RTrack.git
cd St4RTrack
conda env create -f environment.yml
conda activate st4rtrack
python -m pip install scipy
cd ..
git clone https://github.com/tmoreno-01/plantsgaussian.git
python plantsgaussian/capture/run_capture.py --st4rtrack St4RTrack
```

The runner downloads a real sunlit kelp forest clip by Stephen Martin (Pexels),
extracts four seconds at 12 fps, calls the official inference command at a
conservative batch size of 2, and converts the predicted world-space pointmaps
into oriented Gaussians using local surface derivatives. The source download
may be large; if automatic download fails, download the clip manually from
https://www.pexels.com/video/vibrant-underwater-kelp-forest-exploration-30285973/
and supply `--video /path/to/clip.mp4`. You can also supply footage you own.
Use `--start 8 --seconds 4` to test a different section.

The 24 GB RTX 3090 is a reasonable machine to attempt this small experiment
on, not a verified performance guarantee. Upstream inference has not been run
here. If memory runs out, reduce the number of frames/clip length; if necessary
try the upstream 224px inference mode by changing the image_size argument
in the runner (lower detail). Upstream requires batch size greater than one.

## Play the result

Open https://tmoreno-01.github.io/plantsgaussian/capture/ and choose the
`kelp_capture_work/browser_sequence` folder. The files stay on your device.
Drag for limited novel-view exploration, play/pause, scrub frames, or reset.
Playback rate depends on decoding speed; it is not guaranteed to reach 12 fps.
This player uses real Gaussian rendering through Spark.

## What this does not do

It does not produce a trained 4D Gaussian scene, a physically accurate simulation
of water, or an unlimited fly-through. The pointmap estimator is not validated
on underwater kelp, where thin moving leaves, repeated texture and backscatter
can break geometry estimation. Inspect the output before choosing a more complex
reconstruction route. For a production version, seek a commercially permitted
dynamic Gaussian model or capture a synchronised multi-view sequence, then
train and compress the resulting scene.

## Sources

- Footage: Stephen Martin, Pexels — source above, https://www.pexels.com/license/
- St4RTrack: https://github.com/HavenFeng/St4RTrack
- Spark: https://sparkjs.dev/docs/
- Underwater-specific research to follow: https://nemosplat.hkustvgd.com/
