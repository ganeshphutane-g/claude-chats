// THIMBLE — "The Maker's Table"
// A hand-stitched felt character on an endless workbench. Everything is meant to look physically made:
// felt, yarn, thread, corrugated cardboard, boxwood ruler, cutting mat. AI is the cold blue thread.
// Units: metres-ish. Thimble is ~1.3 tall. +Z is toward the camera, the ruler runs away along -Z.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { FilmPass } from 'three/addons/postprocessing/FilmPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ------------------------------------------------------------ BRAND PALETTE (swap these for real brand colours)
const BRAND = {
  human: 0xe4572e,   // vermilion thread: the human hand, warm
  ai:    0x4cc9ff,   // electric blue thread: the AI, cold
  felt:  0xe6d3ac,   // oatmeal felt (head, limbs)
  body:  0x2c4a8a,   // indigo felt (torso)
  kraft: 0xb98650,   // cardboard
  night: 0x0b1024,   // the dark of the workshop
  ruler: 0xe8d197,   // boxwood
};

// ------------------------------------------------------------ shots
const SHOTS = {
  hero:   { w: 1080, h: 1920, fov: 38, pos: [0, 0.5, 4.8], look: [0, 1.15, 0], focus: 4.8, ap: 0.0013 },
  close:  { w: 1080, h: 1920, fov: 26, pos: [0.45, 1.0, 2.7], look: [0, 0.97, 0], focus: 2.6, ap: 0.0022 },
  wide:   { w: 1920, h: 1080, fov: 46, pos: [0, 1.7, 10.5], look: [0, 3.4, -6], focus: 10.5, ap: 0.0006 },
  shadow: { w: 1920, h: 1080, fov: 44, pos: [-1.2, 4.2, 8.6], look: [-1.0, 0.1, 0.6], focus: 9.0, ap: 0.0003, hand: true },
  reel:   { w: 1080, h: 1920, fov: 38, pos: [0, 0.5, 4.8], look: [0, 1.15, 0], focus: 4.8, ap: 0.0013, hand: true },
  sheet:  { w: 1920, h: 1080, fov: 30, pos: [0, 0.9, 6.4], look: [0, 0.78, 0], focus: 6.4, ap: 0.0002, clean: true },
};
const shot = SHOTS[new URLSearchParams(location.search).get('shot') || 'hero'];

// ------------------------------------------------------------ renderer / scene
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(shot.w, shot.h);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.VSMShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(BRAND.night);
scene.fog = new THREE.FogExp2(0x0e1636, 0.022);
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.16;

const camera = new THREE.PerspectiveCamera(shot.fov, shot.w / shot.h, 0.1, 400);
camera.position.set(...shot.pos);
camera.lookAt(...shot.look);

// ------------------------------------------------------------ helpers
let seed = 42;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const col = (h) => new THREE.Color(h);

function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function mesh(geo, mat, x = 0, y = 0, z = 0, cast = true, recv = true) {
  if (mat.userData && mat.userData.fur) return furGroup(geo, mat, x, y, z, cast, recv);
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = recv; return m;
}

// Felt: fibre-noise texture used as both colour and bump, plus fabric sheen
function feltTex(hex, fibres = 9000) {
  return canvasTex(512, 512, (c, w, h) => {
    const base = col(hex); c.fillStyle = '#' + base.getHexString(); c.fillRect(0, 0, w, h);
    const light = base.clone().lerp(col(0xffffff), 0.35).getStyle(), dark = base.clone().multiplyScalar(0.6).getStyle();
    for (let i = 0; i < fibres; i++) {
      const x = Math.random() * w, y = Math.random() * h, a = Math.random() * 6.28, l = 3 + Math.random() * 8;
      c.strokeStyle = Math.random() > 0.5 ? light : dark; c.globalAlpha = 0.05 + Math.random() * 0.16; c.lineWidth = 1 + Math.random();
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
    }
    c.globalAlpha = 1;
  });
}
function felt(hex, rep = 2, bump = 2.4, furLen = 0.0075) {
  const t = feltTex(hex); t.repeat.set(rep, rep);
  const m = new THREE.MeshPhysicalMaterial({
    map: t, bumpMap: t, bumpScale: bump, roughness: 1, metalness: 0,
    sheen: 1, sheenRoughness: 0.5, sheenColor: col(hex).lerp(col(0xffffff), 0.45),
  });
  m.userData = { fur: true, furLen, hex };
  return m;
}
// Real felt fuzz: stacked shells pushed out along the normal, each keeping fewer random fibres (alpha-tested noise).
const fiberNoise = (() => {
  const t = canvasTex(512, 512, (c, w, h) => { const im = c.createImageData(w, h); for (let i = 0; i < w * h; i++) { const v = Math.random() * 255; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; } c.putImageData(im, 0, 0); }, false);
  t.repeat.set(14, 14); t.minFilter = THREE.LinearMipmapLinearFilter; return t;
})();
const SHELLS = 12;
const shellMats = new Map();
function shellMat(base, i) {
  const key = base.userData.hex + '_' + base.userData.furLen + '_' + i;
  if (shellMats.has(key)) return shellMats.get(key);
  const tt = i / SHELLS, off = base.userData.furLen * tt;
  const m = new THREE.MeshStandardMaterial({ map: base.map, alphaMap: fiberNoise, alphaTest: 0.06 + tt * 0.8, alphaToCoverage: true, roughness: 1, metalness: 0,
    color: col(0xffffff).lerp(col(base.userData.hex), 0.0) });
  m.customProgramCacheKey = () => 'shell' + i;
  m.onBeforeCompile = (sh) => {
    sh.uniforms.shellOff = { value: off }; sh.uniforms.shellT = { value: tt };
    sh.vertexShader = 'uniform float shellOff;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normal * shellOff;');
    sh.fragmentShader = 'uniform float shellT;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= mix(0.62, 1.12, shellT);');
  };
  shellMats.set(key, m); return m;
}
function furGroup(geo, mat, x, y, z, cast, recv) {
  const g = new THREE.Group(); g.position.set(x, y, z);
  const base = new THREE.Mesh(geo, mat); base.castShadow = cast; base.receiveShadow = recv; g.add(base);
  for (let i = 1; i <= SHELLS; i++) { const sm = new THREE.Mesh(geo, shellMat(mat, i)); sm.receiveShadow = true; sm.castShadow = false; sm.userData.shell = true; g.add(sm); }
  return g;
}
const threadMat = (hex, emissive = 0) => new THREE.MeshStandardMaterial({ color: hex, roughness: 0.85, emissive: emissive ? hex : 0x000000, emissiveIntensity: emissive });
function lump(geo, amp, freq) {   // organic wobble so nothing is a perfect primitive
  const p = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const n = Math.sin(v.x * freq * 1.3 + 1.7) * Math.sin(v.y * freq * 1.1 + 0.4) * Math.sin(v.z * freq * 1.5 + 2.2) + 0.55 * Math.sin(v.x * freq * 3.3 + 3.3) * Math.sin(v.y * freq * 2.9 + 1.1) * Math.sin(v.z * freq * 3.7 + 0.7);
    v.multiplyScalar(1 + n * amp); p.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals(); return geo;
}
// Running stitches along a curve (instanced capsules)
function stitches(parent, curve, hex, len = 0.032, rad = 0.0055, emissive = 0) {
  const n = Math.max(3, Math.round(curve.getLength() / (len * 1.9)));
  const im = new THREE.InstancedMesh(new THREE.CapsuleGeometry(rad, len, 2, 6), threadMat(hex, emissive), n);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0), one = V(1, 1, 1);
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n;
    q.setFromUnitVectors(up, curve.getTangentAt(t).normalize());
    m.compose(curve.getPointAt(t), q, one); im.setMatrixAt(i, m);
  }
  im.castShadow = true; parent.add(im); return im;
}

// ------------------------------------------------------------ THIMBLE
function makeThimble(poseName) {
  const g = new THREE.Group();
  const cream = felt(BRAND.felt), cream2 = felt(0xd2b98c), indigo = felt(BRAND.body), red = felt(BRAND.human);
  const HC = V(0, 0.93, 0), HR = 0.36;
  const onHead = (x, y) => V(x, y, Math.sqrt(Math.max(0.001, HR * HR - x * x - (y - HC.y) ** 2)) * 0.985);

  // legs + shoes
  for (const s of [-1, 1]) {
    const leg = mesh(new THREE.CapsuleGeometry(0.072, 0.15, 6, 16), cream, s * 0.09, 0.17, 0); g.add(leg);
    const shoe = mesh(lump(new THREE.SphereGeometry(0.105, 32, 20), 0.03, 9), red, s * 0.095, 0.05, 0.045); shoe.scale.set(0.95, 0.55, 1.45); g.add(shoe);
    const toe = new THREE.CatmullRomCurve3([V(s * 0.095 - 0.07, 0.085, 0.14), V(s * 0.095, 0.105, 0.165), V(s * 0.095 + 0.07, 0.085, 0.14)]);
    stitches(g, toe, 0xf3e6c8, 0.022, 0.0045);
  }
  // knee patch (left leg from the viewer), stitched border
  { const p = mesh(new RoundedBoxGeometry(0.085, 0.085, 0.014, 2, 0.006), felt(0xd9a441), -0.09, 0.2, 0.066); g.add(p);
    const sq = [V(-.04, -.04, .008), V(.04, -.04, .008), V(.04, .04, .008), V(-.04, .04, .008), V(-.04, -.04, .008)].map(v => v.add(V(-0.09, 0.2, 0.066)));
    stitches(g, new THREE.CatmullRomCurve3(sq, false, 'catmullrom', 0.01), 0x3a2a16, 0.016, 0.0032); }

  // torso
  const torso = mesh(lump(new THREE.SphereGeometry(0.27, 48, 32), 0.025, 7), indigo, 0, 0.5, 0); torso.scale.set(1, 1.15, 0.92); g.add(torso);
  { // hem ring + placket + buttons
    const ring = []; for (let i = 0; i <= 48; i++) { const a = i / 48 * Math.PI * 2; ring.push(V(Math.cos(a) * 0.207, 0.325, Math.sin(a) * 0.19)); }
    stitches(g, new THREE.CatmullRomCurve3(ring, true), 0xf3e6c8, 0.026, 0.005);
    const zAt = (y) => 0.27 * 0.92 * Math.sqrt(Math.max(0.01, 1 - ((y - 0.5) / 0.3105) ** 2)) * 1.0;
    for (const y of [0.64, 0.53, 0.42]) {
      const b = mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.014, 20), new THREE.MeshStandardMaterial({ color: 0xf0e2c0, roughness: 0.35 }), 0, y, zAt(y) + 0.004);
      b.rotation.x = Math.PI / 2 - 0.1; g.add(b);
      for (const dx of [-0.007, 0.007]) for (const dy of [-0.007, 0.007]) { const hole = mesh(new THREE.CylinderGeometry(0.0035, 0.0035, 0.016, 6), new THREE.MeshStandardMaterial({ color: 0x20150c }), dx, y + dy, zAt(y) + 0.011, false, false); hole.rotation.x = Math.PI / 2; g.add(hole); }
    }
    const line = [0.7, 0.58, 0.46, 0.36].map(y => V(0, y, zAt(y) + 0.002));
    stitches(g, new THREE.CatmullRomCurve3(line), 0xf3e6c8, 0.02, 0.0042);
  }
  // arms (pivot at shoulder)
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(s * 0.255, 0.64, 0);
    sh.add(mesh(new THREE.CapsuleGeometry(0.052, 0.2, 6, 16), cream, 0, -0.14, 0));
    const cuff = mesh(new THREE.TorusGeometry(0.056, 0.013, 8, 24), red, 0, -0.205, 0); cuff.rotation.x = Math.PI / 2; sh.add(cuff);   // cuff
    const hand = mesh(lump(new THREE.SphereGeometry(0.068, 28, 20), 0.04, 8), cream, 0, -0.345, 0); hand.scale.set(1, 1.15, 0.8); sh.add(hand);
    for (const dx of [-0.012, 0.016]) sh.add(mesh(new THREE.CapsuleGeometry(0.003, 0.03, 2, 5), threadMat(0x3a2a16), dx, -0.385, 0.047, false, false));
    sh.add(mesh(new THREE.SphereGeometry(0.026, 14, 12), cream, -s * 0.062, -0.32, 0.01));    // thumb
    g.add(sh); arms.push(sh);
  }

  // head
  const head = new THREE.Group(); head.position.copy(HC); g.add(head);
  const skull = mesh(lump(new THREE.SphereGeometry(HR, 64, 48), 0.02, 6), cream, 0, 0, 0); skull.scale.set(1, 0.96, 0.97); head.add(skull);
  const P = (x, y) => onHead(x, y).sub(HC);   // local-to-head surface point
  // ears
  for (const s of [-1, 1]) { const e = mesh(lump(new THREE.SphereGeometry(0.07, 20, 16), 0.05, 9), s < 0 ? cream2 : cream2, s * 0.355, -0.01, -0.02); e.scale.set(0.45, 1, 0.9); head.add(e); }
  // cheeks
  for (const s of [-1, 1]) {
    const p = P(s * 0.215, 0.82); const d = mesh(new THREE.CircleGeometry(0.05, 28), red, p.x, p.y, p.z + 0.004, false, true);
    d.lookAt(p.x * 3, p.y * 3, p.z * 3); head.add(d);
  }
  // nose
  const nose = mesh(lump(new THREE.SphereGeometry(0.05, 24, 18), 0.05, 12), felt(0xcfa874), 0, -0.035, 0.352); nose.scale.set(1, 0.85, 1.1); head.add(nose);
  // eyes: left = ordinary sewn horn button (human), right = glowing lens button (AI)
  const hornM = new THREE.MeshStandardMaterial({ color: 0x120d0a, roughness: 0.22, metalness: 0.1 });
  const lids = [], brows = [];
  for (const s of [-1, 1]) {
    const p = P(s * 0.135, 0.965); const eye = new THREE.Group(); eye.position.set(p.x, p.y, p.z); eye.lookAt(p.x * 3, p.y * 3 + 0.4, p.z * 3);
    if (s < 0) {
      const prof = [[0, -0.012], [0.07, -0.012], [0.075, 0.004], [0.07, 0.016], [0.055, 0.019], [0.04, 0.012], [0.0, 0.009]].map(([r, y]) => new THREE.Vector2(r, y));
      const d = mesh(new THREE.LatheGeometry(prof, 56), new THREE.MeshPhysicalMaterial({ color: 0x1a110b, roughness: 0.2, clearcoat: 0.8, clearcoatRoughness: 0.15 }), 0, 0, 0.004); d.rotation.x = Math.PI / 2; eye.add(d);
      for (const [dx, dy] of [[-.02, -.02], [.02, -.02], [-.02, .02], [.02, .02]]) { const h = mesh(new THREE.CylinderGeometry(0.0055, 0.0055, 0.01, 8), new THREE.MeshStandardMaterial({ color: 0x000000 }), dx, dy, 0.02, false, false); h.rotation.x = Math.PI / 2; eye.add(h); }
      for (const a of [Math.PI / 4, -Math.PI / 4]) { const x = mesh(new THREE.CapsuleGeometry(0.0042, 0.09, 2, 6), threadMat(BRAND.human), 0, 0, 0.026, false, false); x.rotation.z = a; eye.add(x); }
    } else {
      const d = mesh(new THREE.CylinderGeometry(0.074, 0.074, 0.03, 40), new THREE.MeshStandardMaterial({ color: 0x9aa6b6, metalness: 1, roughness: 0.25 }), 0, 0, 0.004); d.rotation.x = Math.PI / 2; eye.add(d);
      const irisT = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#021018'; c.fillRect(0, 0, w, h); const g = c.createRadialGradient(128, 128, 10, 128, 128, 126); g.addColorStop(0, '#0a3a52'); g.addColorStop(0.55, '#2fb6ea'); g.addColorStop(0.85, '#7fe3ff'); g.addColorStop(1, '#0b3a50'); c.fillStyle = g; c.beginPath(); c.arc(128, 128, 126, 0, 7); c.fill();
      for (let i = 0; i < 160; i++) { const a = Math.random() * 6.283; c.strokeStyle = `rgba(${Math.random() > 0.5 ? '210,250,255' : '0,40,70'},${0.1 + Math.random() * 0.3})`; c.lineWidth = 1 + Math.random() * 2; c.beginPath(); c.moveTo(128 + Math.cos(a) * 34, 128 + Math.sin(a) * 34); c.lineTo(128 + Math.cos(a) * 118, 128 + Math.sin(a) * 118); c.stroke(); }
      c.strokeStyle = 'rgba(0,20,40,0.6)'; c.lineWidth = 3; for (const r of [60, 90, 112]) { c.beginPath(); c.arc(128, 128, r, 0, 7); c.stroke(); } });
      const lens = mesh(new THREE.CircleGeometry(0.056, 48), new THREE.MeshPhysicalMaterial({ color: 0x06202e, map: irisT, emissive: 0xffffff, emissiveMap: irisT, emissiveIntensity: 1.7, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03 }), 0, 0, 0.0195, false, false); eye.add(lens);
      const pup = mesh(new THREE.CircleGeometry(0.02, 24), new THREE.MeshBasicMaterial({ color: 0x00131c }), 0, 0, 0.0205, false, false); eye.add(pup);
      const ring = mesh(new THREE.TorusGeometry(0.058, 0.006, 10, 40), new THREE.MeshStandardMaterial({ color: 0xc6ced9, metalness: 1, roughness: 0.2 }), 0, 0, 0.02, false, false); eye.add(ring);
    }
    head.add(eye);
    // heavy felt eyelid for the deadpan stare
    const lid = mesh(lump(new THREE.SphereGeometry(0.088, 24, 16), 0.04, 10), cream, p.x, p.y + 0.052, p.z + 0.012); lid.scale.set(1.05, 0.46, 0.5); lid.lookAt(p.x * 3, (p.y + 0.052) * 3 + 0.4, p.z * 3); lid.rotateZ(s * 0.02); head.add(lid); lids.push({ m: lid, y0: lid.position.y, sy0: 0.46 });
    const brow = [V(p.x - s * 0.002 - 0.05, p.y + 0.115 - (s * 0.012), p.z + 0.012), V(p.x, p.y + 0.12, p.z + 0.016), V(p.x + 0.055, p.y + 0.11 + (s * 0.012), p.z + 0.008)];
    brow.forEach(v => { const q = v.clone().sub(V(0, 0, 0)); v.z = onHead(v.x, v.y + HC.y).z + 0.003; });
    const bg = new THREE.Group(); head.add(bg); brows.push(bg);
    stitches(bg, new THREE.CatmullRomCurve3(brow.map(v => v.clone())), 0x2a1a0e, 0.026, 0.0045);
  }
  // stitched mouth: upper lip is the original running stitch; opening it drops a lower lip and shows a dark felt cavity
  const mouthG = new THREE.Group(); head.add(mouthG);
  const MX = [-0.085, -0.04, 0.0, 0.04, 0.088], MY = [-0.162, -0.154, -0.152, -0.154, -0.162];
  const cavMat = new THREE.MeshStandardMaterial({ color: 0x1b0d08, roughness: 1, side: THREE.DoubleSide });
  function setMouth(o) {
    while (mouthG.children.length) { const c = mouthG.children.pop(); if (c.geometry) c.geometry.dispose(); }
    const surf = (x, y, dz) => { const v = P(x, y + HC.y); v.z += dz; return v; };
    const upper2 = new THREE.CatmullRomCurve3(MX.map((x, i) => V(x, MY[i], 0)));
    const ptsU = MX.map((x, i) => surf(x, MY[i], 0.004));
    stitches(mouthG, new THREE.CatmullRomCurve3(ptsU), 0x2a1a0e, 0.026, 0.0062);
    for (const p of [ptsU[0], ptsU[4]]) mouthG.add(mesh(new THREE.CapsuleGeometry(0.0045, 0.03, 2, 6), threadMat(0x2a1a0e), p.x, p.y, p.z, false, false));
    if (o < 0.04) return;
    const HW = 0.062, yU = (x) => -0.152 - 1.4 * x * x, yL = (x) => yU(x) - o * 0.05 * Math.pow(Math.max(0, 1 - (x / HW) ** 2), 0.6);
    const N = 30, R = 4, pos = [], idx = [];
    for (let r = 0; r <= R; r++) for (let i = 0; i <= N; i++) {
      const x = -HW + 2 * HW * i / N, k = r / R, v = surf(x, yU(x) + (yL(x) - yU(x)) * k, 0.009);
      pos.push(v.x, v.y, v.z);
    }
    for (let r = 0; r < R; r++) for (let i = 0; i < N; i++) { const a = r * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; idx.push(a, c, b, b, c, d); }
    const gm = new THREE.BufferGeometry(); gm.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gm.setIndex(idx); gm.computeVertexNormals();
    const cav = new THREE.Mesh(gm, cavMat); cav.receiveShadow = false; mouthG.add(cav);
    const lp = []; for (let i = 0; i <= 12; i++) { const x = -HW + 2 * HW * i / 12; lp.push(surf(x, yL(x), 0.011)); }
    stitches(mouthG, new THREE.CatmullRomCurve3(lp), 0x2a1a0e, 0.022, 0.006);
  }
  setMouth(0);
  // side seam (running stitches), viewer's right
  { const phi = 1.08, pts = []; for (let lat = -0.85; lat <= 1.2; lat += 0.08) pts.push(V(Math.cos(lat) * Math.sin(phi), Math.sin(lat) * 0.96, Math.cos(lat) * Math.cos(phi)).multiplyScalar(HR * 1.012));
    stitches(head, new THREE.CatmullRomCurve3(pts), BRAND.human, 0.034, 0.0058);
    const phi2 = 1.0; const pts2 = pts.map(v => v.clone());
    // cross-stitches over the seam
    const cs = new THREE.CatmullRomCurve3(pts2); const n = Math.round(cs.getLength() / 0.05);
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, p = cs.getPointAt(t), tg = cs.getTangentAt(t), nrm = p.clone().normalize(); const side = tg.clone().cross(nrm).normalize();
      const x = mesh(new THREE.CapsuleGeometry(0.0042, 0.05, 2, 6), threadMat(BRAND.human), p.x, p.y, p.z, false, false);
      x.quaternion.setFromUnitVectors(V(0, 1, 0), side.add(tg.clone().multiplyScalar(0.25)).normalize()); head.add(x); } }
  // yarn tuft: looping strands (vermilion/cream, one electric-blue strand)
  { const yarnTex = canvasTex(64, 16, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 3; for (let i = -h; i < w; i += 8) { c.beginPath(); c.moveTo(i, h); c.lineTo(i + h, 0); c.stroke(); } });
    yarnTex.repeat.set(16, 1);
    const cols = [BRAND.human, BRAND.human, BRAND.human, 0xf0dcb0, 0xd9a441];
    const plyTube = (curve, hex, emissive = 0, rad = 0.0052) => {
      const frames = curve.computeFrenetFrames(60, false), len = curve.getLength(), turns = len / 0.018;
      const grp = new THREE.Group();
      const mat = new THREE.MeshPhysicalMaterial({ color: hex, map: yarnTex, bumpMap: yarnTex, bumpScale: 1.5, roughness: 0.95, sheen: 1, sheenRoughness: 0.6, sheenColor: col(hex).lerp(col(0xffffff), 0.4), emissive: emissive ? hex : 0x000000, emissiveIntensity: emissive });
      for (let k = 0; k < 3; k++) {
        const pts = []; for (let i = 0; i <= 60; i++) { const t = i / 60, ph = t * turns * 6.283 + k * 2.094, pt = curve.getPoint(t), N = frames.normals[i], B = frames.binormals[i]; pts.push(pt.clone().addScaledVector(N, Math.cos(ph) * rad * 0.85).addScaledVector(B, Math.sin(ph) * rad * 0.85)); }
        grp.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, rad, 6), mat, 0, 0, 0));
      }
      return grp;
    };
    for (let i = 0; i < 30; i++) {
      const th = rnd() * 6.283, ph = rnd() * 0.62, dir = V(Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th));
      const base = dir.clone().multiplyScalar(HR * 0.95), tang = V(-Math.sin(th), 0, Math.cos(th)), lh = 0.07 + rnd() * 0.1;
      const pts = [base, base.clone().add(dir.clone().multiplyScalar(lh * 0.5)), base.clone().add(dir.clone().multiplyScalar(lh)).add(tang.clone().multiplyScalar(0.08 + rnd() * 0.07)),
        base.clone().add(dir.clone().multiplyScalar(lh * 0.6)).add(tang.clone().multiplyScalar(0.16 + rnd() * 0.08)), base.clone().add(dir.clone().multiplyScalar(lh * 0.25 + 0.01)).add(tang.clone().multiplyScalar(0.1))];
      head.add(plyTube(new THREE.CatmullRomCurve3(pts), cols[i % cols.length]));
    }
    const bm = new THREE.MeshStandardMaterial({ color: BRAND.ai, emissive: BRAND.ai, emissiveIntensity: 0.9, map: yarnTex, roughness: 0.8 });
    const bp = [V(-0.05, 0.33, -0.05), V(-0.1, 0.44, -0.08), V(-0.17, 0.46, -0.04), V(-0.18, 0.4, 0.02)];
    head.add(plyTube(new THREE.CatmullRomCurve3(bp), BRAND.ai, 0.9)); }

  // poses
  const POSE = { idle: { a: [0.07, -0.07], hy: 0, tilt: 0.04 }, sheet: { a: [0.5, -0.5], hy: 0, tilt: 0 } }[poseName] || { a: [0.07, -0.07], hy: 0, tilt: 0 };
  arms[0].rotation.z = -POSE.a[0] * -1 * -1; arms[0].rotation.z = POSE.a[0]; arms[1].rotation.z = POSE.a[1];
  head.rotation.z = POSE.tilt; head.rotation.y = POSE.hy;
  g.userData = { head, arms, lids, brows, setMouth };
  g.traverse(o => { if ((o.isMesh || o.isInstancedMesh) && !o.userData.shell) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}

// ------------------------------------------------------------ WORLD
const world = new THREE.Group(); scene.add(world);

// cutting-mat table (the "ground")
const matTex = canvasTex(1024, 1024, (c, w, h) => {
  c.fillStyle = '#1b2236'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 6000; i++) { c.fillStyle = `rgba(${Math.random() > 0.5 ? '255,235,200' : '0,0,10'},${Math.random() * 0.025})`; c.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 6, 2 + Math.random() * 6); }
  c.strokeStyle = 'rgba(233,216,184,0.16)'; c.lineWidth = 2;
  for (let i = 0; i <= 1024; i += 64) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); }
  c.strokeStyle = 'rgba(233,216,184,0.42)'; c.lineWidth = 4;
  for (let i = 0; i <= 1024; i += 256) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); }
  c.strokeStyle = 'rgba(233,216,184,0.2)'; c.lineWidth = 2; c.setLineDash([10, 10]);
  for (let a = 0; a < 2; a++) { c.beginPath(); c.moveTo(0, a ? h : 0); c.lineTo(w, a ? 0 : h); c.stroke(); }
});
matTex.repeat.set(36, 40);
const matBump = canvasTex(1024, 1024, (c, w, h) => { c.fillStyle = '#808080'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 420; i++) { c.strokeStyle = `rgba(${Math.random() > 0.5 ? 255 : 0},${Math.random() > 0.5 ? 255 : 0},${Math.random() > 0.5 ? 255 : 0},${0.05 + Math.random() * 0.2})`.replace(/rgba\((\d+),(\d+),(\d+)/, (m, a) => `rgba(${a},${a},${a}`); c.lineWidth = 1; const x = Math.random() * w, y = Math.random() * h, a = Math.random() * 6.28, l = 20 + Math.random() * 160; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); }
  c.strokeStyle = 'rgba(0,0,0,0.5)'; c.lineWidth = 2; for (let i = 0; i <= 1024; i += 64) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); } }, false);
matBump.repeat.set(36, 40);
const floor = mesh(new THREE.PlaneGeometry(288, 320), new THREE.MeshPhysicalMaterial({ map: matTex, bumpMap: matBump, bumpScale: 1.4, roughness: 0.6, metalness: 0, clearcoat: 0.18, clearcoatRoughness: 0.5 }), 0, 0, -140, false, true);
floor.rotation.x = -Math.PI / 2; world.add(floor);

// boxwood ruler = the runway. Thimble stands on its zero mark.
const RW = 2.0, RL = 96;
world.add(mesh(new RoundedBoxGeometry(RW, 0.12, RL, 2, 0.02), new THREE.MeshPhysicalMaterial({ color: BRAND.ruler, roughness: 0.4, clearcoat: 0.5, clearcoatRoughness: 0.3 }), 0, 0.06, -RL / 2 + 6));
{ const t = canvasTex(128, 1024, (c, w, h) => {
    c.fillStyle = '#e8d197'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 160; i++) { c.strokeStyle = `rgba(120,80,30,${Math.random() * 0.12})`; c.lineWidth = 1; c.beginPath(); c.moveTo(Math.random() * w, 0); c.lineTo(Math.random() * w, h); c.stroke(); }
    c.fillStyle = '#3a2a16';
    for (let i = 0; i < 64; i++) { const y = i * 16, len = i % 8 === 0 ? 52 : i % 4 === 0 ? 36 : 20; c.fillRect(0, y, len, 3); }
  }); t.repeat.set(1, RL / 8);
  const top = mesh(new THREE.PlaneGeometry(RW, RL), new THREE.MeshPhysicalMaterial({ map: t, bumpMap: t, bumpScale: 1.6, roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.25 }), 0, 0.1205, -RL / 2 + 6, false, true); top.rotation.x = -Math.PI / 2; world.add(top);
  for (let k = 0; k < 9; k++) {
    const nt = canvasTex(256, 128, (c, w, h) => { c.fillStyle = 'rgba(0,0,0,0)'; c.clearRect(0, 0, w, h); c.fillStyle = '#3a2a16'; c.font = '900 96px Georgia'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(k * 10), w / 2, h / 2); });
    const n = mesh(new THREE.PlaneGeometry(0.9, 0.45), new THREE.MeshStandardMaterial({ map: nt, transparent: true, roughness: 0.6 }), 0.1, 0.123, 1.0 - k * 10, false, true); n.rotation.x = -Math.PI / 2; world.add(n);
  } }

// cardboard city: two receding walls of corrugated boxes with lit windows
const bTex = [];
for (let v = 0; v < 4; v++) {
  const draw = (emissive) => canvasTex(256, 512, (c, w, h) => {
    if (emissive) { c.fillStyle = '#000'; c.fillRect(0, 0, w, h); } else {
      const t = 0.85 + Math.random() * 0.3; c.fillStyle = `rgb(${185 * t | 0},${134 * t | 0},${80 * t | 0})`; c.fillRect(0, 0, w, h);
      for (let x = 0; x < w; x += 6) { c.fillStyle = `rgba(60,30,5,${0.06 + Math.random() * 0.06})`; c.fillRect(x, 0, 3, h); }
      for (let i = 0; i < 1500; i++) { c.fillStyle = `rgba(${Math.random() > 0.5 ? '255,230,180' : '60,30,5'},${Math.random() * 0.08})`; c.fillRect(Math.random() * w, Math.random() * h, 2, 6); }
      c.fillStyle = 'rgba(233,216,184,0.55)'; c.fillRect(0, h * (0.28 + Math.random() * 0.4), w, 14);   // packing tape band
    }
    const cols = 4, rows = 9;
    for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) {
      const x = 22 + q * 58, y = 28 + r * 52, lit = Math.random() > 0.55;
      if (emissive) { if (lit) { c.fillStyle = Math.random() > 0.2 ? '#ffb347' : '#ffe2a8'; c.fillRect(x, y, 34, 30); } }
      else { c.fillStyle = lit ? '#ffcf86' : '#2a1608'; c.fillRect(x, y, 34, 30); c.strokeStyle = '#5a3a1a'; c.lineWidth = 3; c.strokeRect(x, y, 34, 30); }
    }
  });
  bTex.push({ map: draw(false), em: draw(true) });
}
for (const s of [-1, 1]) {
  let z = -3;
  while (z > -78) {
    const depth = -z, w = 2 + rnd() * 2.4, d = 2 + rnd() * 2.4, h = (3 + rnd() * 6) * (1 + depth / 45);
    const x = s * (8 + rnd() * 5 + depth * 0.04), tx = bTex[Math.floor(rnd() * 4)];
    const m = new THREE.MeshStandardMaterial({ map: tx.map, bumpMap: tx.map, bumpScale: 1.2, emissiveMap: tx.em, emissive: 0xffffff, emissiveIntensity: 1.5, roughness: 0.95 });
    const b = mesh(new RoundedBoxGeometry(w, h, d, 3, 0.1), m, x, h / 2, z); b.rotation.y = (rnd() - 0.5) * 0.25; world.add(b);
    for (const fl of [-1, 1]) { const flap = mesh(new RoundedBoxGeometry(w * 0.5, 0.05, d * 0.9, 1, 0.02), new THREE.MeshStandardMaterial({ color: 0xa87a45, roughness: 1 }), x + fl * w * 0.26, h + 0.02, z); flap.rotation.set(0, b.rotation.y, fl * 0.5); world.add(flap); }
    z -= 3 + rnd() * 2.8;
  }
}
// handmade clutter on the mat: sewing pins with glass-bead heads, giant buttons, felt scraps
{ const steel = new THREE.MeshStandardMaterial({ color: 0xdfe3ea, metalness: 1, roughness: 0.18 });
  const beads = [0xe4572e, 0xf0b429, 0x4cc9ff, 0xf7f0e0, 0xd8456b];
  for (let i = 0; i < 9; i++) {
    const side = i % 2 ? 1 : -1, x = side * (2.6 + rnd() * 4.5), z = 1.5 - rnd() * 26, tilt = (rnd() - 0.5) * 0.5, H = 2.2 + rnd() * 1.4;
    const pin = new THREE.Group(); pin.position.set(x, -0.15, z); pin.rotation.set(tilt, rnd() * 6, (rnd() - 0.5) * 0.5);
    pin.add(mesh(new THREE.CylinderGeometry(0.028, 0.028, H, 10), steel, 0, H / 2, 0));
    pin.add(mesh(new THREE.SphereGeometry(0.15, 28, 20), new THREE.MeshPhysicalMaterial({ color: beads[i % beads.length], roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05, metalness: 0 }), 0, H + 0.1, 0));
    world.add(pin);
  }
  const bcols = [0xf0e2c0, 0xd9a441, 0x2f7f8f, 0xe4572e, 0x23407a];
  for (let i = 0; i < 8; i++) {
    const side = i % 2 ? 1 : -1, x = side * (3.2 + rnd() * 4), z = 3 - rnd() * 22, c = bcols[i % bcols.length], R = 0.55 + rnd() * 0.35;
    const prof = [[0, 0], [R, 0], [R * 1.02, 0.06], [R * 0.96, 0.16], [R * 0.78, 0.2], [R * 0.6, 0.15], [0, 0.12]].map(([r, y]) => new THREE.Vector2(r, y));
    const b = new THREE.Group(); b.position.set(x, 0, z); b.rotation.y = rnd() * 6;
    b.add(mesh(new THREE.LatheGeometry(prof, 48), new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.28, clearcoat: 0.7, clearcoatRoughness: 0.2 }), 0, 0, 0));
    for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) b.add(mesh(new THREE.CylinderGeometry(R * 0.09, R * 0.09, 0.05, 14), new THREE.MeshStandardMaterial({ color: 0x0a0806, roughness: 0.8 }), dx * R * 0.2, 0.135, dz * R * 0.2, false, true));
    for (const a of [Math.PI / 4, -Math.PI / 4]) { const th = mesh(new THREE.CapsuleGeometry(R * 0.022, R * 0.62, 2, 6), threadMat(i % 2 ? BRAND.human : 0xf3e6c8), 0, 0.16, 0, false, true); th.rotation.set(Math.PI / 2, 0, a); b.add(th); }
    world.add(b);
  }
  const scrapCols = [0x2c4a8a, 0xe4572e, 0xd9a441, 0x2f7f8f];
  for (let i = 0; i < 5; i++) {
    const side = i % 2 ? 1 : -1, sc = mesh(new RoundedBoxGeometry(1.5 + rnd(), 0.05, 1.1 + rnd() * 0.8, 2, 0.02), felt(scrapCols[i % 4], 1.2, 2.4, 0.01), side * (3 + rnd() * 3.5), 0.03, -rnd() * 20 + 2);
    sc.rotation.y = rnd() * 6; world.add(sc);
  } }

// folded-paper mountains against a horizon glow
{ const gl = canvasTex(16, 128, (c, w, h) => { const g = c.createLinearGradient(0, h, 0, 0); g.addColorStop(0, 'rgba(255,150,70,0.95)'); g.addColorStop(0.18, 'rgba(255,120,55,0.45)'); g.addColorStop(0.5, 'rgba(120,70,90,0.12)'); g.addColorStop(1, 'rgba(20,30,80,0)'); c.fillStyle = g; c.fillRect(0, 0, w, h); });
  const glow = mesh(new THREE.PlaneGeometry(340, 36), new THREE.MeshBasicMaterial({ map: gl, transparent: true, depthWrite: false, fog: false }), 0, 13, -160, false, false); world.add(glow);
  for (let layer = 0; layer < 2; layer++) for (let i = 0; i < 22; i++) {
    const far = layer === 0, x = -150 + i * 14 + (rnd() - 0.5) * 8, h = (far ? 10 : 6) + rnd() * (far ? 18 : 12), r = 7 + rnd() * 9, z = far ? -135 - rnd() * 10 : -105 - rnd() * 15;
    const m = mesh(new THREE.ConeGeometry(r, h, 5, 1), new THREE.MeshStandardMaterial({ color: far ? 0x1d2750 : 0x0c1126, flatShading: true, roughness: 1, emissive: far ? 0x0a1030 : 0x000000 }), x, h / 2 - 0.5, z, false, false); m.rotation.y = rnd() * 3; world.add(m);
  } }

// the monolith spool (blue thread = AI) and the needle (red thread = the human maker)
const spool = new THREE.Group(); spool.position.set(-2.7, 0, -15); spool.scale.setScalar(1.5); world.add(spool);
{ const wound = canvasTex(256, 256, (c, w, h) => { for (let y = 0; y < h; y += 3) { c.fillStyle = `hsl(${196 + Math.random() * 8},90%,${48 + Math.random() * 14}%)`; c.fillRect(0, y, w, 3); } c.fillStyle = 'rgba(0,0,0,0.18)'; for (let x = 0; x < w; x += 4) c.fillRect(x, 0, 1, h); });
  wound.repeat.set(3, 2);
  const barrel = mesh(new THREE.CylinderGeometry(1.0, 1.0, 5.2, 56), new THREE.MeshStandardMaterial({ map: wound, emissiveMap: wound, emissive: 0x2f9fd0, emissiveIntensity: 0.2, roughness: 0.9 }), 0, 2.8, 0); spool.add(barrel);
  const wood = new THREE.MeshStandardMaterial({ color: 0xb98650, roughness: 0.7 });
  for (const y of [0.2, 5.4]) spool.add(mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.32, 56), wood, 0, y, 0)); }
const needle = new THREE.Group(); needle.position.set(2.9, -0.4, -15); needle.rotation.set(0.0, 0, -0.06); world.add(needle);
{ const steel = new THREE.MeshStandardMaterial({ color: 0xd4d9e1, metalness: 1, roughness: 0.2 });
  needle.add(mesh(new THREE.CylinderGeometry(0.1, 0.1, 14, 20), steel, 0, 7, 0));
  const tip = mesh(new THREE.ConeGeometry(0.1, 0.6, 20), steel, 0, -0.3, 0); tip.rotation.x = Math.PI; needle.add(tip);
  const eye = mesh(new THREE.TorusGeometry(0.2, 0.045, 10, 32), steel, 0, 13.2, 0); eye.scale.set(0.6, 1.5, 1); needle.add(eye); needle.userData.eye = eye; }
needle.updateMatrixWorld(true);

// threads laid across the table
let blueMat = null;
{ const t = (a) => new THREE.CatmullRomCurve3(a);
  const blue = t([V(-1.8, 1.4, -14.6), V(-1.6, 0.3, -13.0), V(-1.5, 0.05, -10.0), V(-1.2, 0.05, -6.5), V(-0.8, 0.14, -3.6), V(-0.4, 0.2, -1.8), V(-0.13, 0.75, -0.55), V(0, 0.98, -0.37)]);
  blueMat = new THREE.MeshStandardMaterial({ color: BRAND.ai, emissive: BRAND.ai, emissiveIntensity: 2.6, roughness: 0.6 });
  world.add(mesh(new THREE.TubeGeometry(blue, 200, 0.034, 8), blueMat, 0, 0.0, 0, false, false));
  const eyeW = needle.localToWorld(V(0, 13.2, 0));
  const red = t([eyeW.clone().add(V(0.0, 0.0, 0.05)), V(eyeW.x - 0.4, 9, -14.6), V(2.6, 4.5, -12.5), V(2.2, 1.2, -9.5), V(1.7, 0.14, -6.0), V(1.1, 0.14, -3.0), V(0.55, 0.14, -1.3), V(0.32, 0.14, -0.6)]);
  world.add(mesh(new THREE.TubeGeometry(red, 200, 0.05, 8), threadMat(BRAND.human, 0.5), 0, 0, 0, false, false)); }

// the lamp: the "sun" of this world
const L = V(9, 11.5, -15.5), AIM = V(0, 0.6, 0);
{ const lamp = new THREE.Group(); lamp.position.copy(L); world.add(lamp);
  const dir = AIM.clone().sub(L).normalize();
  const shade = mesh(new THREE.ConeGeometry(2.4, 2.2, 40, 1, true), new THREE.MeshStandardMaterial({ color: 0x1b1b22, metalness: 0.8, roughness: 0.35, side: THREE.DoubleSide, emissive: 0xff9a40, emissiveIntensity: 0.15 }), 0, 0, 0, false, false);
  const holder = new THREE.Group(); holder.add(shade); 
  holder.quaternion.setFromUnitVectors(V(0, -1, 0), dir); lamp.add(holder);
  lamp.add(mesh(new THREE.SphereGeometry(0.7, 28, 20), new THREE.MeshBasicMaterial({ color: col(0xffd9a0).multiplyScalar(7), fog: false }), 0, 0, 0, false, false));   // cone apex up, opening toward the table
  const arm = new THREE.CatmullRomCurve3([V(0, 1.2, 0).applyQuaternion(holder.quaternion), V(3, 6, -2), V(9, 14, -6), V(18, 22, -2)]);
  lamp.add(mesh(new THREE.TubeGeometry(arm, 30, 0.18, 10), new THREE.MeshStandardMaterial({ color: 0x1b1b22, metalness: 0.8, roughness: 0.4 }), 0, 0, 0, false, false)); }

// ------------------------------------------------------------ the maker's hand (casts shadow only, never seen)
let handGroup = null, handInner = null, handOn = false;
const handState = { x: -2.3, z: 2.3, k: 0.5, spin: 0, scale: 1.0 };
function placeHand() {
  const Pc = V(handState.x, 0, handState.z), H = L.clone().lerp(Pc, handState.k);
  handGroup.position.copy(H);
  const z = L.clone().sub(H).normalize(), x = V(0, 1, 0).cross(z).normalize(), y = z.clone().cross(x);   // z: toward lamp (palm faces it); y: the in-plane axis the floor shadow stretches along
  handGroup.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
  const el = Math.abs(z.y);                                                                               // sin(light elevation): squash y so the stretched shadow looks undistorted
  handGroup.scale.set(handState.scale, handState.scale * el, handState.scale);
  handInner.rotation.z = handState.spin;
}
if (shot.hand) {
  handGroup = new THREE.Group(); handInner = new THREE.Group(); handGroup.add(handInner);
  const ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
  const add = (geo, x, y, z, rz = 0) => { const m = new THREE.Mesh(geo, ghost); m.position.set(x, y, z); m.rotation.z = rz; m.castShadow = true; handInner.add(m); return m; };
  add(new RoundedBoxGeometry(0.78, 0.8, 0.16, 3, 0.07), 0, 0, 0);                              // palm
  [[-0.3, 0.56, 0.68], [-0.1, 0.83, 0.88], [0.1, 0.83, 0.82], [0.3, 0.56, 0.6]].forEach(([fx, ang, len], i) => {  // fingers fan out (+Y)
    const a = (i - 1.5) * -0.2, f = add(new THREE.CapsuleGeometry(0.075, len, 4, 10), 0, 0, 0); f.position.set(fx + Math.sin(-a) * len / 2 * 0.0, 0.4 + Math.cos(a) * (len / 2 + 0.05), 0); f.position.x = fx - Math.sin(a) * (len / 2 + 0.05); f.rotation.z = a; });
  const th = add(new THREE.CapsuleGeometry(0.085, 0.5, 4, 10), -0.55, 0.0, 0); th.rotation.z = -0.95; th.position.set(-0.56, 0.02, 0);   // thumb
  add(new RoundedBoxGeometry(0.5, 1.6, 0.2, 3, 0.09), 0, -1.1, 0);                              // wrist + forearm
  handGroup.visible = false; world.add(handGroup); placeHand();
}

// ------------------------------------------------------------ Thimble
const thimble = makeThimble(shot.clean ? 'sheet' : 'idle');
thimble.position.set(0, 0.12, 0);
world.add(thimble);

// ------------------------------------------------------------ lights
// 1) the lamp: a warm spot with a stage-pool falloff
const key = new THREE.SpotLight(0xffb467, 1700, 0, 0.36, 0.85, 2);
key.position.copy(L); key.target.position.copy(AIM);
key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.00025; key.shadow.normalBias = 0.04;
key.shadow.camera.near = 3; key.shadow.camera.far = 60; key.shadow.radius = 4;
scene.add(key, key.target);
// 2) soft warm bounce from the viewer's side (a kraft card, just off camera)
const bounce = new THREE.DirectionalLight(0xffd7a8, 0.55); bounce.position.set(-5, 3, 9); scene.add(bounce);
// 3) cold rim from the spool
const rim = new THREE.PointLight(BRAND.ai, 30, 12, 2); rim.position.set(-2.4, 1.4, -2.6); scene.add(rim);
const spoolGlow = new THREE.PointLight(BRAND.ai, 12, 16, 2); spoolGlow.position.set(-2.7, 3.5, -10.2); scene.add(spoolGlow);
// 4) night ambient: cool above, warm-brown from the table
const hemi = new THREE.HemisphereLight(0x3b4c8f, 0x2a1608, 0.55); scene.add(hemi);

// haze: lamp cone + dust motes (hidden during the depth pass so DoF stays clean)
const conePieces = [];
{ const len = AIM.distanceTo(L), r = Math.tan(0.36) * len * 0.95;
  const g = new THREE.ConeGeometry(r, len, 64, 1, true); g.translate(0, -len / 2, 0);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: { len: { value: len }, c: { value: col(0xffb467) } },
    vertexShader: 'varying vec3 vN; varying vec3 vV; varying float vA; uniform float len; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); vA = -position.y/len; gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'varying vec3 vN; varying vec3 vV; varying float vA; uniform vec3 c; void main(){ float f = pow(abs(dot(normalize(vN), normalize(vV))), 1.6); float a = f * pow(1.0 - vA, 1.2) * (1.0 - smoothstep(0.86, 1.0, vA)) * 0.12; gl_FragColor = vec4(c*a, a); }' });
  const cone = new THREE.Mesh(g, m); cone.position.copy(L); cone.quaternion.setFromUnitVectors(V(0, -1, 0), AIM.clone().sub(L).normalize()); cone.frustumCulled = false; scene.add(cone); conePieces.push(cone);
  const N = 700, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { pos[i * 3] = (Math.random() - 0.5) * 14; pos[i * 3 + 1] = Math.random() * 9; pos[i * 3 + 2] = -12 + Math.random() * 22; }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dot = canvasTex(32, 32, (c, w, h) => { const g2 = c.createRadialGradient(16, 16, 0, 16, 16, 16); g2.addColorStop(0, 'rgba(255,230,190,1)'); g2.addColorStop(1, 'rgba(255,230,190,0)'); c.fillStyle = g2; c.fillRect(0, 0, 32, 32); });
  const pts = new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.06, map: dot, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true, fog: false }));
  scene.add(pts); conePieces.push(pts); }

// character-sheet variant: seamless kraft studio, three views
if (shot.clean) {
  world.visible = false; conePieces.forEach(o => o.visible = false); scene.fog = null; scene.background = col(0xa8845a);
  key.intensity = 0; rim.intensity = 0; spoolGlow.intensity = 0; bounce.intensity = 0.3; hemi.intensity = 0.25; scene.environmentIntensity = 0.3; renderer.toneMappingExposure = 0.85;
  const sun = new THREE.DirectionalLight(0xfff0d8, 1.5); sun.position.set(-4, 6, 5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 4, bottom: -2, near: 1, far: 20 }); sun.shadow.bias = -0.0004; scene.add(sun);
  const back = mesh(new THREE.PlaneGeometry(40, 20), new THREE.MeshStandardMaterial({ color: 0xb08a5c, roughness: 1 }), 0, 4, -3, false, true); scene.add(back);
  const fl = mesh(new THREE.PlaneGeometry(40, 20), new THREE.MeshStandardMaterial({ color: 0x9d7a50, roughness: 1 }), 0, 0, 5, false, true); fl.rotation.x = -Math.PI / 2; scene.add(fl);
  thimble.visible = false;
  [[-2.0, -Math.PI * 0.46], [0, 0], [2.0, Math.PI]].forEach(([x, r]) => { const t = makeThimble('sheet'); t.position.x = x; t.rotation.y = r; scene.add(t); });
  bounce.position.set(4, 2, 8);
}

// ------------------------------------------------------------ post: depth of field → bloom → grain → vignette
const msaa = new THREE.WebGLRenderTarget(shot.w, shot.h, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, msaa);
composer.setSize(shot.w, shot.h);
composer.addPass(new RenderPass(scene, camera));
const gtao = new GTAOPass(scene, camera, shot.w, shot.h);
gtao.output = GTAOPass.OUTPUT.Default; gtao.blendIntensity = shot.clean ? 0.9 : 1.0;
gtao.updateGtaoMaterial({ radius: 0.28, distanceExponent: 1.4, thickness: 1.2, scale: 1.2, samples: 16, distanceFallOff: 1.0, screenSpaceRadius: false });
gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 5, radiusExponent: 1, rings: 2, samples: 16 });
const gtaoRender = gtao.render.bind(gtao);
gtao.render = (...a) => { conePieces.forEach(o => o.visible = false); if (handGroup) handGroup.visible = false; gtaoRender(...a); conePieces.forEach(o => o.visible = !shot.clean); if (handGroup) handGroup.visible = handOn; };
composer.addPass(gtao);
const bokeh = new BokehPass(scene, camera, { focus: shot.focus, aperture: shot.ap, maxblur: 0.012 });
const bokehRender = bokeh.render.bind(bokeh);
bokeh.render = (...a) => { conePieces.forEach(o => o.visible = false); if (handGroup) handGroup.visible = false; bokehRender(...a); conePieces.forEach(o => o.visible = !shot.clean); if (handGroup) handGroup.visible = handOn; };
composer.addPass(bokeh);
composer.addPass(new UnrealBloomPass(new THREE.Vector2(shot.w, shot.h), shot.clean ? 0.08 : 0.38, 0.75, 0.82));
composer.addPass(new FilmPass(shot.clean ? 0.08 : 0.2, false));
composer.addPass(new ShaderPass({
  uniforms: { tDiffuse: { value: null }, strength: { value: shot.clean ? 0.2 : 0.62 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float strength; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); vec2 p = vUv - 0.5; float v = smoothstep(0.9, 0.2, length(p * vec2(1.0, 0.85)));
    vec2 d = p * 0.0005 * length(p) * 6.0; c.r = texture2D(tDiffuse, vUv + d).r; c.b = texture2D(tDiffuse, vUv - d).b;
    c.rgb *= mix(1.0 - strength, 1.0, v); gl_FragColor = c; }`,
}));
composer.addPass(new OutputPass());
// ------------------------------------------------------------ animation API (used by the reel renderer)
const REEL = new URLSearchParams(location.search).get('reel');
const dust = conePieces[1];
const key0 = key.intensity;
window.setState = (c = {}) => {
  if (c.cam) {
    const k = c.cam; camera.position.set(...k.pos); camera.up.set(0, 1, 0); camera.lookAt(...k.look);
    if (k.roll) camera.rotateZ(k.roll);
    if (k.fov) { camera.fov = k.fov; camera.updateProjectionMatrix(); }
    if (k.focus != null) bokeh.uniforms.focus.value = k.focus;
    if (k.ap != null) bokeh.uniforms.aperture.value = k.ap;
  }
  const th = c.th || {}, u = thimble.userData;
  if (th.pos) thimble.position.set(...th.pos);
  if (th.rotY != null) thimble.rotation.y = th.rotY;
  if (th.head) { u.head.rotation.x = th.head[0]; u.head.rotation.y = th.head[1]; u.head.rotation.z = th.head[2]; }
  if (th.arms) { u.arms[0].rotation.z = th.arms[0]; u.arms[1].rotation.z = th.arms[1]; if (th.armsX) { u.arms[0].rotation.x = th.armsX[0]; u.arms[1].rotation.x = th.armsX[1]; } }
  if (th.blink != null) u.lids.forEach(l => { l.m.position.y = l.y0 - 0.052 * th.blink; l.m.scale.y = l.sy0 + 0.5 * th.blink; });
  if (th.brow) u.brows.forEach((b, i) => { b.position.y = th.brow[i] * 0.02; b.rotation.z = (i ? -1 : 1) * (th.browTilt || 0); });
  if (th.mouth != null) u.setMouth(th.mouth);
  if (th.squash != null) thimble.scale.set(1 + th.squash * 0.5, 1 - th.squash, 1 + th.squash * 0.5);
  if (c.hand && handGroup) { handOn = !!c.hand.on; Object.assign(handState, c.hand); placeHand(); handGroup.visible = handOn; }
  if (c.t != null) { dust.rotation.y = c.t * 0.015; dust.position.y = Math.sin(c.t * 0.4) * 0.15; key.intensity = key0 * (1 + 0.012 * Math.sin(c.t * 5.3)); }
  if (c.pulse != null) { spoolGlow.intensity = 12 * (1 + 0.6 * c.pulse); if (blueMat) blueMat.emissiveIntensity = 2.6 * (1 + 0.5 * c.pulse); }
  if (c.exposure != null) renderer.toneMappingExposure = c.exposure;
};
window.renderFrame = () => { composer.render(); return true; };
if (REEL) { window.__ready = true; }
else { if (new URLSearchParams(location.search).get('raw')) renderer.render(scene, camera); else composer.render(); window.__ready = true; }
