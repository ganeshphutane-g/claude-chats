// Word-timed captions → transparent 1080x1920 PNGs + an ffmpeg concat list (caps.txt).
const { chromium } = require('playwright'); const fs = require('fs');
const OFF = 0.6, DUR = 34.5;
const words = JSON.parse(fs.readFileSync(__dirname + '/audio/words.json'));
const KEY = new Set(['ai', 'eye.', 'thread', 'thread:', 'thread,', 'blue', 'human.', 'hand', 'needle.', 'handmade', 'brand', 'brand?', 'share', 'follow,', 'sewing.', 'guide.', 'ai.', 'ai']);
// hand-authored phrase breaks (word counts follow audio/words.json order)
const PHRASES = ['I left AI alone', 'with my brand', 'for ten minutes.', 'It gave me', 'a new eye.', 'Then it tied', 'a thread to my head.', 'Blue thread: AI.', 'Red thread: human.', 'Everyone thinks', 'the blue one is sewing.', "It's not.", 'It only shows', 'where the next stitch goes.', 'The hand still', 'has to pull the needle.', "That's what", 'handmade with AI', 'actually means.', 'Want a character', 'like me for your brand?', 'Follow, comment THREAD,', "and I'll send you", 'the exact guide.', 'And share this', 'with someone who', 'thinks AI does it all.'];
const chunks = []; { let i = 0; for (const ph of PHRASES) { const n = ph.split(' ').length; chunks.push(words.slice(i, i + n)); i += n; } if (i !== words.length) throw new Error('phrase/word mismatch ' + i + ' vs ' + words.length); }
const clean = s => s.replace(/[.,:?]+$/, '');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const list = []; let tPrev = 0;
  const PRI = ['eye', 'human', 'sewing', 'needle', 'handmade', 'blue', 'thread', 'guide', 'brand', 'share', 'hand', 'ai'];
  const frag = (c) => { const norm = t => clean(t).replace(/"/g, '').toLowerCase(); const cand = c.map(([t]) => norm(t)); let best = -1, bp = 99; cand.forEach((w, i) => { const r = PRI.findIndex(x => clean(x) === w); if (r >= 0 && r < bp) { bp = r; best = i; } });
    return c.map(([t], i) => `<span class="${i === best ? (norm(t) === 'human' ? 'k r' : 'k') : ''}">${clean(t).replace(/"/g, '').toUpperCase()}</span>`).join(' '); };
  const html = (inner, extra = '') => `<html><head><link href="https://fonts.googleapis.com/css2?family=Nunito:wght@900&display=swap" rel="stylesheet"><style>
  html,body{margin:0;background:transparent;width:1080px;height:1920px;overflow:hidden}
  .cap{position:absolute;left:40px;right:40px;top:1290px;text-align:center;font:900 112px/1.05 'Nunito','Arial Rounded MT Bold',sans-serif;color:#fff;letter-spacing:1px;
    text-shadow:0 6px 0 rgba(0,0,0,.55),0 0 18px rgba(0,0,0,.65),3px 3px 0 #000,-3px 3px 0 #000,3px -3px 0 #000,-3px -3px 0 #000;-webkit-text-stroke:2px #000;paint-order:stroke fill}
  .k{color:#4cc9ff}.k.r{color:#ff6a3d}
  ${extra}</style></head><body>${inner}</body></html>`;
  const shot = async (inner, file, extra) => { await p.setContent(html(inner, extra)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({ path: file, omitBackground: true }); };
  await shot('', `${__dirname}/caps/blank.png`);
  const cuts = [];
  for (let i = 0; i < chunks.length; i++) {
    const c = chunks[i], a = c[0][1] + OFF - 0.04, nxt = chunks[i + 1] ? chunks[i + 1][0][1] + OFF - 0.04 : DUR; const bEnd = Math.min(c[c.length - 1][2] + OFF + 0.45, nxt);
    await shot(`<div class="cap">${frag(c)}</div>`, `${__dirname}/caps/c${String(i).padStart(2, '0')}.png`);
    cuts.push({ i, a: +a.toFixed(3), b: +bEnd.toFixed(3), text: c.map(x => x[0]).join(' ') });
  }
  // CTA pill (shown from the "Want a character" line to the end) and final end card
  const pill = `.pill{position:absolute;left:0;right:0;top:250px;text-align:center}.pill span{display:inline-block;padding:22px 46px;border-radius:70px;background:#e4572e;color:#fff;font:900 54px 'Nunito',sans-serif;letter-spacing:2px;box-shadow:0 8px 0 rgba(0,0,0,.45)}.pill i{font-style:normal;color:#ffe3a0}`;
  await shot(`<div class="pill"><span>FOLLOW + COMMENT <i>“THREAD”</i></span></div>`, `${__dirname}/caps/cta.png`, pill);
  const card = `.card{position:absolute;left:60px;right:60px;top:1230px;text-align:center;font:900 92px/1.12 'Nunito',sans-serif;color:#fff;text-shadow:0 6px 0 rgba(0,0,0,.6),0 0 22px rgba(0,0,0,.7);-webkit-text-stroke:2px #000;paint-order:stroke fill}.card .k{color:#4cc9ff}.card small{display:block;margin-top:26px;font-size:50px;color:#ffe3a0}`;
  await shot(`<div class="card">FOLLOW &amp; COMMENT <span class="k">THREAD</span><small>the guide lands in your DMs · SHARE ↗</small></div>`, `${__dirname}/caps/end.png`, card);
  fs.writeFileSync(__dirname + '/caps/cuts.json', JSON.stringify({ cuts, cta: [24.4, DUR], end: [32.2, DUR] }, null, 1));
  // concat list for the caption lane: gaps use blank.png
  let t = 0; const lines = [];
  const add = (f, d) => { if (d > 0.0005) lines.push(`file '${f}'\nduration ${d.toFixed(4)}`); };
  for (const c of cuts) { add('blank.png', c.a - t); add(`c${String(c.i).padStart(2, '0')}.png`, c.b - c.a); t = c.b; }
  add('blank.png', DUR - t); lines.push(`file 'blank.png'`);
  fs.writeFileSync(__dirname + '/caps/caps.txt', lines.join('\n') + '\n');
  console.log(cuts.map(c => `${c.a.toFixed(2)}-${c.b.toFixed(2)} ${c.text}`).join('\n'));
  await b.close();
})();
