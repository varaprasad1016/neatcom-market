/* A 26 tonne rigid, and what the cameras on it can see.
 *
 * The argument the website could not make in words: a driver sitting high in
 * a cab cannot see the nearside kerb, which is where cyclists are killed on
 * left turns. Every camera here sits at a real mounting point and every cone
 * is drawn from that point, so the red wedge beside the cab is the actual gap
 * the kit exists to close.
 *
 * Dimensions are those of a two-axle rigid, in metres. Nothing is downloaded:
 * geometry is built from primitives and sweeps, textures from a 2D canvas.
 */
import * as THREE from 'three';
import { canvasTex, lathe, rng, sweep } from './kit.js';
import { U } from './env.js';

// --- real dimensions, metres -------------------------------------------
const LEN = 10.0;          // overall length
const W = 2.55;            // overall width, the UK legal maximum
const BODY_H = 2.9;        // box body height above the chassis
const CHASSIS_Y = 1.05;    // top of the chassis rail above the road
const CAB_LEN = 2.3;
const CAB_H = 2.55;        // cab roof above the chassis
const WHEELBASE = 6.2;
const WHEEL_R = 0.52;
const WHEEL_W = 0.3;
const AXLE_FRONT = LEN / 2 - 1.5;
const AXLE_REAR = AXLE_FRONT - WHEELBASE;
const KERB_X = -W / 2 - 3.4;   // nearside kerb line

/* Camera mounting points and what each one covers.
 * x is across the vehicle (negative = nearside, the kerb side), y is height
 * above the road, z is along it with the front of the cab at +z.
 * `reach` is the distance at which a person is still identifiable, not the
 * distance at which the lens still sees light — that distinction is the
 * difference between a specified install and four cameras bolted on. */
export const CAMERAS = [
  {
    id: 'front', label: 'Front', colour: '#ffb020',
    pos: [0, CHASSIS_Y + CAB_H + 0.08, LEN / 2 - 0.1],
    dir: [0, -0.26, 1], fov: 96, reach: 11,
    note: 'The blind spot straight ahead of a high cab, where a pedestrian steps off the kerb.',
  },
  {
    id: 'nearside', label: 'Nearside', colour: '#2fbf71',
    pos: [-W / 2 - 0.04, CHASSIS_Y + 1.75, LEN / 2 - 2.6],
    dir: [-1, -0.42, 0.14], fov: 110, reach: 9,
    note: 'The left-turn blind spot: the one that kills cyclists, and the one DVS is written about.',
  },
  {
    id: 'offside', label: 'Offside', colour: '#2f9fbf',
    pos: [W / 2 + 0.04, CHASSIS_Y + 1.75, LEN / 2 - 2.6],
    dir: [1, -0.42, 0.14], fov: 110, reach: 9,
    note: 'The driver\'s side, for lane changes and for overtaking a cyclist on a narrow road.',
  },
  {
    // Violet, not a second orange: front and rear cones meet in the plan view
    // and two ambers there are indistinguishable.
    id: 'rear', label: 'Rear', colour: '#9b6cf0',
    pos: [0, CHASSIS_Y + BODY_H - 0.35, -LEN / 2 + 0.05],
    dir: [0, -0.34, -1], fov: 104, reach: 10,
    note: 'Reversing, and the yard shunt at walking pace that still costs a day off the road.',
  },
  {
    id: 'driver', label: 'Driver (DMS)', colour: '#4aa3ff', cabin: true,
    // Low enough and short enough to stay inside the cab: mounted at the top
    // of the screen it poked through the roof and read as a rendering fault.
    pos: [0.34, CHASSIS_Y + 1.62, LEN / 2 - 1.1],
    dir: [-0.16, -0.16, -1], fov: 56, reach: 1.25,
    note: 'Faces the driver, not the road: phone to the ear, eyes closing, belt unworn, cab unattended.',
  },
];

const rand = rng(7);

// --- materials ---------------------------------------------------------
const tarmac = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#3a3d41'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {
    const v = 40 + rand() * 46;
    g.fillStyle = `rgba(${v},${v + 2},${v + 5},${0.25 + rand() * 0.4})`;
    g.fillRect(rand() * w, rand() * h, 1 + rand() * 2, 1 + rand() * 2);
  }
}, { repeat: [12, 12] });

// A 10 m flat side reads as one dead rectangle under a low sun, so the panel
// carries a faint brushed grain and a seam at every panel width.
const panel = canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = '#eef1f4'; g.fillRect(0, 0, w, h);
  // Near-horizontal, and faint: steeper or darker and it reads as scratches
  // down the side of a brand new box body.
  for (let i = 0; i < 150; i++) {
    const y = rand() * h;
    g.strokeStyle = `rgba(0,0,0,${0.006 + rand() * 0.008})`;
    g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + (rand() - 0.5) * 6); g.stroke();
  }
  g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 2;
  g.beginPath(); g.moveTo(w - 1, 0); g.lineTo(w - 1, h); g.stroke();
}, { repeat: [4, 1] });

const M = {
  road: new THREE.MeshStandardMaterial({ map: tarmac, roughness: 0.97 }),
  pave: new THREE.MeshStandardMaterial({ color: '#8d9299', roughness: 0.95 }),
  kerb: new THREE.MeshStandardMaterial({ color: '#9aa1a8', roughness: 0.9 }),
  body: new THREE.MeshStandardMaterial({ map: panel, roughness: 0.42, metalness: 0.06 }),
  cab: new THREE.MeshStandardMaterial({ color: '#1d6ea8', roughness: 0.32, metalness: 0.24 }),
  chassis: new THREE.MeshStandardMaterial({ color: '#23272c', roughness: 0.7, metalness: 0.35 }),
  glass: new THREE.MeshPhysicalMaterial({
    color: '#0e1419', roughness: 0.08, metalness: 0, transmission: 0.6,
    thickness: 0.05, transparent: true, opacity: 0.86,
  }),
  rubber: new THREE.MeshStandardMaterial({ color: '#15181b', roughness: 0.95 }),
  rim: new THREE.MeshStandardMaterial({ color: '#b9c0c7', roughness: 0.3, metalness: 0.85 }),
  trim: new THREE.MeshStandardMaterial({ color: '#2b3137', roughness: 0.55, metalness: 0.4 }),
  // An open half shell shows its inside from a low angle, so the mudguard
  // cannot be back-face culled the way every closed box here is.
  guard: new THREE.MeshStandardMaterial({ color: '#2b3137', roughness: 0.6, metalness: 0.3, side: THREE.DoubleSide }),
  lamp: new THREE.MeshStandardMaterial({ color: '#ffe9c4', emissive: '#ffb648', emissiveIntensity: 0 }),
  camBody: new THREE.MeshStandardMaterial({ color: '#15191d', roughness: 0.45, metalness: 0.5 }),
  lens: new THREE.MeshStandardMaterial({ color: '#070a0d', roughness: 0.12, metalness: 0.9 }),
};

// --- parts -------------------------------------------------------------
function box(w, h, d, mat, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

/** One wheel: tyre, dished rim, hub.
 *
 * `side` is -1 for the nearside and +1 for the offside. The rim is only
 * modelled on the face you can see, so it has to be mirrored: built once and
 * added to both sides, every offside wheel shows its back.
 */
function wheel(side) {
  const g = new THREE.Group();
  const tyre = new THREE.Mesh(new THREE.CylinderGeometry(WHEEL_R, WHEEL_R, WHEEL_W, 28), M.rubber);
  tyre.rotation.z = Math.PI / 2;
  tyre.castShadow = true; tyre.receiveShadow = true;
  g.add(tyre);

  // Profile measured outward from the wheel centre plane, so the same points
  // serve both sides once the lathe is turned to face out. It has to clear
  // the tyre's end cap: at WHEEL_W/2 the cap hid the rim completely, which is
  // why the first render had four plain black discs.
  const f = WHEEL_W / 2 + 0.006;
  const rim = new THREE.Mesh(lathe([
    [WHEEL_R * 0.92, f - 0.02],   // the tyre wall the rim sits inside
    [WHEEL_R * 0.66, f],
    [WHEEL_R * 0.3, f - 0.05],    // dish
    [WHEEL_R * 0.16, f - 0.04],
    [0, f - 0.04],
  ], 24), M.rim);
  rim.rotation.z = side > 0 ? -Math.PI / 2 : Math.PI / 2;
  g.add(rim);

  const hub = new THREE.Mesh(new THREE.CylinderGeometry(WHEEL_R * 0.17, WHEEL_R * 0.17, 0.09, 14), M.trim);
  hub.rotation.z = Math.PI / 2;
  hub.position.x = side * (WHEEL_W / 2 + 0.03);
  g.add(hub);
  return g;
}

/** The camera itself: a small body on a bracket, with a lens you can see. */
function cameraUnit(spec) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.14), M.camBody);
  body.castShadow = true;
  g.add(body);
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.044, 0.05, 16), M.lens);
  lens.rotation.x = Math.PI / 2;
  lens.position.z = 0.09;
  g.add(lens);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.11, 0.03), M.trim);
  arm.position.y = 0.09;
  g.add(arm);
  g.position.set(...spec.pos);
  g.lookAt(new THREE.Vector3(...spec.pos).add(new THREE.Vector3(...spec.dir)));
  return g;
}

/**
 * What one camera covers, drawn flat on the road as a wedge.
 *
 * Deliberately not a solid cone: a filled volume hides the vehicle behind it
 * and reads as a special effect. A thin translucent wedge with a bright rim
 * reads as a coverage plan, which is what a transport manager is being asked
 * to judge. ShapeGeometry is built in XY, so +Y rotates onto world +Z.
 */
function coverage(spec) {
  const half = THREE.MathUtils.degToRad(spec.fov) / 2;
  const r = spec.reach;
  const steps = 28;
  const group = new THREE.Group();

  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  for (let i = 0; i <= steps; i++) {
    const a = -half + (2 * half * i) / steps;
    shape.lineTo(Math.sin(a) * r, Math.cos(a) * r);
  }
  shape.lineTo(0, 0);
  // Normal blending, not additive: added to dark tarmac every colour came out
  // the same muddy grey-blue, which defeats colour-coding the cameras.
  const fan = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshBasicMaterial({
    color: spec.colour, transparent: true, opacity: 0.3, side: THREE.DoubleSide,
    depthWrite: false,
  }));
  fan.rotation.x = Math.PI / 2;        // lay it on the road: shape +Y -> world +Z
  group.add(fan);

  // A bright edge, so where the coverage actually stops is legible on tarmac.
  const pts = [new THREE.Vector3()];
  for (let i = 0; i <= steps; i++) {
    const a = -half + (2 * half * i) / steps;
    pts.push(new THREE.Vector3(Math.sin(a) * r, 0, Math.cos(a) * r));
  }
  pts.push(new THREE.Vector3());
  group.add(new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(pts),
    new THREE.LineBasicMaterial({ color: spec.colour, transparent: true, opacity: 0.55 }),
  ));

  group.position.set(spec.pos[0], 0.04, spec.pos[2]);
  const d = new THREE.Vector3(spec.dir[0], 0, spec.dir[2]);
  if (d.lengthSq() > 1e-6) group.rotation.y = Math.atan2(d.x, d.z);
  group.traverse((o) => { o.userData.noAO = true; });
  return group;
}

/** The cabin camera has no footprint on the road: it covers the seat. */
function cabinCoverage(spec) {
  const g = new THREE.Group();
  const half = THREE.MathUtils.degToRad(spec.fov) / 2;
  const cone = new THREE.Mesh(
    new THREE.ConeGeometry(Math.tan(half) * spec.reach, spec.reach, 20, 1, true),
    new THREE.MeshBasicMaterial({
      color: spec.colour, transparent: true, opacity: 0.34, side: THREE.DoubleSide,
      depthWrite: false,
    }),
  );
  cone.rotation.x = Math.PI / 2;        // a cone points +Y by default; aim it along +Z
  cone.position.z = spec.reach / 2;
  g.add(cone);
  g.position.set(...spec.pos);
  g.lookAt(new THREE.Vector3(...spec.pos).add(new THREE.Vector3(...spec.dir)));
  g.traverse((o) => { o.userData.noAO = true; });
  return g;
}

/** The wedge beside the cab that a seated driver genuinely cannot see. */
function blindSpot() {
  const shape = new THREE.Shape();
  shape.moveTo(-W / 2, LEN / 2 - 0.3);
  shape.lineTo(KERB_X, LEN / 2 + 1.4);
  shape.lineTo(KERB_X, LEN / 2 - 5.4);
  shape.lineTo(-W / 2, LEN / 2 - 3.6);
  shape.lineTo(-W / 2, LEN / 2 - 0.3);
  const m = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshBasicMaterial({
    color: '#ff4133', transparent: true, opacity: 0.26, side: THREE.DoubleSide, depthWrite: false,
  }));
  m.rotation.x = Math.PI / 2;           // shape XY -> world XZ
  m.position.y = 0.02;
  m.userData.noAO = true;
  return m;
}

/** A cyclist at the kerb, alongside the cab: the scale reference that makes
 *  the blind spot mean something. Without a person in it, it is a red shape. */
function cyclist() {
  const g = new THREE.Group();
  const frame = new THREE.MeshStandardMaterial({ color: '#d8dde2', roughness: 0.4, metalness: 0.5 });
  const hiVis = new THREE.MeshStandardMaterial({ color: '#d8ff33', roughness: 0.7, emissive: '#5a6b10', emissiveIntensity: 0.2 });
  const skin = new THREE.MeshStandardMaterial({ color: '#c08a63', roughness: 0.8 });

  for (const z of [-0.5, 0.5]) {
    const w = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.025, 8, 28), M.rubber);
    w.position.set(0, 0.34, z);
    w.rotation.y = Math.PI / 2;
    w.castShadow = true;
    g.add(w);
  }
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 1.0), frame);
  bar.position.set(0, 0.62, 0); bar.castShadow = true; g.add(bar);
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 0.42, 6, 12), hiVis);
  torso.position.set(0, 1.12, -0.05); torso.rotation.x = -0.35; torso.castShadow = true; g.add(torso);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), skin);
  head.position.set(0, 1.46, 0.16); head.castShadow = true; g.add(head);
  const lid = new THREE.Mesh(
    new THREE.SphereGeometry(0.125, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2),
    new THREE.MeshStandardMaterial({ color: '#f2f4f6', roughness: 0.35 }));
  lid.position.copy(head.position).add(new THREE.Vector3(0, 0.02, 0));
  g.add(lid);

  g.position.set(KERB_X + 0.8, 0, LEN / 2 - 2.2);
  return g;
}

export function buildScene() {
  const group = new THREE.Group();

  // --- the road, a kerb and a strip of pavement, so "nearside" means something
  const road = new THREE.Mesh(new THREE.PlaneGeometry(220, 220), M.road);
  road.rotation.x = -Math.PI / 2;
  road.receiveShadow = true;
  group.add(road);

  const kerb = new THREE.Mesh(
    sweep([[0, 0], [0.13, 0], [0.13, 0.14], [0, 0.16]], [[KERB_X, -80], [KERB_X, 80]], { y: 0 }),
    M.kerb);
  kerb.castShadow = true; kerb.receiveShadow = true;
  group.add(kerb);

  const pave = new THREE.Mesh(new THREE.PlaneGeometry(8, 160), M.pave);
  pave.rotation.x = -Math.PI / 2;
  pave.position.set(KERB_X - 4 + 0.13, 0.155, 0);
  pave.receiveShadow = true;
  group.add(pave);

  // --- the vehicle
  const truck = new THREE.Group();
  truck.add(box(W - 0.5, 0.22, LEN - 0.6, M.chassis, 0, CHASSIS_Y - 0.11, 0));

  const bodyLen = LEN - CAB_LEN - 0.35;
  const bodyZ = LEN / 2 - CAB_LEN - 0.35 - bodyLen / 2;
  truck.add(box(W, BODY_H, bodyLen, M.body, 0, CHASSIS_Y + BODY_H / 2, bodyZ));
  for (const s of [-1, 1]) {   // rub rail, to break up the slab side
    truck.add(box(0.06, 0.1, bodyLen - 0.2, M.trim, s * (W / 2 + 0.02), CHASSIS_Y + 0.95, bodyZ));
  }

  const cabZ = LEN / 2 - CAB_LEN / 2;
  truck.add(box(W - 0.06, CAB_H, CAB_LEN, M.cab, 0, CHASSIS_Y + CAB_H / 2, cabZ));
  const screen = box(W - 0.34, 1.05, 0.04, M.glass, 0, CHASSIS_Y + 1.78, cabZ + CAB_LEN / 2 - 0.01);
  screen.castShadow = false; screen.userData.noAO = true;
  truck.add(screen);
  for (const s of [-1, 1]) {
    // Proud of the cab side by 15 mm. Flush with it, the two faces z-fought
    // and the door window rendered as a patch of speckle.
    const side = box(0.04, 0.78, 1.0, M.glass, s * (W / 2 + 0.005), CHASSIS_Y + 1.78, cabZ - 0.25);
    side.castShadow = false; side.userData.noAO = true;
    truck.add(side);
  }
  // Grille and bumper stand proud of the cab face: a panel sharing a plane
  // with the one behind it z-fights, and the first render showed exactly that.
  const face = cabZ + CAB_LEN / 2;
  truck.add(box(W - 0.3, 0.46, 0.07, M.trim, 0, CHASSIS_Y + 0.52, face + 0.045));            // grille
  truck.add(box(W, 0.34, 0.22, M.chassis, 0, 0.64, face + 0.1));                             // bumper
  for (const s of [-1, 1]) {
    truck.add(box(0.32, 0.17, 0.07, M.lamp, s * (W / 2 - 0.34), 0.82, face + 0.22));          // lamps
    truck.add(box(0.1, 0.42, 0.14, M.trim, s * (W / 2 + 0.16), CHASSIS_Y + 2.0, cabZ + 0.55)); // mirrors
    // Cab step, hung off the chassis under the door where the real one is.
    truck.add(box(0.3, 0.05, 0.5, M.trim, s * (W / 2 + 0.04), 0.58, cabZ - 0.4));
  }
  for (const z of [AXLE_FRONT, AXLE_REAR]) {
    for (const s of [-1, 1]) {
      const w = wheel(s);
      w.position.set(s * (W / 2 - WHEEL_W / 2 - 0.02), WHEEL_R, z);
      truck.add(w);
      // A mudguard over each wheel. Without one the tyres read as loose discs
      // under a floating box, which is what the first render looked like.
      const guard = new THREE.Mesh(
        new THREE.CylinderGeometry(WHEEL_R + 0.11, WHEEL_R + 0.11, WHEEL_W + 0.14, 18, 1, true, 0, Math.PI),
        M.guard);
      guard.rotation.set(0, 0, Math.PI / 2);
      guard.position.set(s * (W / 2 - WHEEL_W / 2 - 0.02), WHEEL_R, z);
      guard.castShadow = true;
      truck.add(guard);
    }
  }
  group.add(truck);

  // --- the cameras, and what each one covers
  const cones = {};
  for (const spec of CAMERAS) {
    group.add(cameraUnit(spec));
    const cone = spec.cabin ? cabinCoverage(spec) : coverage(spec);
    cone.visible = false;
    cones[spec.id] = cone;
    group.add(cone);
  }

  const blind = blindSpot();
  blind.visible = false;
  group.add(blind);
  group.add(cyclist());

  // Night lighting, so the night preset is not merely darker. Spot lights
  // aimed down the road, not point lights at the bumper: a point light with
  // physical decay 300 mm from the cab blew the whole front of the vehicle
  // out to white and lit nothing beyond it.
  // Street lighting on the pavement. Without it the night preset reduced the
  // whole vehicle to a silhouette, and a kerbside collision at night is
  // exactly the scene the nearside camera is sold for.
  const lamps = [];
  // White LED, as UK street lighting now is, and set well back along the kerb:
  // warm sodium at full strength turned the whole scene sepia, and a post at
  // z = 4 stood squarely between the hero vantage and the cab.
  const glow = new THREE.MeshStandardMaterial({ color: '#eef4ff', emissive: '#cfe0ff', emissiveIntensity: 0 });
  for (const z of [-22, -6, 26]) {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, 6.4, 10), M.kerb);
    post.position.set(KERB_X - 1.1, 3.2, z);
    post.castShadow = true;
    group.add(post);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.08, 0.08), M.kerb);
    arm.position.set(KERB_X - 0.4, 6.3, z);
    group.add(arm);
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.12, 0.26), glow);
    head.position.set(KERB_X + 0.3, 6.24, z);
    group.add(head);
    const l = new THREE.PointLight('#dce8ff', 0, 24, 1.7);
    l.position.set(KERB_X + 0.3, 6.1, z);
    l.visible = false;
    l.userData.candela = 42;
    lamps.push(l);
    group.add(l);
  }

  for (const s of [-1, 1]) {
    const l = new THREE.SpotLight('#ffd9a3', 0, 34, 0.5, 0.45, 1.4);
    l.userData.candela = 55;
    l.position.set(s * (W / 2 - 0.34), 0.82, LEN / 2 + 0.25);
    l.target.position.set(s * 1.4, 0, LEN / 2 + 20);
    l.visible = false;
    lamps.push(l);
    group.add(l, l.target);
  }

  return {
    group,
    center: new THREE.Vector3(0, 1.8, 0),
    cameras: CAMERAS,

    /** Show only these camera ids: an array, 'all', or nothing to clear. */
    show(ids) {
      const on = ids === 'all' ? CAMERAS.map((c) => c.id) : (ids || []);
      for (const [id, cone] of Object.entries(cones)) cone.visible = on.includes(id);
    },
    showBlindSpot(on) { blind.visible = !!on; },

    update() {
      const night = U.uNight.value;
      M.lamp.emissiveIntensity = night * 2.4;
      glow.emissiveIntensity = night * 2.0;          // bloom picks the heads up
      // A dark light still costs the renderer a pass, so switch them off.
      for (const l of lamps) { l.intensity = night * l.userData.candela; l.visible = night > 0.01; }
    },
  };
}
