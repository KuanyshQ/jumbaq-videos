// usage: node render.js outDir [times...]  (no times => all frames, split across workers)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const out = process.argv[2]; const times = process.argv.slice(3).map(Number);
const FPS = 30, WORKERS = 4;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const url = 'file://' + path.join(__dirname, 'build/index.html');
  async function worker(list) {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    page.on('pageerror', e => console.error('PAGEERR', e.message));
    await page.goto(url); await page.evaluate(() => window.ready);
    await page.waitForTimeout(300);
    for (const [name, t] of list) {
      await page.evaluate(t => window.render(t), t);
      await page.screenshot({ path: path.join(out, name), type: 'jpeg', quality: 93 });
    }
  }
  let jobs;
  if (times.length) jobs = times.map(t => [`t_${t.toFixed(2)}.jpg`, t]);
  else { const dur = await (async () => { const p = await browser.newPage(); await p.goto(url); const d = await p.evaluate(() => window.DUR); await p.close(); return d; })();
    const n = Math.round(dur * FPS); jobs = []; for (let i = 0; i < n; i++) jobs.push([`f_${String(i).padStart(5, '0')}.jpg`, i / FPS]); }
  const parts = Array.from({ length: WORKERS }, (_, w) => jobs.filter((_, i) => i % WORKERS === w));
  const t0 = Date.now(); await Promise.all(parts.map(worker));
  console.log('frames', jobs.length, 'sec', ((Date.now() - t0) / 1000).toFixed(1));
  await browser.close();
})();
