# Understory — LifeAfterLogic

Experimental browser-native botanical Gaussian splat diorama. Open `index.html` through an HTTP server or GitHub Pages (main branch, /root). Requires WebGL2, internet access to pinned Three.js and Spark modules, and optionally GitHub's raw/media CDN for the scan. No backend, build step, paid API or GPU server.

The base habitat uses actual anisotropic 3D Gaussians via Spark, generated from seeded terrain and botanical functions: moss, grass, ferns, broadleaf plants, flowers, rocks and fallen wood. A conventional terrain mesh provides an opaque underlayer. The optional real houseplant scan is foliage-filtered, decimated, rotated, scaled and scattered in the same scene. If the external download fails, the procedural habitat remains usable and the status reports the failure. The moss and grass are procedural, not photographic scans.

Controls: drag to orbit, wheel/pinch to zoom, right drag/two-finger drag to pan; orbit toggle, reset, new seeded habitat, detail presets. Mobile uses lower density. No automatic regeneration during orbit.

## Asset attribution

- Houseplant, real Gaussian capture by Marcel Padilla, CC BY 4.0: https://github.com/marcelpadilla/splats/tree/main/data/plant — cropped to green foliage, subsampled and transformed for this experiment. License: https://creativecommons.org/licenses/by/4.0/.
- Spark 2.4.0: https://sparkjs.dev/; Three.js 0.180.0: https://threejs.org/.
- Visual inspiration: Niccolò Fanton's Moss Diorama, https://moss.niccolofanton.dev/. No original demo code or scan assets reused.

## Publish

Repository Settings > Pages > Build and deployment > Deploy from a branch > main > / (root) > Save. Expected site: https://tmoreno-01.github.io/plantsgaussian/.
