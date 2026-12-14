// "Guy" – low-poly 3D character, brand-studio set, props and lighting.
// Units are metres. +Z points toward the camera, back wall sits at z = -2.5.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ---------------------------------------------------------------- shots
const SHOTS = {
  hero:   { w: 1080, h: 1920, fov: 36, pos: [0, 1.3, 5.4],  look: [0, 1.0, 0],    pose: 'idle' },
  close:  { w: 1080, h: 1920, fov: 26, pos: [0.6, 1.78, 3.1], look: [0, 1.7, 0],  pose: 'idle', rot: -0.35 },
  desk:   { w: 1080, h: 1920, fov: 42, pos: [0.9, 1.45, 4.6],  look: [1.7, 1.15, -1.2], pose: 'point', guyPos: [1.3, 0, -0.4], guyRot: 0.3 },
  wide:   { w: 1920, h: 1080, fov: 40, pos: [0, 1.75, 7.8],  look: [0, 1.25, -1.5], pose: 'idle' },
  sheet:  { w: 1920, h: 1080, fov: 30, pos: [0, 1.0, 7.6],  look: [0, 1.0, 0],     pose: 'sheet', clean: true },
};
const params = new URLSearchParams(location.search);
const shotName = params.get('shot') || 'hero';
const shot = SHOTS[shotName];

// ---------------------------------------------------------------- renderer
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(shot.w, shot.h);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1a0d06);
scene.fog = new THREE.FogExp2(0x2a1408, 0.018);

const camera = new THREE.PerspectiveCamera(shot.fov, shot.w / shot.h, 0.1, 60);
camera.position.set(...shot.pos);
camera.lookAt(...shot.look);

// ---------------------------------------------------------------- helpers
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0, ...o });
const FLAT = (color, o = {}) => M(color, { flatShading: true, ...o });

function mesh(geo, mat, x = 0, y = 0, z = 0, cast = true, recv = true) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = recv;
  return m;
}
const box = (w, h, d, mat, x, y, z) => mesh(new THREE.BoxGeometry(w, h, d), mat, x, y, z);
const cyl = (rt, rb, h, seg, mat, x, y, z) => mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat, x, y, z);
const ico = (r, d, mat, x, y, z) => mesh(new THREE.IcosahedronGeometry(r, d), mat, x, y, z);

function tex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

// ---------------------------------------------------------------- palette
const C = {
  wall: 0xd9792f, wallDark: 0x9c4d1c, trim: 0x4a2716, floor: 0x7a4a2a,
  skin: 0xe0a578, skinShade: 0xc98a5e, hair: 0x2a1a14, shirt: 0x26231f,
  pants: 0x1d2330, shoe: 0x15110e, cyan: 0x39d6ff, cream: 0xf3e3c8,
};

// ================================================================ CHARACTER
function makeGuy(poseName) {
  const g = new THREE.Group();
  const skin = FLAT(C.skin, { roughness: 0.62 });
  const skin2 = FLAT(C.skinShade, { roughness: 0.65 });
  const shirt = FLAT(C.shirt, { roughness: 0.9 });
  const pants = FLAT(C.pants, { roughness: 0.85 });
  const hairM = FLAT(C.hair, { roughness: 0.55 });
  const black = M(0x050505, { roughness: 0.18, metalness: 0.1 });

  // legs
  for (const s of [-1, 1]) {
    const leg = new THREE.Group();
    leg.position.set(s * 0.115, 0.86, 0);
    leg.add(cyl(0.105, 0.088, 0.78, 7, pants, 0, -0.39, 0));
    // knee wedge for facet interest
    leg.add(ico(0.1, 0, pants, 0, -0.42, 0.01));
    const shoe = new THREE.Group();
    shoe.position.set(0, -0.82, 0.04);
    shoe.add(box(0.15, 0.09, 0.3, FLAT(C.shoe, { roughness: 0.6 }), 0, 0, 0.02));
    shoe.add(box(0.158, 0.03, 0.31, M(0xe9e2d4, { roughness: 0.5 }), 0, -0.055, 0.02)); // sole
    shoe.add(box(0.12, 0.05, 0.1, FLAT(C.shoe), 0, 0.06, -0.06));                        // ankle
    leg.add(shoe);
    g.add(leg);
  }

  // hips + torso (octagonal, squashed front-to-back)
  g.add(cyl(0.225, 0.235, 0.2, 8, pants, 0, 0.9, 0)).scale.set(1, 1, 0.68);
  const torso = cyl(0.27, 0.225, 0.66, 8, shirt, 0, 1.2, 0);
  torso.scale.set(1, 1, 0.7);
  g.add(torso);
  // shirt hem + collar
  const hem = cyl(0.232, 0.232, 0.04, 8, FLAT(0x1a1815), 0, 0.89, 0); hem.scale.set(1, 1, 0.7); g.add(hem);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.115, 0.022, 5, 8), FLAT(0x1a1815));
  collar.rotation.x = Math.PI / 2; collar.position.set(0, 1.535, 0.0); collar.castShadow = true; g.add(collar);
  // chest patch (tiny "G")
  const patch = tex(128, 128, (c, w, h) => {
    c.fillStyle = '#d9792f'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#1a1815'; c.font = '900 96px Arial Black, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('G', w / 2, h / 2 + 6);
  });
  const patchM = mesh(new THREE.PlaneGeometry(0.09, 0.09), M(0xffffff, { map: patch, roughness: 0.8 }), 0.1, 1.38, 0.19, false, true);
  patchM.rotation.y = 0.12;
  g.add(patchM);

  // neck
  g.add(cyl(0.08, 0.09, 0.12, 7, skin2, 0, 1.57, 0));

  // arms
  function makeArm(side) {
    const shoulder = new THREE.Group();
    shoulder.position.set(side * 0.325, 1.46, 0);
    shoulder.add(ico(0.115, 1, shirt, 0, 0, 0));                                  // deltoid
    shoulder.add(cyl(0.092, 0.085, 0.24, 7, shirt, 0, -0.13, 0));                 // sleeve
    shoulder.add(cyl(0.088, 0.088, 0.025, 7, FLAT(0x1a1815), 0, -0.26, 0));       // cuff
    shoulder.add(cyl(0.062, 0.056, 0.2, 7, skin, 0, -0.36, 0));                   // bicep skin
    const elbow = new THREE.Group();
    elbow.position.set(0, -0.46, 0);
    elbow.add(ico(0.06, 1, skin, 0, 0, 0));
    elbow.add(cyl(0.056, 0.046, 0.3, 7, skin, 0, -0.16, 0));                      // forearm
    // mitten hand
    const hand = new THREE.Group();
    hand.position.set(0, -0.36, 0);
    hand.add(mesh(new THREE.BoxGeometry(0.085, 0.13, 0.06), skin2, 0, -0.04, 0));
    const fingers = ico(0.052, 1, skin, 0, -0.11, 0); fingers.scale.set(1.1, 1.2, 0.8); hand.add(fingers);
    const thumb = ico(0.03, 1, skin, side * -0.055, -0.045, 0.02); thumb.scale.set(0.9, 1.5, 0.9); thumb.rotation.z = side * 0.5; hand.add(thumb);
    elbow.add(hand);
    shoulder.add(elbow);
    return { shoulder, elbow, hand };
  }
  const L = makeArm(1), R = makeArm(-1);
  g.add(L.shoulder, R.shoulder);

  // head
  const head = new THREE.Group();
  head.position.set(0, 1.9, 0);
  const skull = ico(0.35, 2, skin, 0, 0, 0); skull.scale.set(1, 0.96, 0.95);
  head.add(skull);
  // jaw / chin softness
  
  // ears
  for (const s of [-1, 1]) {
    const ear = ico(0.062, 1, skin2, s * 0.34, -0.01, -0.01); ear.scale.set(0.55, 1, 0.85); head.add(ear);
  }
  // eyes (glossy black + catchlight)
  for (const s of [-1, 1]) {
    const eye = ico(0.04, 2, black, s * 0.125, 0.02, 0.325); eye.scale.set(1, 1.1, 0.8); head.add(eye);
    const spark = ico(0.01, 1, M(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.6 }), s * 0.125 + 0.012, 0.04, 0.358);
    spark.castShadow = false; head.add(spark);
    // upper lid (half-closed deadpan)
    const lid = mesh(new THREE.BoxGeometry(0.1, 0.03, 0.04), skin, s * 0.125, 0.058, 0.327);
    lid.rotation.z = s * 0.12; head.add(lid);
    // brow
    const brow = mesh(new THREE.BoxGeometry(0.115, 0.022, 0.03), FLAT(C.hair), s * 0.125, 0.115, 0.328);
    brow.rotation.z = s * -0.2; brow.rotation.y = s * 0.15; head.add(brow);
  }
  // nose + mouth
  const nose = ico(0.048, 1, skin2, 0, -0.045, 0.345); nose.scale.set(1, 1.1, 1.1); head.add(nose);
  const mouth = mesh(new THREE.BoxGeometry(0.085, 0.014, 0.02), M(0x5b2a22, { roughness: 0.5 }), 0, -0.14, 0.325);
  head.add(mouth);
  
  // hair: dense faceted clumps over the upper skull
  for (let i = 0; i < 70; i++) {
    const th = rnd() * Math.PI * 2;
    const ph = Math.acos(1 - rnd() * 0.78);            // upper cap, biased toward the pole
    const R2 = 0.36 + rnd() * 0.04;
    const x = R2 * Math.sin(ph) * Math.cos(th);
    const y = R2 * Math.cos(ph) * 0.97 - 0.01;
    const z = R2 * Math.sin(ph) * Math.sin(th) - 0.02;
    if (z > 0.2 && y < 0.22) continue;                  // keep the forehead clear
    const c = ico(0.07 + rnd() * 0.075, 1, hairM, x, y, z);
    c.scale.set(1, 0.9 + rnd() * 0.5, 1);
    c.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3);
    head.add(c);
  }
  // back + nape hair (own deterministic sequence so other shots stay unchanged)
  let bs = 11; const brnd = () => ((bs = (bs * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 46; i++) {
    const th = Math.PI * 0.5 + (brnd() - 0.5) * Math.PI * 1.9 + Math.PI;   // around the back half
    const y = -0.2 + brnd() * 0.5;
    const rad = Math.sqrt(Math.max(0.0, 0.34 * 0.34 - y * y)) + 0.015;
    const c = ico(0.075 + brnd() * 0.05, 1, hairM, rad * Math.cos(th), y, -Math.abs(rad * Math.sin(th)) - 0.03);
    c.scale.set(1, 0.9 + brnd() * 0.4, 1); c.rotation.set(brnd() * 3, brnd() * 3, brnd() * 3); head.add(c);
  }
  // fringe over forehead
  for (let i = 0; i < 9; i++) {
    const x = -0.26 + i * 0.065, y = 0.255 + Math.sin(i * 0.9) * 0.03;
    const c = ico(0.075, 1, hairM, x, y, 0.255 - Math.abs(x) * 0.5); c.scale.set(0.9, 0.7, 0.8);
    c.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); head.add(c);
  }
  g.add(head);

  // ---- poses
  const P = {
    idle:  { l: [0, 0.07], r: [0, -0.07], le: -0.06, re: -0.06, hy: 0, hx: 0.02 },
    point: { l: [-1.15, 0.35], r: [0.05, -0.08], le: -0.15, re: -0.1, hy: 0.12, hx: 0.04 },
    sheet: { l: [0, 0.35], r: [0, -0.35], le: -0.05, re: -0.05, hy: 0, hx: 0 },
  }[poseName] || {};
  L.shoulder.rotation.set(P.l[0], 0, P.l[1]); R.shoulder.rotation.set(P.r[0], 0, P.r[1]);
  L.elbow.rotation.x = P.le; R.elbow.rotation.x = P.re;
  head.rotation.set(P.hx, P.hy, 0);
  g.userData = { head, L, R };
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.scale.setScalar(0.93);
  return g;
}

// ================================================================ SET
const set = new THREE.Group();
scene.add(set);

// floor – planked wood with grain
const floorTex = tex(1024, 1024, (c, w, h) => {
  c.fillStyle = '#8a5530'; c.fillRect(0, 0, w, h);
  const planks = 10, pw = w / planks;
  for (let i = 0; i < planks; i++) {
    const shade = 90 + Math.floor(rnd() * 40);
    c.fillStyle = `rgb(${shade + 40},${shade - 5},${shade - 45})`;
    c.fillRect(i * pw, 0, pw - 3, h);
    for (let k = 0; k < 40; k++) {
      c.strokeStyle = `rgba(40,20,8,${0.08 + rnd() * 0.12})`;
      c.beginPath(); const y = rnd() * h; c.moveTo(i * pw, y); c.lineTo(i * pw + pw, y + (rnd() - 0.5) * 30); c.stroke();
    }
    c.fillStyle = 'rgba(0,0,0,0.5)'; c.fillRect(i * pw + pw - 3, 0, 3, h);
    for (let b = 0; b < 3; b++) { c.fillStyle = 'rgba(0,0,0,0.35)'; c.fillRect(i * pw, rnd() * h, pw - 3, 2); }
  }
});
floorTex.wrapS = floorTex.wrapT = THREE.RepeatWrapping; floorTex.repeat.set(3, 3);
const floor = mesh(new THREE.PlaneGeometry(14, 14), M(0xffffff, { map: floorTex, roughness: 0.42, metalness: 0.05 }), 0, 0, 1.5, false, true);
floor.rotation.x = -Math.PI / 2; set.add(floor);

// wall texture – warm plaster with soft gradient mottling
const wallTex = tex(512, 512, (c, w, h) => {
  c.fillStyle = '#d9792f'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 1400; i++) {
    c.fillStyle = `rgba(${rnd() > 0.5 ? '255,200,140' : '110,50,10'},${rnd() * 0.05})`;
    c.beginPath(); c.arc(rnd() * w, rnd() * h, 6 + rnd() * 26, 0, 7); c.fill();
  }
});
wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping; wallTex.repeat.set(5, 2);
const wallMat = M(0xffffff, { map: wallTex, roughness: 0.92 });
const wainMat = M(0x8a3f16, { roughness: 0.8 });

// back wall made of pieces around the doorway (door opening x∈[-0.62,0.62], h 2.3)
const WZ = -2.5, WH = 3.4;
function wallPiece(x0, x1, y0, y1) {
  const m = mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, 0.2), wallMat, (x0 + x1) / 2, (y0 + y1) / 2, WZ - 0.1, false, true);
  set.add(m);
}
wallPiece(-7, -0.62, 0, WH); wallPiece(0.62, 7, 0, WH); wallPiece(-0.62, 0.62, 2.3, WH);
// wainscot panels (lower third) + baseboard + chair rail
for (const [x0, x1] of [[-7, -0.66], [0.66, 7]]) {
  set.add(mesh(new THREE.BoxGeometry(x1 - x0, 0.95, 0.04), wainMat, (x0 + x1) / 2, 0.475, WZ + 0.02, false, true));
  set.add(mesh(new THREE.BoxGeometry(x1 - x0, 0.1, 0.07), M(C.trim), (x0 + x1) / 2, 0.05, WZ + 0.035, true, true));
  set.add(mesh(new THREE.BoxGeometry(x1 - x0, 0.06, 0.08), M(C.trim), (x0 + x1) / 2, 0.97, WZ + 0.04, true, true));
}
// side walls for depth in wide shots
for (const s of [-1, 1]) {
  const sw = mesh(new THREE.BoxGeometry(0.2, WH, 12), wallMat, s * 4.8, WH / 2, 3.5, false, true);
  set.add(sw);
}
// ceiling (blocks light leaks, gives the room a lid)
const ceil = mesh(new THREE.BoxGeometry(14, 0.2, 14), M(0x3a2112, { roughness: 1 }), 0, WH + 0.1, 3, false, true);
set.add(ceil);

// doorway frame (architrave with a stepped profile)
const trimM = M(C.trim, { roughness: 0.55 });
for (const s of [-1, 1]) {
  set.add(box(0.12, 2.38, 0.2, trimM, s * 0.68, 1.19, WZ + 0.03));
  set.add(box(0.05, 2.32, 0.26, M(0x5e3520, { roughness: 0.5 }), s * 0.745, 1.16, WZ + 0.06));
}
set.add(box(1.5, 0.12, 0.2, trimM, 0, 2.36, WZ + 0.03));
set.add(box(1.62, 0.06, 0.26, M(0x5e3520, { roughness: 0.5 }), 0, 2.45, WZ + 0.06));

// hallway behind the door: corridor with warm light at the end
const hall = new THREE.Group();
const hallMat = M(0x6b3a1c, { roughness: 0.9 });
hall.add(box(1.3, 0.05, 4, M(0x4a2c18, { roughness: 0.5 }), 0, 0, WZ - 2.1));
hall.add(box(0.05, 2.4, 4, hallMat, -0.65, 1.2, WZ - 2.1));
hall.add(box(0.05, 2.4, 4, hallMat, 0.65, 1.2, WZ - 2.1));
hall.add(box(1.3, 0.05, 4, hallMat, 0, 2.38, WZ - 2.1));
const glow = mesh(new THREE.PlaneGeometry(1.3, 2.4), new THREE.MeshBasicMaterial({ color: 0xffd9a0 }), 0, 1.2, WZ - 4.08, false, false);
glow.material.color.multiplyScalar(0.55);
hall.add(glow);
set.add(hall);

// -------------------------------------------------------------- props
// 1) neon "GUY" sign (the company has been renamed)
{
  const signTex = tex(768, 384, (c, w, h) => {
    c.fillStyle = '#10161c'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#2a3844'; c.lineWidth = 10; c.strokeRect(14, 14, w - 28, h - 28);
    c.font = '900 230px Arial Black, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.shadowColor = '#39d6ff'; c.shadowBlur = 40; c.fillStyle = '#bff3ff'; c.fillText('GUY', w / 2, h / 2 + 8);
    c.shadowBlur = 18; c.fillText('GUY', w / 2, h / 2 + 8);
    c.shadowBlur = 0; c.font = '700 34px Arial'; c.fillStyle = '#39d6ff'; c.fillText('FORMERLY: A LOGO', w / 2, h - 46);
  });
  const signM = new THREE.MeshStandardMaterial({ map: signTex, emissiveMap: signTex, emissive: 0xffffff, emissiveIntensity: 0.55, roughness: 0.4 });
  const sign = mesh(new THREE.BoxGeometry(1.6, 0.8, 0.06), signM, 2.6, 2.05, WZ + 0.04, false, false);
  set.add(sign);
  // chains
  for (const s of [-1, 1]) set.add(cyl(0.008, 0.008, 0.5, 5, M(0x888888, { metalness: 0.9, roughness: 0.3 }), 2.6 + s * 0.7, 2.7, WZ + 0.05));
  const signLight = new THREE.PointLight(0x39d6ff, 5, 6, 2); signLight.position.set(2.6, 2.0, WZ + 0.9); set.add(signLight);
}

// 2) desk + laptop + mug + plant + paper stack
{
  const desk = new THREE.Group();
  const wood = M(0xb98254, { roughness: 0.5 });
  desk.add(box(1.7, 0.06, 0.78, wood, 0, 0.74, 0));
  desk.add(box(1.62, 0.1, 0.7, M(0x8a5a36), 0, 0.66, 0));
  for (const sx of [-0.78, 0.78]) for (const sz of [-0.32, 0.32]) desk.add(box(0.06, 0.72, 0.06, M(0x3a2414, { roughness: 0.5 }), sx, 0.36, sz));
  // drawer unit
  desk.add(box(0.45, 0.5, 0.66, M(0x8a5a36), 0.55, 0.4, 0));
  for (let i = 0; i < 2; i++) desk.add(box(0.38, 0.2, 0.02, M(0xa06c42), 0.55, 0.56 - i * 0.24, 0.34)), desk.add(box(0.1, 0.02, 0.02, M(0xc8c8c8, { metalness: 1, roughness: 0.25 }), 0.55, 0.56 - i * 0.24, 0.36));
  // laptop (screen faces +Z): shows Guy's one-word client reply
  const lap = new THREE.Group();
  lap.add(box(0.5, 0.02, 0.34, M(0xbfc3c8, { metalness: 0.8, roughness: 0.3 }), 0, 0.01, 0));
  lap.add(box(0.44, 0.005, 0.2, M(0x2a2d33, { roughness: 0.6 }), 0, 0.022, -0.03));
  const scrTex = tex(768, 480, (c, w, h) => {
    c.fillStyle = '#0d1a22'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#16303f'; c.fillRect(0, 0, w, 54);
    c.fillStyle = '#39d6ff'; c.font = '700 26px Arial'; c.fillText('Inbox  ·  Client: "Love the new brand!!"', 20, 36);
    c.fillStyle = '#1d3a4b'; c.fillRect(30, 90, 520, 70); c.fillStyle = '#d6f3ff'; c.font = '30px Arial'; c.fillText('can we get a more professional logo?', 46, 136);
    c.fillStyle = '#39d6ff'; c.fillRect(300, 200, 440, 90); c.fillStyle = '#04141c'; c.font = '900 56px Arial Black'; c.fillText('ok.', 330, 266);
    c.fillStyle = '#1d3a4b'; c.fillRect(30, 320, 520, 70); c.fillStyle = '#d6f3ff'; c.font = '30px Arial'; c.fillText('PERFECT. 10/10. sending $$$', 46, 366);
  });
  const screenM = new THREE.MeshStandardMaterial({ map: scrTex, emissiveMap: scrTex, emissive: 0xffffff, emissiveIntensity: 1.1, roughness: 0.3 });
  const lid = new THREE.Group(); lid.position.set(0, 0.02, -0.17); lid.rotation.x = -0.3;
  lid.add(box(0.5, 0.33, 0.012, M(0xbfc3c8, { metalness: 0.8, roughness: 0.3 }), 0, 0.165, 0));
  const scr = mesh(new THREE.PlaneGeometry(0.46, 0.29), screenM, 0, 0.165, 0.008, false, false); lid.add(scr);
  lap.add(lid); lap.position.set(-0.15, 0.77, 0.02); desk.add(lap);
  const lapLight = new THREE.PointLight(0x7fe3ff, 1.2, 2.5, 2); lapLight.position.set(-0.15, 1.05, 0.5); desk.add(lapLight);
  // mug
  const mug = new THREE.Group();
  mug.add(cyl(0.045, 0.04, 0.09, 12, M(0xf3e3c8, { roughness: 0.3 }), 0, 0.045, 0));
  mug.add(cyl(0.039, 0.039, 0.005, 12, M(0x2a1208, { roughness: 0.2 }), 0, 0.088, 0));
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.007, 6, 12, Math.PI), M(0xf3e3c8)); handle.rotation.z = -Math.PI / 2; handle.position.set(0.045, 0.045, 0); mug.add(handle);
  mug.position.set(0.3, 0.77, 0.1); desk.add(mug);
  // paper stack with "STOCK PHOTO" print
  const paperTex = tex(256, 256, (c, w, h) => { c.fillStyle = '#f2efe6'; c.fillRect(0, 0, w, h); c.fillStyle = '#888'; c.font = '700 26px Arial'; c.textAlign = 'center'; c.fillText('STOCK', w / 2, 110); c.fillText('HANDSHAKE', w / 2, 146); c.fillText('#4821', w / 2, 182); });
  for (let i = 0; i < 6; i++) { const p = box(0.22, 0.004, 0.3, i === 5 ? M(0xffffff, { map: paperTex }) : M(0xf2efe6), -0.62 + (rnd() - 0.5) * 0.015, 0.775 + i * 0.004, 0.12); p.rotation.y = (rnd() - 0.5) * 0.2; desk.add(p); }
  // desk lamp
  const lampBase = cyl(0.07, 0.08, 0.02, 12, M(0x222222, { metalness: 0.6 }), 0.7, 0.78, -0.2); desk.add(lampBase);
  desk.add(cyl(0.008, 0.008, 0.34, 6, M(0x222222, { metalness: 0.6 }), 0.7, 0.95, -0.2));
  const shade = cyl(0.04, 0.09, 0.09, 12, M(0xff8a2a, { emissive: 0xff7a1a, emissiveIntensity: 0.7 }), 0.62, 1.1, -0.2); shade.rotation.z = 0.5; desk.add(shade);
  const dl = new THREE.PointLight(0xffa24d, 1.4, 3, 2); dl.position.set(0.6, 1.0, -0.15); desk.add(dl);
  desk.position.set(2.6, 0, WZ + 0.55);
  set.add(desk);
  // chair
  const chair = new THREE.Group();
  chair.add(box(0.46, 0.06, 0.46, M(0x1f4f63, { roughness: 0.7 }), 0, 0.46, 0));
  chair.add(box(0.46, 0.5, 0.06, M(0x1f4f63, { roughness: 0.7 }), 0, 0.75, -0.2));
  chair.add(cyl(0.025, 0.025, 0.4, 8, M(0x555555, { metalness: 0.9, roughness: 0.3 }), 0, 0.23, 0));
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; const leg = box(0.3, 0.025, 0.04, M(0x333333, { metalness: 0.8, roughness: 0.4 }), Math.cos(a) * 0.15, 0.03, Math.sin(a) * 0.15); leg.rotation.y = -a; chair.add(leg); chair.add(ico(0.03, 1, M(0x111111), Math.cos(a) * 0.3, 0.025, Math.sin(a) * 0.3)); }
  chair.position.set(3.7, 0, -1.2); chair.rotation.y = 3.7;
  set.add(chair);
}

// 3) whiteboard: "BRAND STRATEGY"
{
  const wbTex = tex(1024, 640, (c, w, h) => {
    c.fillStyle = '#f7f7f4'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#222'; c.font = '700 54px "Comic Sans MS", Arial'; c.fillText('BRAND STRATEGY 2026', 50, 90);
    c.strokeStyle = '#222'; c.lineWidth = 5; c.beginPath(); c.moveTo(50, 110); c.lineTo(760, 110); c.stroke();
    c.font = '46px "Comic Sans MS", Arial';
    const lines = [['#c0392b', '1. Font: BOLD'], ['#e67e22', '2. Colour: orange'], ['#2980b9', '3. Strategy: guy stands'], ['#2980b9', '    in doorway'], ['#27ae60', '4. Boss: "approved"']];
    lines.forEach(([col, t], i) => { c.fillStyle = col; c.fillText(t, 70, 190 + i * 78); });
    c.strokeStyle = '#c0392b'; c.lineWidth = 6; c.beginPath(); c.arc(840, 420, 90, 0, 7); c.stroke();
    c.beginPath(); c.moveTo(800, 420); c.lineTo(830, 455); c.lineTo(890, 380); c.stroke();
    // little stick figure in a door
    c.strokeStyle = '#222'; c.lineWidth = 4; c.strokeRect(820, 140, 110, 170); c.beginPath(); c.arc(875, 200, 16, 0, 7); c.moveTo(875, 216); c.lineTo(875, 270); c.moveTo(850, 235); c.lineTo(900, 235); c.moveTo(875, 270); c.lineTo(855, 305); c.moveTo(875, 270); c.lineTo(895, 305); c.stroke();
  });
  const wb = new THREE.Group();
  wb.add(box(1.5, 0.98, 0.04, M(0xc8c8c8, { metalness: 0.7, roughness: 0.35 }), 0, 0, 0));
  wb.add(mesh(new THREE.PlaneGeometry(1.42, 0.9), M(0xffffff, { map: wbTex, roughness: 0.25 }), 0, 0, 0.022, false, true));
  wb.add(box(0.8, 0.025, 0.06, M(0xb0b0b0, { metalness: 0.7, roughness: 0.4 }), 0, -0.5, 0.04)); // marker tray
  for (const [x, c] of [[-0.2, 0xc0392b], [-0.1, 0x2980b9], [0, 0x27ae60]]) { const mk = cyl(0.012, 0.012, 0.12, 8, M(c), x, -0.48, 0.05); mk.rotation.z = Math.PI / 2; wb.add(mk); }
  wb.position.set(-2.1, 1.55, WZ + 0.03);
  set.add(wb);
}

// 4) the retired logo: cracked frame, crumpled drafts, trash bin
{
  const bin = new THREE.Group();
  bin.add(cyl(0.2, 0.16, 0.45, 14, M(0x3a3f45, { metalness: 0.7, roughness: 0.4 }), 0, 0.225, 0));
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.012, 6, 20), M(0x555b62, { metalness: 0.8, roughness: 0.3 })); rim.rotation.x = Math.PI / 2; rim.position.y = 0.45; bin.add(rim);
  const paper = FLAT(0xf2efe6, { roughness: 0.9 });
  for (let i = 0; i < 9; i++) { const b = ico(0.07 + rnd() * 0.04, 0, paper, (rnd() - 0.5) * 0.22, 0.46 + rnd() * 0.12, (rnd() - 0.5) * 0.22); b.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); bin.add(b); }
  // one crumpled ball is orange: the old logo
  const orange = ico(0.075, 0, FLAT(0xff7a1a, { roughness: 0.9 }), 0.03, 0.55, 0.06); bin.add(orange);
  bin.position.set(-1.28, 0, WZ + 0.38);
  set.add(bin);

  const logoTex = tex(512, 512, (c, w, h) => {
    c.fillStyle = '#fff6e5'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#ff7a1a'; c.beginPath(); c.arc(256, 210, 120, 0, 7); c.fill();
    c.fillStyle = '#fff6e5'; c.beginPath(); c.arc(300, 180, 70, 0, 7); c.fill();
    c.fillStyle = '#1a1a1a'; c.font = '700 54px Georgia'; c.textAlign = 'center'; c.fillText('OLD LOGO™', 256, 430);
    c.strokeStyle = 'rgba(0,0,0,0.7)'; c.lineWidth = 3;
    for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(380, 40); let x = 380, y = 40; for (let k = 0; k < 6; k++) { x -= 30 + rnd() * 20; y += 45 + rnd() * 25; c.lineTo(x, y); } c.stroke(); if (i > 1) break; }
  });
  const fr = new THREE.Group();
  fr.add(box(0.62, 0.62, 0.05, M(0x2b1b10, { roughness: 0.45 }), 0, 0, 0));
  fr.add(mesh(new THREE.PlaneGeometry(0.54, 0.54), M(0xffffff, { map: logoTex, roughness: 0.2 }), 0, 0, 0.03, false, true));
  fr.add(mesh(new THREE.PlaneGeometry(0.54, 0.54), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0.05, clearcoat: 1 }), 0, 0, 0.034, false, false));
  fr.position.set(-0.98, 0.34, WZ + 0.22); fr.rotation.set(-0.2, 0.22, 0.04);
  set.add(fr);
}

// 5) stock-photo gallery wall (a clichéd handshake, a salad-laughing woman)
{
  const photos = [
    (c, w, h) => { c.fillStyle = '#cfe8f7'; c.fillRect(0, 0, w, h); c.fillStyle = '#e0a578'; c.fillRect(30, 130, 90, 36); c.fillRect(136, 130, 90, 36); c.fillStyle = '#26231f'; c.fillRect(0, 160, 40, 96); c.fillRect(w - 40, 160, 40, 96); c.fillStyle = '#fff'; c.font = '700 20px Arial'; c.fillText('SYNERGY', 78, 40); },
    (c, w, h) => { c.fillStyle = '#e9f5d6'; c.fillRect(0, 0, w, h); c.fillStyle = '#e0a578'; c.beginPath(); c.arc(128, 100, 48, 0, 7); c.fill(); c.fillStyle = '#4a8f3a'; c.beginPath(); c.ellipse(128, 190, 80, 36, 0, 0, 7); c.fill(); c.fillStyle = '#222'; c.fillRect(105, 90, 8, 8); c.fillRect(145, 90, 8, 8); c.fillRect(110, 116, 38, 8); c.fillStyle = '#fff'; c.font = '700 20px Arial'; c.fillText('LAUGHING ALONE', 40, 240); },
    (c, w, h) => { c.fillStyle = '#fbe3c0'; c.fillRect(0, 0, w, h); c.fillStyle = '#4a4a4a'; c.fillRect(40, 70, 176, 100); c.fillStyle = '#7ad'; c.fillRect(48, 78, 160, 84); c.fillStyle = '#444'; c.font = '700 20px Arial'; c.fillText('PEOPLE AT LAPTOP', 38, 220); },
  ];
  photos.forEach((draw, i) => {
    const t = tex(256, 256, (c, w, h) => { draw(c, w, h); c.strokeStyle = 'rgba(255,255,255,0.35)'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, h); c.moveTo(w, 0); c.lineTo(0, h); c.stroke(); });
    const f = new THREE.Group();
    f.add(box(0.46, 0.46, 0.04, M(0x16110d, { roughness: 0.4 }), 0, 0, 0));
    f.add(mesh(new THREE.PlaneGeometry(0.4, 0.4), M(0xffffff, { map: t, roughness: 0.3 }), 0, 0, 0.022, false, true));
    f.position.set(-3.4 + (i % 2) * 0.62, 1.95 - Math.floor(i / 2) * 0.62 + (i === 2 ? 0 : 0.3), WZ + 0.03);
    f.rotation.z = (rnd() - 0.5) * 0.12;
    set.add(f);
  });
}

// 6) plants (low-poly leaves) + rug + a stack of boxes
function plant(x, z, s = 1) {
  const p = new THREE.Group();
  p.add(cyl(0.15 * s, 0.11 * s, 0.26 * s, 8, FLAT(0xcf6f3b, { roughness: 0.7 }), 0, 0.13 * s, 0));
  p.add(cyl(0.14 * s, 0.14 * s, 0.03 * s, 8, FLAT(0x2a1a0e), 0, 0.26 * s, 0));
  for (let i = 0; i < 16; i++) {
    const a = rnd() * Math.PI * 2, tilt = 0.25 + rnd() * 0.7, len = (0.45 + rnd() * 0.45) * s;
    const leaf = ico(0.1 * s, 1, FLAT(i % 3 ? 0x3f9b48 : 0x2f7a3a, { roughness: 0.6, side: THREE.DoubleSide }), 0, 0, 0);
    leaf.scale.set(0.45, len * 2.4, 0.12);
    leaf.position.set(Math.sin(a) * Math.sin(tilt) * len * 0.5, 0.28 * s + Math.cos(tilt) * len * 0.55, Math.cos(a) * Math.sin(tilt) * len * 0.5);
    leaf.rotation.set(Math.cos(a) * tilt, a, -Math.sin(a) * tilt, 'YXZ');
    p.add(leaf);
  }
  p.position.set(x, 0, z); set.add(p);
}
plant(-3.9, WZ + 0.5, 1.5); plant(1.2, WZ + 0.4, 1.0); plant(4.0, WZ + 0.5, 1.4);
{
  const rugTex = tex(512, 512, (c, w, h) => {
    c.fillStyle = '#1b5d70'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#f3e3c8'; c.lineWidth = 8; c.strokeRect(24, 24, w - 48, h - 48);
    c.strokeStyle = '#ff7a1a'; c.lineWidth = 5; c.strokeRect(46, 46, w - 92, h - 92);
    for (let i = 0; i < 12; i++) { c.fillStyle = 'rgba(243,227,200,0.5)'; c.beginPath(); c.moveTo(256, 90 + i * 0); c.arc(256, 256, 40 + i * 14, 0, 7); c.strokeStyle = `rgba(243,227,200,${0.08 + (i % 2) * 0.1})`; c.lineWidth = 3; c.stroke(); }
  });
  const rug = mesh(new THREE.BoxGeometry(3.2, 0.02, 3.2), M(0xffffff, { map: rugTex, roughness: 1 }), 0, 0.01, 0.2, false, true);
  set.add(rug);
  // boxes of "unsold merch" stacked at the far right front
  const cb = M(0xc9955e, { roughness: 0.95 });
  [[3.4, 0.2, -0.6, 0.5, 0.4, 0.5, 0.3], [3.4, 0.55, -0.6, 0.42, 0.3, 0.42, -0.2], [3.9, 0.17, -0.1, 0.4, 0.34, 0.4, 0.1]].forEach(([x, y, z, w, h, d, r]) => { const b = box(w, h, d, cb, x, y, z); b.rotation.y = r; set.add(b); const tape = box(w * 0.14, h + 0.002, d + 0.002, M(0xe9d7a8, { roughness: 0.6 }), x, y, z); tape.rotation.y = r; set.add(tape); });
}

// 7) pendant lamp (warm key from above) – lit bulb glows through bloom
{
  const lamp = new THREE.Group();
  lamp.add(cyl(0.006, 0.006, 0.6, 5, M(0x111111), 0, 3.1, 0));
  const shade = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.2, 18, 1, true), M(0x1d1d1d, { side: THREE.DoubleSide, roughness: 0.4, metalness: 0.4 }));
  shade.position.y = 2.78; shade.castShadow = false; lamp.add(shade);
  lamp.add(ico(0.06, 2, new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffd9a0).multiplyScalar(1.6) }), 0, 2.74, 0));
  lamp.position.set(0, 0, 0.4);
  set.add(lamp);
}

// ---------------------------------------------------------------- guy
const guy = makeGuy(shot.pose);
guy.position.set(...(shot.guyPos || [0, 0, 0]));
guy.rotation.y = shot.guyRot || 0;
scene.add(guy);
if (shot.clean) {
  // Turnaround sheet: 3 copies (front, side, back) on a neutral backdrop, props hidden.
  set.visible = false;
  guy.visible = false;
  scene.background = new THREE.Color(0xd9792f);
  scene.fog = null;
  const bg = mesh(new THREE.PlaneGeometry(20, 10), M(0xe8863a, { roughness: 1 }), 0, 3, -2, false, true); scene.add(bg);
  const fl = mesh(new THREE.PlaneGeometry(20, 10), M(0xc96a25, { roughness: 0.9 }), 0, 0, 0, false, true); fl.rotation.x = -Math.PI / 2; scene.add(fl);
  [[-2.0, -0.6], [0, 0], [2.0, Math.PI]].forEach(([x, r], i) => {
    const gg = makeGuy('sheet'); gg.position.x = x; gg.rotation.y = r + (i === 0 ? 0 : 0); if (i === 0) gg.rotation.y = -Math.PI / 2 * 0.9; scene.add(gg);
  });
}

// ================================================================ LIGHTING
// Key: warm sun-like directional from camera-left/high, soft PCF shadows
const key = new THREE.DirectionalLight(0xffb066, 3.4);
key.position.set(-4, 5.5, 5);
key.target.position.set(0, 1, 0);
key.castShadow = true;
key.shadow.mapSize.set(4096, 4096);
Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 0.5, far: 25 });
key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; key.shadow.radius = 5;
scene.add(key, key.target);

// Rim/back light from the doorway: warm white spot raking the character's outline
const rim = new THREE.SpotLight(0xffe2b8, 38, 14, 0.65, 0.8, 1.6);
rim.position.set(0.15, 2.2, WZ - 2.2); rim.target.position.set(0, 1.2, 0.3);
rim.castShadow = true; rim.shadow.mapSize.set(2048, 2048); rim.shadow.bias = -0.0005;
scene.add(rim, rim.target);

// Cool fill from camera-right so shadow sides keep colour contrast (cyan accent of the brand)
const fill = new THREE.DirectionalLight(0x6ec8ff, 0.55);
fill.position.set(5, 2.5, 4); scene.add(fill);

// Pendant bounce + ambient
const pend = new THREE.PointLight(0xffc58a, 14, 9, 2); pend.position.set(0, 2.7, 0.4); pend.castShadow = true; pend.shadow.mapSize.set(1024, 1024); pend.shadow.bias = -0.001; scene.add(pend);
scene.add(new THREE.HemisphereLight(0xffcf9a, 0x6b3a1c, 0.55));

if (shot.clean) {
  key.intensity = 2.2; rim.intensity = 60;
  rim.position.set(0, 3, -3); rim.target.position.set(0, 1, 0);
}

// ================================================================ POST
const composer = new EffectComposer(renderer);
composer.setSize(shot.w, shot.h);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(shot.w, shot.h), 0.22, 0.6, 0.92));
composer.addPass(new ShaderPass({
  uniforms: { tDiffuse: { value: null }, strength: { value: shot.clean ? 0.25 : 0.55 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float strength; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); vec2 p = vUv - 0.5; float v = smoothstep(0.85, 0.2, length(p * vec2(1.0, 0.9)));
    c.rgb *= mix(1.0 - strength, 1.0, v); gl_FragColor = c; }`,
}));
composer.addPass(new OutputPass());
composer.render();
window.__ready = true;
