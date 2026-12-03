# Neatcom — Proposed Website, Marketing Review & Growth Plan

Three companion pieces on [neatcom.co.uk](https://www.neatcom.co.uk/), prepared November 2026.

### 1. Proposed website
A working rebuild addressing every finding in the review. 52 static pages, no page
builder, no framework, nothing rendered by JavaScript.

**View:** https://varaprasad1016.github.io/neatcom-market/

| | Current site | This |
|---|---|---|
| Homepage weight | 11.3 MB | 92 KB (18 KB HTML, 18 KB CSS, 5 KB JS, 51 KB poster image) |
| Files on first load | 172 | 4 |
| Pages Google can index | 126, 45 of them empty archives | 52, all substantive |
| Products with structured data | 0 of 29 | 29 of 29 |
| Sitemaps | 3, conflicting | 1 |

The preview is marked `noindex` so it cannot compete with the live site in search.

### 1b. The vehicle
**Open:** https://varaprasad1016.github.io/neatcom-market/blind-spot/

A 26 tonne rigid at a kerb, to scale, with a cyclist standing in the nearside blind
spot. Five cameras sit at real mounting points and the road each one covers is drawn
from that point; turn them on and watch the red wedge get covered. It exists because
"we fit cameras" is a claim every competitor makes, and this is the same argument
made as geometry, which none of them do.

It is a WebGL page — three.js, 1.5 MB, vendored so no third-party CDN sits in the
critical path. The homepage and the AI cameras page embed it behind a 51 KB still
with a button, so a visitor who never presses it downloads none of that. With
JavaScript off, the still stays and the link below it opens the page above.

### 2. Marketing & Website Review
What's holding the site back, measured directly from the live site — performance,
on-page SEO, content and competitive position, with a phased plan.

**Read:** https://varaprasad1016.github.io/neatcom-market/review/
**Download:** [Neatcom-Marketing-Review.pdf](Neatcom-Marketing-Review.pdf)

### 3. Growth Plan
Where the next customers come from — five routes built around tachograph compliance,
the software platform, and channel, with a priority order.

**Read:** https://varaprasad1016.github.io/neatcom-market/growth-plan.html
**Download:** [Neatcom-Growth-Plan.pdf](Neatcom-Growth-Plan.pdf)

---

## Rebuilding the site

Everything the site says lives in `_src/content.py` — products, services, FAQs and
contact details. Change a line there and rebuild. No template editing, and no
developer needed for a text change.

```
cd _src
python scene3d/vendor.py   # once: fetches the pinned three.js files
python build.py            # writes the whole site to _src/dist
```

Standard library only, nothing to install. Copy the contents of `_src/dist` to the
repository root to publish.

three.js is not in version control — it is 1.5 MB of somebody else's code, pinned to
one version and refetchable — so `vendor.py` runs once per clone. The build stops
with a message rather than publishing a 3D page whose imports 404.

The 3D scene lives in `_src/scene3d/`, documented in its own README. Camera
positions, fields of view and useful range are one array at the top of `scene.js`;
the controls, the cones and the captions are all generated from it. Its poster
images are committed, and reshot with `_src/tools/poster.js` after a change.

| Setting in `content.py` | What it does |
|---|---|
| `base` | URL prefix. `/neatcom-market` on GitHub Pages, empty on a real domain. |
| `staging` | `True` adds `noindex` and points canonicals at the preview. |
| `lead_endpoint` | Where enquiries POST as JSON. Blank means the form says so rather than pretending to send. |

## Still to do

- Point `lead_endpoint` at a CRM or form service so enquiries actually deliver.
- Replace the three case study slots with real, named customers.
- Map the current site's URLs onto these so nothing loses its search standing.
  That needs WordPress admin access.

---

All site measurements were taken from the live site in November 2026. Regulatory
details should be verified against GOV.UK, DVSA, TfL and FORS before use in
customer-facing material.

Prepared by Vara · vara1016@duck.com
