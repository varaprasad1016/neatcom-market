// Renderer, camera, post-processing, quality tiers, camera flights and the frame loop.
//   ?light=morning|golden|night   ?view=front|corner|aerial   ?quality=high|balanced|fast
//   ?record=1   hides the UI and plays a scripted tour on the page clock (see frame-capture)
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { createEnvironment, U } from './env.js';
import { buildScene } from './scene.js';

const params = new URLSearchParams(location.search);
const RECORD = params.has('record');
// ?embed=1 — inside the site's own iframe, where the heading above the box
// already says what this is and the back link leads nowhere useful.
const EMBED = params.get('embed') === '1';
if (EMBED) for (const el of document.querySelectorAll('.title, .scrim')) el.remove();
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Named vantages: camera position + look-at target. Every still and every flight uses these.
// Chosen around a 10 m rigid: the nearside is -X, the front of the cab is +Z.
export const VANTAGE = {
  corner: { pos: [-12.5, 5.4, 13.5], tgt: [-0.6, 1.9, 1.2] },  // nearside three-quarter: the sales view
  cyclist: { pos: [-5.6, 1.5, 6.2], tgt: [0.2, 2.6, 3.4] },    // saddle height at the kerb, looking up at the cab
  // Far enough back to hold the whole coverage footprint: the cones reach
  // 9 to 11 m from a 10 m vehicle, so a 20 m vantage cropped most of them.
  plan:   { pos: [-13, 23, 19], tgt: [0.5, 0.3, -1.5] },
  offside: { pos: [14, 4.6, -9], tgt: [0.4, 1.9, -1.5] },      // the driver's side and the rear
};

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: RECORD, stencil: false });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
let pixelRatio = Math.min(devicePixelRatio, 2);
renderer.setPixelRatio(pixelRatio);
renderer.setSize(innerWidth, innerHeight, false);

const scene = new THREE.Scene();
// a longer lens (fov 38) keeps verticals calm; wide angles make architecture look like a toy
const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.3, 6000);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.07;
// A vehicle, not a landscape: keep the camera above the road and within sight of it.
// 90, not 48: on a phone `seat` pushes the wide plan vantage out to ~63 m,
// and a tighter clamp would quietly drag the camera back in on first update.
controls.maxPolarAngle = 1.52; controls.minDistance = 4.5; controls.maxDistance = 90;
camera.fov = fitFov(camera.aspect); camera.updateProjectionMatrix();

/**
 * A vantage, pushed back on a portrait screen.
 *
 * fitFov widens the vertical field of view on tall screens but stops at 75°,
 * past which a perspective camera distorts. A phone is well past that, so the
 * remaining difference has to come out of distance instead: at 390x844 the
 * close vantages were showing a cab door and nothing else.
 */
function seat(v) {
  const tgt = new THREE.Vector3(...v.tgt);
  const pos = new THREE.Vector3(...v.pos);
  const push = Math.min(Math.max(((16 / 9) / Math.max(camera.aspect, 0.3)) * 0.55, 1), 1.9);
  return { pos: tgt.clone().addScaledVector(pos.clone().sub(tgt), push), tgt };
}

const start = seat(VANTAGE[params.get('view')] || VANTAGE.corner);
camera.position.copy(start.pos); controls.target.copy(start.tgt); controls.update();

// scale drives the shadow frustum, fog density and the sun's distance together.
// 20 sized the shadows beautifully and fogged the wide coverage view to milk,
// because fog density scales as 120/scale and the plan vantage sits 35 m out.
// 40 keeps shadows tight on a 10 m vehicle and the far cone edges legible.
const env = createEnvironment(renderer, scene, { preset: params.get('light') || 'morning', scale: 40 });
const world = buildScene();
scene.add(world.group);
scene.traverse((o) => { if (o.isPoints || o.renderOrder < 0) o.userData.noAO = true; });

// ---- post: MSAA half-float target -> ambient occlusion -> bloom -> tone map + sRGB
// GTAO darkens everything it sees; sky layers and particles must not get contact shadows
class SelectiveGTAO extends GTAOPass {
  overrideVisibility() {
    super.overrideVisibility();
    this.scene.traverse((o) => { if (o.userData.noAO) o.visible = false; });
  }
}
const size = renderer.getDrawingBufferSize(new THREE.Vector2());
const target = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, target);
composer.addPass(new RenderPass(scene, camera));
const gtao = new SelectiveGTAO(scene, camera, size.x, size.y);
gtao.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.5, thickness: 1.2, scale: 1.0, samples: 16 });
gtao.updatePdMaterial({ radius: 6, rings: 2, samples: 16 });
gtao.blendIntensity = 0.8;
composer.addPass(gtao);
const bloom = new UnrealBloomPass(new THREE.Vector2(size.x, size.y), 0.15, 0.5, 0.9);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// keep the horizontal field of view on tall screens, so a phone sees the same width of the
// scene as a laptop instead of a crop of its middle
function fitFov(aspect, base = 38, baseAspect = 16 / 9) {
  if (aspect >= baseAspect) return base;
  const h = Math.tan(THREE.MathUtils.degToRad(base) / 2) * baseAspect;
  return Math.min(THREE.MathUtils.radToDeg(2 * Math.atan(h / aspect)), 75);
}
function resize() {
  camera.aspect = innerWidth / innerHeight; camera.fov = fitFov(camera.aspect); camera.updateProjectionMatrix();
  renderer.setPixelRatio(pixelRatio); renderer.setSize(innerWidth, innerHeight, false);
  composer.setPixelRatio(pixelRatio); composer.setSize(innerWidth, innerHeight);
}
addEventListener('resize', resize);

// ---- quality tiers; drops one tier by itself if frames run long (never during a recording)
const TIERS = ['high', 'balanced', 'fast'];
let quality = TIERS.includes(params.get('quality')) ? params.get('quality') : 'high';
function setQuality(q) {
  quality = q;
  pixelRatio = q === 'high' ? Math.min(devicePixelRatio, 2) : q === 'balanced' ? Math.min(devicePixelRatio, 1.5) : 1;
  gtao.enabled = q === 'high';
  const ms = q === 'fast' ? 2048 : 4096;
  if (env.sun.shadow.mapSize.x !== ms) { env.sun.shadow.mapSize.set(ms, ms); env.sun.shadow.map?.dispose(); env.sun.shadow.map = null; }
  resize();
}
setQuality(quality);
const perf = { sum: 0, n: 0, since: 0 };
function watchFrameTime(dt, now) {
  if (RECORD || params.has('quality') || dt > 0.25) return;   // ignore tab switches
  perf.sum += dt; perf.n++;
  if (now - perf.since > 3 && perf.n > 60) {
    if (perf.sum / perf.n > 1 / 40 && quality !== 'fast') setQuality(TIERS[TIERS.indexOf(quality) + 1]);
    perf.sum = 0; perf.n = 0; perf.since = now;
  }
}

// ---- time on the page clock (setTimeout keeps real time and breaks frame-exact recording)
const pending = [];
const later = (secs, fn) => pending.push({ at: performance.now() / 1000 + secs, fn });
function runPending(now) { for (let i = pending.length - 1; i >= 0; i--) if (now >= pending[i].at) pending.splice(i, 1)[0].fn(); }

// ---- camera flights: rise over the midpoint, ease in and out, look at a moving target
let flight = null;
function flyTo(name, secs = 2.8) {
  const v = seat(VANTAGE[name]);
  const p0 = camera.position.clone(), t0 = controls.target.clone();
  const p1 = v.pos, t1 = v.tgt;
  const mid = p0.clone().lerp(p1, 0.5);
  mid.y = Math.max(mid.y, Math.max(p0.y, p1.y) + Math.min(p0.distanceTo(p1) * 0.22, 40) * 0.6);
  flight = { p0, t0, p1, t1, mid, start: performance.now() / 1000, secs: REDUCED ? 0.001 : secs };
  controls.enabled = false;
}
function stepFlight(now) {
  if (!flight) return;
  const k = Math.min((now - flight.start) / flight.secs, 1), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const a = flight.p0.clone().lerp(flight.mid, e), b = flight.mid.clone().lerp(flight.p1, e);
  camera.position.copy(a.lerp(b, e));
  controls.target.copy(flight.t0).lerp(flight.t1, e);
  camera.lookAt(controls.target);
  if (k >= 1) { flight = null; controls.enabled = !RECORD; controls.update(); }
}

// ---- UI
const buttons = [...document.querySelectorAll('[data-light]')];
const pressLight = (name) => buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.light === name)));
buttons.forEach((b) => b.addEventListener('click', () => { env.set(b.dataset.light); pressLight(b.dataset.light); }));
pressLight(env.current);
addEventListener('keydown', (e) => {
  const i = ['1', '2', '3', '4'].indexOf(e.key);
  if (i >= 0) flyTo(Object.keys(VANTAGE)[i]);
});

// ---- the point of the page: pick a camera, see what it covers.
// One chip per camera, built from the scene's own list so the two cannot drift
// apart, plus the blind spot on its own because that is the thing being sold
// against rather than a product.
const chips = document.getElementById('cams');
const readout = document.getElementById('note');
const VIEW_FOR = { nearside: 'corner', front: 'corner', driver: 'cyclist', rear: 'offside', offside: 'offside' };

// ?show=all or ?show=nearside,front — a deep link into any state, which is
// what lets the site embed one still of exactly the thing a page is arguing
// about, and what lets site-check shoot every state.
const asked = (params.get('show') || '').trim();
let shown = asked === 'all' ? world.cameras.map((c) => c.id)
  : asked ? asked.split(',').map((s) => s.trim()).filter((s) => world.cameras.some((c) => c.id === s))
  : [];

function render() {
  world.show(shown);
  world.showBlindSpot(shown.includes('nearside') || shown.length === 0);
  for (const b of chips.querySelectorAll('[data-cam]')) {
    b.setAttribute('aria-pressed', String(shown.includes(b.dataset.cam)));
  }
  if (!shown.length) {
    readout.textContent = 'Nothing selected. The red wedge is what the driver cannot see from the seat.';
  } else if (shown.length === 1) {
    readout.textContent = world.cameras.find((c) => c.id === shown[0]).note;
  } else {
    readout.textContent = `${shown.length} cameras shown. Overlap is the point: a gap between two cones is a gap in the evidence.`;
  }
}

if (chips) {
  for (const cam of world.cameras) {
    const b = document.createElement('button');
    b.type = 'button';
    b.dataset.cam = cam.id;
    b.style.setProperty('--chip', cam.colour);
    b.innerHTML = `<i aria-hidden="true"></i>${cam.label}`;
    b.addEventListener('click', () => {
      shown = shown.includes(cam.id) ? shown.filter((id) => id !== cam.id) : [...shown, cam.id];
      render();
      if (shown.includes(cam.id) && VIEW_FOR[cam.id]) flyTo(VIEW_FOR[cam.id], 1.8);
    });
    chips.append(b);
  }
  document.getElementById('all')?.addEventListener('click', () => {
    shown = shown.length === world.cameras.length ? [] : world.cameras.map((c) => c.id);
    render();
    flyTo('plan', 2.2);
  });
  render();
}

// ---- recording: a scripted tour driven by the page clock
if (RECORD) {
  controls.enabled = false;
  for (const el of document.querySelectorAll('.bar, .title, .panel')) el.style.display = 'none';
  // The argument in order: the gap, who stands in it, the camera that closes
  // it, then the whole specification from above.
  const TOUR = [
    [0.5, 'corner'],
    [4, () => { shown = []; render(); }],
    [6, 'cyclist'],
    [10, () => { shown = ['nearside']; render(); }],
    [14, () => { shown = world.cameras.map((c) => c.id); render(); }],
    [15, 'plan'],
    [20, () => env.set('night', 3)],
  ];
  let next = 0;
  window.__recordFrame = (t) => {
    while (next < TOUR.length && t >= TOUR[next][0]) {
      const step = TOUR[next++][1];
      typeof step === 'function' ? step() : flyTo(step, 3.6);
    }
  };
}
window.__app = { scene, camera, controls, renderer, env, flyTo, later, setQuality, VANTAGE, U };

let frames = 0, last = performance.now() / 1000;
function frame() {
  const now = performance.now() / 1000;
  const dt = now - last; last = now;
  U.uTime.value = now;
  runPending(now);
  stepFlight(now);
  if (!flight && controls.enabled) controls.update();
  env.update(camera, controls.target);
  world.update(now);
  const night = U.uNight.value;
  bloom.strength = 0.12 + 0.5 * night;
  bloom.threshold = 0.9 - 0.15 * night;
  composer.render();
  watchFrameTime(dt, now);
  if (++frames === 3) { document.getElementById('loader').classList.add('done'); window.__ready = true; }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
