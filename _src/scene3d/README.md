# The 3D vehicle

A 26 tonne rigid at a kerb, with every camera at a real mounting point and the
road each one covers drawn from it. Built because the argument the old site was
trying to make in prose — that a driver cannot see the nearside kerb — is an
argument about geometry, and geometry is better shown than described.

Served at `/blind-spot/`. The site embeds it behind a poster frame so a visitor
who never presses the button never downloads any of it.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The page: canvas, camera chips, light presets. |
| `scene.js` | The vehicle, the street and the coverage cones. The only file with anything Neatcom-specific in it. |
| `main.js` | Renderer, post-processing, quality tiers, camera flights. |
| `env.js`, `kit.js` | Sky and lighting; procedural geometry helpers. |
| `vendor/` | three.js 0.169.0 and the 16 addon files this page imports. |
| `vendor.py` | Fetches the above. Build-time only, not shipped. |

## Deep links

Every state is reachable by URL, so a page can embed exactly the frame its
argument needs, and so the checker can shoot each one.

| Parameter | Values |
| --- | --- |
| `view` | `corner`, `cyclist`, `plan`, `offside` |
| `show` | `all`, or a comma list of `front,nearside,offside,rear,driver` |
| `light` | `morning`, `golden`, `night` |
| `quality` | `high`, `balanced`, `fast` (otherwise it picks, and drops a tier if frames run long) |
| `embed` | `1` drops the heading and scrim, for the iframe on the site where the section heading already says what it is |
| `record` | `1` hides the interface and plays a scripted tour on the page clock |

## Changing it

Camera positions, fields of view and useful range live in one `CAMERAS` array
at the top of `scene.js`. The chips, the cones and the explanatory line under
them are all generated from it, so adding a camera is one entry.

Vehicle dimensions are the constants above that, in metres. They are those of a
two-axle rigid; change them and everything that hangs off them moves with them.

## Regenerating

```bash
python vendor.py                        # re-pin three.js
cd ../tools && npm install              # once, for the poster shooter
node poster.js http://127.0.0.1:8000/scene3d/ ../assets
```

The posters are committed. The site build does not start a browser.

## Provenance

Built on the `threejs-scene` starter from
[open-3d-skills](https://github.com/Moh4696/open-3d-skills) (MIT, © 2026
exploraX); `env.js` and `kit.js` are that starter's files, lightly used.
three.js is MIT, © 2010 three.js authors.
