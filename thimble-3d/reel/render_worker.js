// usage: node render_worker.js <configs.json> <outDir> <workerIdx> <workers>
// Renders every {name,state} config assigned to this worker (round-robin) from ONE page load (amortises shader compile).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
(async () => {
  const [cfgPath, outDir, wi, wn] = process.argv.slice(2); const W = +wi, N = +wn;
  const root = '/home/user/claude-chats', port = 8780 + W;
  const cfgs = JSON.parse(fs.readFileSync(cfgPath)).filter((_, i) => i % N === W).filter(c => !fs.existsSync(`${outDir}/${c.name}.png`));
  if (!cfgs.length) { console.log(`w${W}: nothing to do`); return; }
  const srv = spawn('python3', ['-m', 'http.server', String(port), '-d', root], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { const t = m.text(); if (!/GL Driver|ReadPixels/.test(t)) console.log(`[w${W}]`, t); });
  page.on('pageerror', e => console.log(`[w${W} pageerror]`, e.message));
  await page.goto(`http://localhost:${port}/thimble-3d/index.html?shot=reel&reel=1`);
  await page.waitForFunction('window.__ready === true', null, { timeout: 170000 });
  const el = await page.$('canvas');
  for (const c of cfgs) {
    const t0 = Date.now();
    await page.evaluate(s => { window.setState(s); return window.renderFrame(); }, c.state);
    await el.screenshot({ path: `${outDir}/${c.name}.png` });
    console.log(`w${W} ${c.name} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  await browser.close(); srv.kill();
})().catch(e => { console.error('FATAL', e); process.exit(1); });
