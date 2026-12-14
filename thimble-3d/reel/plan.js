// Builds the shot plan: quantised "stop-motion on twos" states from the VO word timings.
// Output: frames.json (unique renders) + timeline.json (one entry per 1/12 s tick).
const fs = require('fs'), crypto = require('crypto');
const words = JSON.parse(fs.readFileSync(__dirname + '/audio/words.json'));
const OFF = 0.6, DUR = 34.5, TICKS = Math.round(DUR * 12);
const CAM = {
  hero:   { pos: [0, 0.5, 4.8], look: [0, 1.15, 0], fov: 38, focus: 4.8, ap: 0.0013 },
  close:  { pos: [0.35, 1.0, 2.9], look: [0.12, 1.0, 0], fov: 34, focus: 2.8, ap: 0.0016 },
  eye:    { pos: [0.42, 1.12, 1.6], look: [0.14, 1.08, 0.33], fov: 24, focus: 1.35, ap: 0.004 },
  thread: { pos: [-1.9, 1.0, 3.4], look: [0.15, 1.0, -1.5], fov: 42, focus: 3.8, ap: 0.0016 },
  spool:  { pos: [-0.2, 0.35, -9.5], look: [-2.3, 2.2, -15], fov: 52, focus: 6.2, ap: 0.0009 },
  needle: { pos: [1.5, 0.35, -7.5], look: [2.6, 5.0, -15], fov: 55, focus: 9, ap: 0.0006 },
  top:    { pos: [0.2, 5.2, 5.4], look: [0.1, 0.5, 0.5], fov: 46, focus: 7, ap: 0.0003 },
};
// [name, t0, t1, camera, mouthVisible, zoomTo, pulse?]
const SHOTS = [
  ['A', 0.0, 4.2, 'hero', 1, 1.07], ['B', 4.2, 6.9, 'eye', 0, 1.06], ['C', 6.9, 9.3, 'thread', 1, 1.06, 1],
  ['D', 9.3, 11.2, 'spool', 0, 1.06, 1], ['E', 11.2, 13.0, 'needle', 0, 1.06], ['F', 13.0, 16.2, 'close', 1, 1.08],
  ['G', 16.2, 20.6, 'top', 1, 1.05, 1], ['H', 20.6, 24.0, 'hero', 1, 1.08], ['I', 24.0, 29.4, 'close', 1, 1.07],
  ['J', 29.4, 34.5, 'hero', 1, 1.05],
];
const HEADS = [[0, 0, 0.04], [0.035, 0.06, 0.0], [-0.015, -0.05, 0.075]];
const BLINKS = [1.6, 4.5, 8.0, 12.2, 15.0, 19.0, 21.8, 25.6, 29.6, 33.2];
const GEST = [[15.5, 16.3, [0.6, -0.6]], [27.4, 28.9, [0.4, -0.4]], [32.4, 33.6, [0.07, -0.55]]];
const q = (v, st) => Math.round(v / st) * st;
const round = (a, d = 3) => a.map(x => +x.toFixed(d));
const ease = p => p * p * (3 - 2 * p);

function wordAt(tv) { for (let i = 0; i < words.length; i++) { const [, s, e] = words[i]; if (tv >= s - 0.03 && tv <= e + 0.06) return i; } return -1; }
const frames = new Map(), timeline = [];
let lastHead = 0;
for (let k = 0; k < TICKS; k++) {
  const t = k / 12, tm = t + 1 / 24, tv = tm - OFF;
  const sh = SHOTS.find(s => tm >= s[1] && tm < s[2]) || SHOTS[SHOTS.length - 1];
  const [name, t0, t1, camName, mouthVis, zoomTo, pulseOn] = sh;
  const wi = wordAt(tv);
  let mouth = 0;
  if (wi >= 0 && mouthVis) {
    const [, s, e] = words[wi], n = Math.floor((tv - s) * 12), long = (e - s) > 0.4;
    mouth = tv > e - 0.04 ? 0 : [1.0, 0.5, long ? 1.0 : 0.5, 0.5][((n % 4) + 4) % 4];
  }
  if (wi >= 0) lastHead = wi % 3;
  let head = HEADS[lastHead].slice();
  if (name === 'F' || name === 'I') head[1] += 0.14;
  if (name === 'C') { const tug = Math.floor(tm * 3) % 2; head = [0.02, tug ? -0.28 : -0.4, tug ? 0.04 : 0.12]; }
  let blink = 0; const bt = BLINKS.find(b => tm >= b && tm < b + 3 / 12); if (bt != null) blink = [0.55, 1, 0.5][Math.floor((tm - bt) * 12)];
  let arms = [0.07, -0.07]; for (const [a, b, v] of GEST) if (tm >= a && tm < b) arms = v;
  const st = { cam: { ...CAM[camName] }, th: { mouth, blink, head: round(head), arms, brow: [0, 0] }, hand: { on: false }, t: t0, pulse: 0 };
  if (name === 'B') { // "a new eye": lid slides open on the AI lens, glow pulses
    const p = Math.min(1, Math.max(0, (tm - 4.55) / 0.9)); st.th.blink = q(1 - ease(p), 0.25); st.th.head = [0, 0.1, 0.03]; st.th.mouth = 0;
    st.pulse = q(0.5 + 0.5 * Math.sin(tm * 6), 0.5);
  }
  if (pulseOn && name !== 'G') st.pulse = q(0.5 + 0.5 * Math.sin(tm * 5), 0.34);
  if (name === 'G') {
    const p = Math.min(1, Math.max(0, (tm - 18.3) / 1.9)), e = ease(p);
    st.pulse = q(0.5 + 0.5 * Math.sin(tm * 5), 0.5);
    if (p > 0) { st.hand = { on: true, x: -0.3, z: +(5.6 + (1.0 - 5.6) * e).toFixed(2), k: +(0.5 + (0.45 - 0.5) * e).toFixed(3), spin: 3.14159, scale: 0.7 }; st.th.head = [-0.4 * Math.min(1, p * 2), 0, 0.03]; st.th.brow = [1, 1]; st.th.arms = [0.3, -0.3]; }
  }
  const key = crypto.createHash('md5').update(JSON.stringify(st)).digest('hex').slice(0, 10);
  if (!frames.has(key)) frames.set(key, { name: key, state: st });
  timeline.push({ k, t: +t.toFixed(4), shot: name, frame: key });
}
fs.writeFileSync(__dirname + '/frames.json', JSON.stringify([...frames.values()]));
fs.writeFileSync(__dirname + '/timeline.json', JSON.stringify({ ticks: timeline, shots: SHOTS.map(([n, a, b, c, m, z]) => ({ n, a, b, cam: c, zoom: z })) }));
console.log('ticks', TICKS, 'unique frames', frames.size);
const per = {}; timeline.forEach(x => per[x.shot] = new Set([...(per[x.shot] || []), x.frame])); console.log(Object.fromEntries(Object.entries(per).map(([k, v]) => [k, v.size])));
